import pandas as pd

from src.data_loader import validate_required_columns


def clean_data(data: pd.DataFrame) -> pd.DataFrame:
    validate_required_columns(data)
    cleaned = data.copy()

    text_columns = ["Product", "Region"]
    if "Category" not in cleaned.columns:
        cleaned["Category"] = "Unknown"
    text_columns.append("Category")

    for column in text_columns:
        cleaned[column] = cleaned[column].astype("string").str.strip()
        cleaned[column] = cleaned[column].replace("", pd.NA)

    dates = pd.to_datetime(cleaned["Date"], errors="coerce")
    quantities = pd.to_numeric(cleaned["Quantity"], errors="coerce")
    prices = pd.to_numeric(cleaned["Price"], errors="coerce")

    valid_rows = (
        cleaned["Order_ID"].notna()
        & dates.notna()
        & cleaned["Product"].notna()
        & cleaned["Region"].notna()
        & quantities.gt(0)
        & quantities.mod(1).eq(0)
        & prices.ge(0)
    )

    cleaned = cleaned.loc[valid_rows].copy()
    cleaned["Date"] = dates.loc[valid_rows]
    cleaned["Quantity"] = quantities.loc[valid_rows].astype("int64")
    cleaned["Price"] = prices.loc[valid_rows].astype("float64")
    cleaned["Category"] = cleaned["Category"].fillna("Unknown")

    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    cleaned["Revenue"] = cleaned["Quantity"] * cleaned["Price"]
    return cleaned
