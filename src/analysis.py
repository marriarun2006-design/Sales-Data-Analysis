import pandas as pd


def _revenue(data: pd.DataFrame) -> pd.Series:
    if "Revenue" in data.columns:
        return data["Revenue"]
    return data["Quantity"] * data["Price"]


def calculate_total_revenue(data: pd.DataFrame) -> float:
    return float(_revenue(data).sum())


def calculate_total_sales(data: pd.DataFrame) -> float:
    return calculate_total_revenue(data)


def calculate_total_orders(data: pd.DataFrame) -> int:
    return int(data["Order_ID"].nunique())


def calculate_units_sold(data: pd.DataFrame) -> int:
    return int(data["Quantity"].sum())


def calculate_average_order_value(data: pd.DataFrame) -> float:
    order_count = calculate_total_orders(data)
    if order_count == 0:
        return 0.0
    return calculate_total_revenue(data) / order_count


def top_products(data: pd.DataFrame) -> pd.Series:
    return _revenue(data).groupby(data["Product"]).sum().sort_values(ascending=False)


def region_sales(data: pd.DataFrame) -> pd.Series:
    return _revenue(data).groupby(data["Region"]).sum().sort_values(ascending=False)


def monthly_sales(data: pd.DataFrame) -> pd.Series:
    months = data["Date"].dt.to_period("M").astype(str)
    return _revenue(data).groupby(months).sum().sort_index()
