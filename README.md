**# CRM Lead Enrichment Tracker**



**A Python data-enrichment pipeline and interactive Streamlit dashboard for deduplicating, enriching, filtering, and exporting CRM leads.**



**## Project Structure**



**- `enrich\_leads.py` — Reads raw lead data from `data/`, deduplicates/enriches records, and generates `output/enriched\_leads.csv` and `output/crm\_summary.xlsx`.**

**- `app.py` — Streamlit dashboard displaying KPI metrics, stage/owner charts, search and filters, and filtered CSV export.**

**- `data/` — Raw input lead files.**

**- `output/` — Generated CSV and Excel summary outputs.**

**- `requirements.txt` — Python dependencies.**



**## Setup \& Run**



**1. Install dependencies:**

&#x20;  **```powershell**

&#x20;  **python -m pip install -r requirements.txt**

