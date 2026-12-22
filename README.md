# live link : https://sales-data-analysis-1q2u.onrender.com
# Sales Data Analysis Dashboard

Streamlit dashboard for exploring sales revenue, orders, units, products, regions,
and monthly performance from `data/sales_data.csv`.

## Features

- Validates the input CSV schema and reports unreadable or missing files.
- Coerces and cleans dates and numeric values, removes exact duplicate records,
  and excludes unusable rows (missing required values, invalid dates, non-positive
  quantities, or negative prices).
- Calculates revenue from quantity and price, order counts by unique order ID,
  units sold, and average order value.
- Filters by date, region, category, and product; all KPIs and charts use the
  filtered records.
- Displays product, regional, and monthly revenue charts and provides a filtered
  CSV download.

## Run locally

Use Python 3.10 or later, then from the repository root run:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run dashboard/app.py
```

The dashboard opens at the local address printed by Streamlit. The local URL is
not a public deployment link.

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Deploy to Render

The repository includes `render.yaml` for a Render web service. In Render, create
a Blueprint from this GitHub repository and deploy the `sales-data-analysis`
service. Render supplies the `PORT` environment variable; the configured
Streamlit command binds to `0.0.0.0` and uses that port. The app health check
uses Streamlit's `/_stcore/health` endpoint.

This project is a long-running Streamlit app, not a Vercel Python function.
Vercel's `PYTHON_ENTRYPOINT_NOT_FOUND` build error occurs because the dashboard
is under `dashboard/app.py` and is not a Vercel function entrypoint; use the
provided Render configuration for deployment.

## Project layout

```text
dashboard/app.py       Streamlit interface
data/sales_data.csv    Sales source data
src/data_loader.py    CSV loading and schema validation
src/data_cleaning.py  Type validation, cleaning, and revenue calculation
src/analysis.py       Filterable sales metrics and aggregations
tests/                Automated backend tests
```
