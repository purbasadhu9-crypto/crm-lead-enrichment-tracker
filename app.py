from pathlib import Path
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "output" / "enriched_leads.csv"
XLSX_PATH = BASE_DIR / "output" / "crm_summary.xlsx"

st.set_page_config(page_title="CRM Lead Enrichment Tracker", layout="wide")
st.title("CRM / Lead Enrichment Tracker")

if not CSV_PATH.exists():
    st.error("output/enriched_leads.csv পাওয়া যায়নি। আগে `python enrich_leads.py` চালাও।")
    st.stop()

df = pd.read_csv(CSV_PATH)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Enriched Leads", len(df))
c2.metric("Raw Rows Merged", int(df["merged_count"].sum()) if "merged_count" in df.columns else len(df))
c3.metric("Owners", df["owner"].nunique() if "owner" in df.columns else 0)
c4.metric("Stages", df["stage"].nunique() if "stage" in df.columns else 0)

st.sidebar.header("Filters")
stages = ["All"] + sorted(df["stage"].dropna().unique().tolist())
owners = ["All"] + sorted(df["owner"].dropna().unique().tolist())

selected_stage = st.sidebar.selectbox("Stage", stages)
selected_owner = st.sidebar.selectbox("Owner", owners)
search_text = st.sidebar.text_input("Search (name / company / domain)").strip().lower()

filtered = df.copy()
if selected_stage != "All":
    filtered = filtered[filtered["stage"] == selected_stage]
if selected_owner != "All":
    filtered = filtered[filtered["owner"] == selected_owner]
if search_text:
    mask = (
        filtered["lead_name"].astype(str).str.lower().str.contains(search_text, na=False)
        | filtered["company_final"].astype(str).str.lower().str.contains(search_text, na=False)
        | filtered["domain"].astype(str).str.lower().str.contains(search_text, na=False)
    )
    filtered = filtered[mask]

col_left, col_right = st.columns(2)
with col_left:
    st.subheader("Leads by Stage")
    st.bar_chart(filtered.groupby("stage")["dedupe_key"].count())
with col_right:
    st.subheader("Leads by Owner")
    st.bar_chart(filtered.groupby("owner")["dedupe_key"].count())

st.subheader("Enriched Leads Table")
st.dataframe(filtered, width="stretch")

st.download_button(
    label="Download Filtered CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_enriched_leads.csv",
    mime="text/csv",
)

if XLSX_PATH.exists():
    st.caption(f"Excel report ready: {XLSX_PATH.name}")