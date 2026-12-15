# Sales Performance Dashboard (Project No. 1)

**ABES Engineering College — B.Tech 2nd Year Data Analyst Project**  
End-to-end Retail & E-Commerce analytics pipeline combining **Python (pandas)** data cleaning, **Oracle SQL** Star Schema modeling, and an interactive **Streamlit + Plotly** dashboard (mirroring the Power BI executive report).

## Repository Structure
```text
Sales_Performance_Dashboard/
├── app.py                          # Interactive Streamlit dashboard (6 KPIs, 4 slicers, 3 tabs)
├── clean_sales_data.py             # Python pandas data cleaning & audit script
├── requirements.txt                # Deployment dependencies
├── data/
│   ├── raw_retail_sales.csv        # 5,041 raw records (with controlled test anomalies)
│   ├── clean_retail_sales.csv      # 5,000 validated records (INR 161,432,375.00 revenue)
│   └── rejected_rows.csv           # 23 quarantined null & negative-amount records
└── sql/
    └── oracle_schema_and_views.sql # Oracle DDL (5-table Star Schema), views & window queries
```

## Run Locally
```bash
pip install -r requirements.txt
python clean_sales_data.py
streamlit run app.py
```

## Deploy Live (Free on Streamlit Community Cloud)
1. Create a new public GitHub repository (e.g. `sales-performance-dashboard`) and push this folder.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app** → select your repository → branch `main` → main file path `app.py` → **Deploy**.
