from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = (
    "Order_ID",
    "Date",
    "Product",
    "Quantity",
    "Price",
    "Region",
)

DEFAULT_DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "sales_data.csv"


class DataLoadError(ValueError):
    """Raised when the sales CSV cannot be loaded or has an invalid schema."""


def validate_required_columns(data: pd.DataFrame) -> None:
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in data.columns]
    if missing_columns:
        missing = ", ".join(missing_columns)
        raise DataLoadError(f"Sales data is missing required columns: {missing}.")


def load_data(file_path: str | Path | None = None) -> pd.DataFrame:
    path = Path(file_path) if file_path is not None else DEFAULT_DATA_PATH

    try:
        data = pd.read_csv(path)
    except (
        OSError,
        UnicodeDecodeError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError,
    ) as exc:
        raise DataLoadError(f"Unable to read sales data from '{path}': {exc}") from exc

    validate_required_columns(data)
    return data
