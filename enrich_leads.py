from pathlib import Path
from urllib.parse import urlparse
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

FREE_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "icloud.com", "proton.me", "protonmail.com", "rediffmail.com",
}

COMPANY_SUFFIXES = [
    "pvt. ltd.", "pvt ltd", "private limited", "ltd.", "ltd",
    "llc", "inc.", "inc", "corp.", "corp", "corporation", "co.", "co",
]


def extract_domain(website: str, email: str) -> str:
    website = (website or "").strip().lower()
    email = (email or "").strip().lower()

    if website:
        if not website.startswith(("http://", "https://")):
            website = "https://" + website
        host = urlparse(website).netloc or website
        host = host.split(":")[0]
        if host.startswith("www."):
            host = host[4:]
        return host.strip("/")

    if "@" in email:
        return email.split("@", 1)[1].strip()
    return ""


def normalize_company(name: str) -> str:
    cleaned = " ".join((name or "").strip().lower().split())
    for suffix in COMPANY_SUFFIXES:
        if cleaned.endswith(f" {suffix}"):
            cleaned = cleaned[: -len(suffix) - 1].strip()
    return cleaned


def first_non_empty(series: pd.Series, default: str = "") -> str:
    for val in series:
        text = str(val).strip() if pd.notna(val) else ""
        if text and text.lower() != "nan":
            return text
    return default


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_df = pd.read_csv(DATA_DIR / "raw_leads.csv", dtype=str).fillna("")
    known_df = pd.read_csv(DATA_DIR / "known_companies.csv", dtype=str).fillna("")

    raw_df["domain"] = [
        extract_domain(w, e)
        for w, e in zip(raw_df["website_or_domain"], raw_df["email"])
    ]
    raw_df["is_free_email"] = raw_df["domain"].isin(FREE_EMAIL_DOMAINS)
    raw_df["company_key"] = raw_df["company"].apply(normalize_company)
    raw_df["created_dt"] = pd.to_datetime(raw_df["created_at"], errors="coerce")

    raw_df = raw_df.sort_values("created_dt", ascending=False, na_position="last")

    def dedupe_key(row: pd.Series) -> str:
        if row["domain"] and not row["is_free_email"]:
            return f"domain:{row['domain']}"
        email = row["email"].strip().lower()
        return f"email:{email}" if email else f"company:{row['company_key']}"

    raw_df["dedupe_key"] = raw_df.apply(dedupe_key, axis=1)

    rows = []
    for key, grp in raw_df.groupby("dedupe_key", sort=False):
        sources = sorted({s.strip() for s in grp["source"] if s.strip()})
        emails = sorted({e.strip().lower() for e in grp["email"] if e.strip()})
        stage = first_non_empty(grp["stage"], "New")
        owner = first_non_empty(grp["owner"], "Unassigned")

        rows.append({
            "dedupe_key": key,
            "lead_name": first_non_empty(grp["lead_name"], "Unknown"),
            "emails": " | ".join(emails),
            "domain": first_non_empty(grp["domain"]),
            "is_free_email": bool(grp["is_free_email"].iloc[0]),
            "raw_company": first_non_empty(grp["company"]),
            "company_key": first_non_empty(grp["company_key"]),
            "phone": first_non_empty(grp["phone"]),
            "sources": " | ".join(sources),
            "stage": stage,
            "owner": owner,
            "latest_created_at": grp["created_at"].max(),
            "merged_count": len(grp),
        })

    merged_df = pd.DataFrame(rows)

    if not known_df.empty and "domain" in known_df.columns:
        known_df["domain"] = known_df["domain"].str.strip().str.lower()
        enriched_df = merged_df.merge(known_df, on="domain", how="left")
    else:
        enriched_df = merged_df

    enriched_df["company_final"] = enriched_df.apply(
        lambda r: str(r.get("canonical_company") or "").strip() or r["raw_company"],
        axis=1,
    )
    enriched_df["industry"] = enriched_df.get("industry", "").fillna("Unknown").replace("", "Unknown")
    enriched_df["company_size"] = enriched_df.get("company_size", "").fillna("Unknown").replace("", "Unknown")
    enriched_df["region"] = enriched_df.get("region", "").fillna("Unknown").replace("", "Unknown")

    enriched_path = OUTPUT_DIR / "enriched_leads.csv"
    enriched_df.to_csv(enriched_path, index=False)

    stage_summary = (
        enriched_df.groupby("stage", dropna=False)
        .agg(leads=("dedupe_key", "count"), total_raw_rows=("merged_count", "sum"))
        .reset_index()
    )
    owner_summary = (
        enriched_df.groupby("owner", dropna=False)
        .agg(leads=("dedupe_key", "count"), total_raw_rows=("merged_count", "sum"))
        .reset_index()
    )

    xlsx_path = OUTPUT_DIR / "crm_summary.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        enriched_df.to_excel(writer, sheet_name="Enriched_Leads", index=False)
        stage_summary.to_excel(writer, sheet_name="By_Stage", index=False)
        owner_summary.to_excel(writer, sheet_name="By_Owner", index=False)

    print(f"Raw rows: {len(raw_df)} -> Enriched leads: {len(enriched_df)}")
    print(f"Saved: {enriched_path}")
    print(f"Saved: {xlsx_path}")


if __name__ == "__main__":
    main()