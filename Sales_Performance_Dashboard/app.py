import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Sales Performance Dashboard | FY 2025",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

@st.cache_data
def load_data():
    clean_df = pd.read_csv(os.path.join(DATA_DIR, "clean_retail_sales.csv"))
    raw_df = pd.read_csv(os.path.join(DATA_DIR, "raw_retail_sales.csv"))
    rej_df = pd.read_csv(os.path.join(DATA_DIR, "rejected_rows.csv"))
    return clean_df, raw_df, rej_df

df, raw_df, rej_df = load_data()

# Sidebar Slicers (4 Interactive Slicers)
st.sidebar.title("Filters & Slicers")
years = sorted(df["order_year"].unique().tolist())
sel_years = st.sidebar.multiselect("Fiscal Year", years, default=years)

regions = sorted(df["region"].unique().tolist())
sel_regions = st.sidebar.multiselect("Region", regions, default=regions)

categories = sorted(df["category"].unique().tolist())
sel_categories = st.sidebar.multiselect("Category", categories, default=categories)

segments = sorted(df["segment"].unique().tolist())
sel_segments = st.sidebar.multiselect("Customer Segment", segments, default=segments)

filtered = df[
    df["order_year"].isin(sel_years)
    & df["region"].isin(sel_regions)
    & df["category"].isin(sel_categories)
    & df["segment"].isin(sel_segments)
]

st.title("Sales Performance Dashboard — FY 2025")
st.caption("ABES Engineering College | Project No. 1 (Python pandas + Oracle SQL Star Schema + Interactive BI)")

if filtered.empty:
    st.warning("No records match the current slicer selection. Adjust filters in the sidebar.")
    st.stop()

# 6 Executive KPI Cards
total_sales = filtered["sales_amount"].sum()
total_profit = filtered["profit_amount"].sum()
profit_margin = (total_profit / total_sales) * 100 if total_sales else 0.0
total_orders = filtered["order_id"].nunique()
aov = total_sales / total_orders if total_orders else 0.0
total_units = int(filtered["quantity"].sum())

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("Total Revenue", f"₹{total_sales/1e7:.2f} Cr", f"₹{total_sales:,.0f}")
c2.metric("Total Profit", f"₹{total_profit/1e7:.2f} Cr", f"₹{total_profit:,.0f}")
c3.metric("Profit Margin", f"{profit_margin:.2f}%", "Target >= 20%")
c4.metric("Total Orders", f"{total_orders:,}")
c5.metric("Avg Order Value", f"₹{aov:,.0f}")
c6.metric("Units Sold", f"{total_units:,}")

tab1, tab2, tab3 = st.tabs(["Executive Overview", "Regional & Category Drill-Down", "Data Quality & Reconciliation"])

with tab1:
    col_left, col_right = st.columns([1.6, 1.0])

    # Monthly Revenue & Profit Dual-Axis Trend
    monthly = (
        filtered.groupby(["order_month_num", "order_month"], as_index=False)
        .agg(monthly_sales=("sales_amount", "sum"), monthly_profit=("profit_amount", "sum"))
        .sort_values("order_month_num")
    )
    fig_m = go.Figure()
    fig_m.add_trace(go.Bar(
        x=monthly["order_month"], y=monthly["monthly_sales"] / 1e6,
        name="Revenue (INR Mn)", marker_color="#2563EB"
    ))
    fig_m.add_trace(go.Scatter(
        x=monthly["order_month"], y=monthly["monthly_profit"] / 1e6,
        name="Profit (INR Mn)", yaxis="y2", mode="lines+markers",
        line=dict(color="#059669", width=3)
    ))
    fig_m.update_layout(
        title="Monthly Revenue & Profit Trend (INR Mn)",
        yaxis=dict(title="Revenue (INR Mn)"),
        yaxis2=dict(title="Profit (INR Mn)", overlaying="y", side="right"),
        legend=dict(orientation="h", y=1.12),
        height=380, margin=dict(l=20, r=20, t=50, b=20)
    )
    col_left.plotly_chart(fig_m, use_container_width=True)

    # Regional Sales Breakdown
    reg_df = (
        filtered.groupby("region", as_index=False)
        .agg(sales=("sales_amount", "sum"), profit=("profit_amount", "sum"))
        .sort_values("sales", ascending=True)
    )
    fig_r = px.bar(
        reg_df, x="sales", y="region", orientation="h",
        title="Revenue by Region (INR)",
        color="region",
        color_discrete_sequence=["#F59E0B", "#10B981", "#0EA5E9", "#1D4ED8"],
        text=reg_df["sales"].apply(lambda x: f"₹{x/1e6:.2f}M")
    )
    fig_r.update_layout(showlegend=False, height=380, margin=dict(l=20, r=20, t=50, b=20))
    col_right.plotly_chart(fig_r, use_container_width=True)

    # Top 10 Products
    top10 = (
        filtered.groupby(["product_name", "category"], as_index=False)
        .agg(units=("quantity", "sum"), sales=("sales_amount", "sum"), profit=("profit_amount", "sum"))
        .sort_values("sales", ascending=False)
        .head(10)
    )
    top10["margin_pct"] = (top10["profit"] / top10["sales"] * 100).round(2)
    fig_p = px.bar(
        top10.sort_values("sales", ascending=True),
        x="sales", y="product_name", color="category", orientation="h",
        title="Top 10 Products by Revenue (INR)",
        color_discrete_map={"Technology": "#1D4ED8", "Furniture": "#D97706", "Office Supplies": "#059669"},
        hover_data=["units", "margin_pct"]
    )
    fig_p.update_layout(height=420, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig_p, use_container_width=True)

with tab2:
    c_a, c_b = st.columns(2)
    qtr_reg = (
        filtered.groupby(["order_quarter", "region"], as_index=False)["sales_amount"]
        .sum()
    )
    fig_qr = px.bar(
        qtr_reg, x="order_quarter", y="sales_amount", color="region", barmode="group",
        title="Quarterly Revenue by Region (INR)",
        color_discrete_sequence=["#1D4ED8", "#0EA5E9", "#10B981", "#F59E0B"]
    )
    c_a.plotly_chart(fig_qr, use_container_width=True)

    cat_df = (
        filtered.groupby("category", as_index=False)
        .agg(sales=("sales_amount", "sum"), profit=("profit_amount", "sum"))
    )
    cat_df["margin_pct"] = (cat_df["profit"] / cat_df["sales"] * 100).round(2)
    fig_cat = px.bar(
        cat_df, x="category", y="sales", color="category",
        text=cat_df["margin_pct"].apply(lambda m: f"{m:.1f}% margin"),
        title="Category Revenue & Profit Margin",
        color_discrete_map={"Technology": "#1D4ED8", "Furniture": "#D97706", "Office Supplies": "#059669"}
    )
    fig_cat.update_layout(showlegend=False)
    c_b.plotly_chart(fig_cat, use_container_width=True)

    st.subheader("Top 10 Products Summary Table")
    st.dataframe(
        top10.rename(columns={
            "product_name": "Product", "category": "Category",
            "units": "Units Sold", "sales": "Revenue (INR)",
            "profit": "Profit (INR)", "margin_pct": "Margin (%)"
        }),
        use_container_width=True, hide_index=True
    )

with tab3:
    st.subheader("Pipeline Data Quality & Reconciliation Audit")
    audit_df = pd.DataFrame([
        {"Stage": "Raw CSV Input", "Rows": len(raw_df), "Notes": "Original export with duplicates, nulls, negatives, mixed dates"},
        {"Stage": "Quarantined Rows (rejected_rows.csv)", "Rows": len(rej_df), "Notes": "12 null critical fields + 11 negative amounts"},
        {"Stage": "Clean Validated Dataset", "Rows": len(df), "Notes": "18 exact duplicates dropped; 27 dates standardized to YYYY-MM-DD"},
        {"Stage": "Active Filtered View", "Rows": len(filtered), "Notes": f"Revenue: ₹{total_sales:,.2f} | Profit: ₹{total_profit:,.2f}"},
    ])
    st.table(audit_df)
    with st.expander("Inspect Quarantined Records (rejected_rows.csv)"):
        st.dataframe(rej_df, use_container_width=True, hide_index=True)
