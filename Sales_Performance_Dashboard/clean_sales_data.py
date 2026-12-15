"""
Sales Performance Dashboard — Python (pandas) Data Cleaning & Audit Pipeline
Project No. 1 | ABES Engineering College (B.Tech 2nd Year Data Analyst Project)
"""

import os
import pandas as pd

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
RAW_PATH = os.path.join(DATA_DIR, "raw_retail_sales.csv")
CLEAN_PATH = os.path.join(DATA_DIR, "clean_retail_sales.csv")
REJECTED_PATH = os.path.join(DATA_DIR, "rejected_rows.csv")


def parse_mixed_date(val: str) -> pd.Timestamp:
    s = str(val).strip()
    if "/" in s:
        return pd.to_datetime(s, format="%d/%m/%Y")
    elif len(s.split("-")[0]) == 4:
        return pd.to_datetime(s, format="%Y-%m-%d")
    return pd.to_datetime(s, format="%m-%d-%Y")


def run_cleaning() -> None:
    df = pd.read_csv(RAW_PATH)
    raw_count = len(df)

    # Step 1: Drop exact duplicates
    dup_count = int(df.duplicated().sum())
    df = df.drop_duplicates().copy()

    # Step 2: Quarantine null critical keys / amounts
    null_mask = df[["order_id", "customer_id", "sales_amount"]].isna().any(axis=1)
    null_count = int(null_mask.sum())
    rejected_nulls = df[null_mask].copy()
    rejected_nulls["reject_reason"] = "NULL_CRITICAL_FIELD"
    df = df[~null_mask].copy()

    # Step 3: Quarantine negative or zero amounts / quantities
    neg_mask = (df["sales_amount"] <= 0) | (df["quantity"] <= 0)
    neg_count = int(neg_mask.sum())
    rejected_negs = df[neg_mask].copy()
    rejected_negs["reject_reason"] = "NEGATIVE_OR_ZERO_AMOUNT"
    df = df[~neg_mask].copy()

    # Step 4: Standardize mixed date formats to ISO YYYY-MM-DD
    non_iso = ~df["order_date"].astype(str).str.match(r"^\d{4}-\d{2}-\d{2}$")
    date_fixed = int(non_iso.sum())
    df["order_date"] = df["order_date"].apply(parse_mixed_date).dt.strftime("%Y-%m-%d")

    dt = pd.to_datetime(df["order_date"])
    df["order_year"] = dt.dt.year
    df["order_quarter"] = "Q" + dt.dt.quarter.astype(str)
    df["order_month_num"] = dt.dt.month
    df["order_month"] = dt.dt.strftime("%b")

    df.to_csv(CLEAN_PATH, index=False)
    pd.concat([rejected_nulls, rejected_negs], ignore_index=True).to_csv(REJECTED_PATH, index=False)

    total_sales = df["sales_amount"].sum()
    total_profit = df["profit_amount"].sum()
    margin = (total_profit / total_sales) * 100
    print(f"Raw Rows: {raw_count:,} | Duplicates Dropped: {dup_count} | Nulls Quarantined: {null_count}")
    print(f"Negatives Quarantined: {neg_count} | Dates Standardized: {date_fixed} | Clean Rows: {len(df):,}")
    print(f"Total Sales: INR {total_sales:,.2f} | Total Profit: INR {total_profit:,.2f} ({margin:.2f}% Margin)")


if __name__ == "__main__":
    run_cleaning()
