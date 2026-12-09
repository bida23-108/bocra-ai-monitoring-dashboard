# BOCRA AI Monitoring Dashboard

Interactive Streamlit presentation layer for the CET3008 telecommunications anomaly-monitoring research prototype.

## Run locally
1. Install Python 3.10 or later.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Run: `streamlit run app.py`

## Deploy
Push this project folder to a GitHub repository and deploy `app.py` using Streamlit Community Cloud. Keep `streamlit_data/` in the repository because the app reads the precomputed CSV and JSON files from that folder.

## Scope
This is a results-only website. It presents precomputed research outputs and does not accept new data, retrain models or generate fresh predictions. The notebook remains the primary record of CRISP-DM, data preparation, modelling and evaluation.

## Data files
- `alerts.csv`
- `data_quality_exceptions.csv`
- `exception_alert_relationships.csv`
- `summary.json`

## Important interpretation note
Alerts are review signals, not ground-truth labels or proof of source error, anti-competitive conduct or regulatory breach. Unmatched exception relationships are intentionally retained.
