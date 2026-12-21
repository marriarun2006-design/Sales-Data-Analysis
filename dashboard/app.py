import sys
from pathlib import Path

import streamlit as st

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.analysis import (
    calculate_average_order_value,
    calculate_total_orders,
    calculate_total_revenue,
    calculate_units_sold,
    monthly_sales,
    region_sales,
    top_products,
)
from src.data_cleaning import clean_data
from src.data_loader import DataLoadError, load_data


st.set_page_config(
    page_title="Sales Analytics Dashboard",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Sales Analytics Dashboard")
st.markdown("### Business Performance and Sales Insights")

try:
    sales_data = clean_data(load_data())
except DataLoadError as exc:
    st.error(f"Sales data could not be loaded: {exc}")
    st.stop()

if sales_data.empty:
    st.error(
        "The sales CSV has no valid records. Check that dates, products, regions, "
        "positive whole-number quantities, and non-negative prices are present."
    )
    st.stop()

st.sidebar.header("Dashboard Filters")

regions = sorted(sales_data["Region"].unique().tolist())
categories = sorted(sales_data["Category"].unique().tolist())
products = sorted(sales_data["Product"].unique().tolist())

selected_regions = st.sidebar.multiselect("Regions", regions, default=regions)
selected_categories = st.sidebar.multiselect(
    "Categories", categories, default=categories
)
selected_products = st.sidebar.multiselect("Products", products, default=products)

minimum_date = sales_data["Date"].min().date()
maximum_date = sales_data["Date"].max().date()
selected_dates = st.sidebar.date_input(
    "Date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date,
)

filtered_data = sales_data.loc[
    sales_data["Region"].isin(selected_regions)
    & sales_data["Category"].isin(selected_categories)
    & sales_data["Product"].isin(selected_products)
]

if isinstance(selected_dates, tuple):
    if len(selected_dates) == 2:
        start_date, end_date = selected_dates
        filtered_data = filtered_data.loc[
            filtered_data["Date"].dt.date.between(start_date, end_date)
        ]
    elif len(selected_dates) == 1:
        selected_date = selected_dates[0]
        filtered_data = filtered_data.loc[
            filtered_data["Date"].dt.date.eq(selected_date)
        ]
else:
    filtered_data = filtered_data.loc[
        filtered_data["Date"].dt.date.eq(selected_dates)
    ]

if filtered_data.empty:
    st.warning("No sales records match the selected filters.")
    st.stop()

total_revenue = calculate_total_revenue(filtered_data)
total_orders = calculate_total_orders(filtered_data)
units_sold = calculate_units_sold(filtered_data)
average_order_value = calculate_average_order_value(filtered_data)

revenue_col, orders_col, units_col, average_col = st.columns(4)
revenue_col.metric("Total Revenue", f"₹{total_revenue:,.2f}")
orders_col.metric("Total Orders", f"{total_orders:,}")
units_col.metric("Units Sold", f"{units_sold:,}")
average_col.metric("Average Order Value", f"₹{average_order_value:,.2f}")

st.divider()

chart_col, region_col = st.columns(2)
with chart_col:
    st.subheader("Sales by Product")
    product_data = top_products(filtered_data).rename_axis("Product").reset_index(
        name="Revenue"
    )
    st.bar_chart(product_data, x="Product", y="Revenue")

with region_col:
    st.subheader("Sales by Region")
    region_data = region_sales(filtered_data).rename_axis("Region").reset_index(
        name="Revenue"
    )
    st.bar_chart(region_data, x="Region", y="Revenue")

st.subheader("Monthly Sales Trend")
monthly_data = monthly_sales(filtered_data).rename_axis("Month").reset_index(
    name="Revenue"
)
st.line_chart(monthly_data, x="Month", y="Revenue")

st.subheader("Sales Transactions")
st.dataframe(filtered_data, use_container_width=True)
st.download_button(
    "Download Sales Report",
    data=filtered_data.to_csv(index=False),
    file_name="sales_report.csv",
    mime="text/csv",
)
