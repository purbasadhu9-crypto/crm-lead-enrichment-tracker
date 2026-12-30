# CRM Lead Enrichment Tracker

A Python data-enrichment pipeline and interactive Streamlit dashboard for deduplicating, enriching, filtering, and exporting CRM leads.

## Project Structure

- `enrich_leads.py` — Reads raw lead data from `data/`, deduplicates/enriches records using `data/known_companies.csv`, and generates `output/enriched_leads.csv` and `output/crm_summary.xlsx`.
- `app.py` — Streamlit dashboard displaying KPI metrics, stage/owner charts, search and filters, and filtered CSV export.
- `data/raw_leads.csv` — Sample raw lead input file.
- `data/known_companies.csv` — Domain-to-company reference data for enrichment.
- `output/` — Generated CSV and Excel summary outputs (created locally when you run the pipeline; ignored by Git).
- `requirements.txt` — Python dependencies.

## Setup & Run

1. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```
## Sample Output


![Dashboard Overview](dashboard_1.png)
![Filtered Leads View](dashboard_2.png)
