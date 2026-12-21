import tempfile
import unittest
from pathlib import Path

import pandas as pd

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


class SalesPipelineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.raw_data = pd.DataFrame(
            [
                [1, "2026-01-05", "A", "Tech", 2, 10, "North"],
                [1, "2026-01-05", "A", "Tech", 2, 10, "North"],
                [1, "2026-01-06", "A", "Tech", 3, 10, "North"],
                [2, "2026-02-02", "B", None, 1, 5, "South"],
                [3, "not-a-date", "C", "Tech", 1, 2, "North"],
                [4, "2026-02-03", "D", "Tech", 0, 2, "West"],
                [5, "2026-02-04", "E", "Tech", 1, "invalid", "West"],
                [6, "2026-02-05", None, "Tech", 1, 2, "West"],
                [7, "2026-02-06", "F", "Tech", 1, -2, "West"],
                [8, "2026-02-07", "G", "Tech", 1.5, 2, "West"],
            ],
            columns=[
                "Order_ID",
                "Date",
                "Product",
                "Category",
                "Quantity",
                "Price",
                "Region",
            ],
        )

    def test_load_data_reports_missing_file_and_invalid_schema(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            missing_path = Path(directory) / "missing.csv"
            with self.assertRaisesRegex(DataLoadError, "Unable to read"):
                load_data(missing_path)

            invalid_path = Path(directory) / "invalid.csv"
            pd.DataFrame({"Order_ID": [1]}).to_csv(invalid_path, index=False)
            with self.assertRaisesRegex(DataLoadError, "required columns"):
                load_data(invalid_path)

    def test_clean_data_drops_invalid_and_duplicate_rows_without_mutating_input(
        self,
    ) -> None:
        original = self.raw_data.copy(deep=True)

        cleaned = clean_data(self.raw_data)

        self.assertEqual(len(cleaned), 3)
        self.assertEqual(cleaned["Quantity"].tolist(), [2, 3, 1])
        self.assertEqual(cleaned["Category"].tolist(), ["Tech", "Tech", "Unknown"])
        self.assertEqual(cleaned["Revenue"].tolist(), [20.0, 30.0, 5.0])
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(cleaned["Date"]))
        pd.testing.assert_frame_equal(self.raw_data, original)

    def test_analysis_metrics_and_aggregations_use_the_filtered_rows(self) -> None:
        cleaned = clean_data(self.raw_data)
        north_sales = cleaned.loc[cleaned["Region"] == "North"]

        self.assertEqual(calculate_total_revenue(north_sales), 50.0)
        self.assertEqual(calculate_total_orders(north_sales), 1)
        self.assertEqual(calculate_units_sold(north_sales), 5)
        self.assertEqual(calculate_average_order_value(north_sales), 50.0)
        self.assertEqual(top_products(north_sales).to_dict(), {"A": 50.0})
        self.assertEqual(region_sales(north_sales).to_dict(), {"North": 50.0})
        self.assertEqual(monthly_sales(north_sales).to_dict(), {"2026-01": 50.0})

        south_sales = cleaned.loc[cleaned["Region"] == "South"]
        self.assertEqual(calculate_total_revenue(south_sales), 5.0)
        self.assertEqual(calculate_average_order_value(south_sales), 5.0)
        self.assertEqual(calculate_average_order_value(cleaned.iloc[0:0]), 0.0)


if __name__ == "__main__":
    unittest.main()
