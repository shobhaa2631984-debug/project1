"""
Excel handling module for Website Price Tracker.

This module reads historical price records and appends the latest product
details to an Excel file using pandas and openpyxl.
"""

from pathlib import Path

import pandas as pd

from tracker import BookData, ProductData


class ExcelHandler:
    """Handles reading and writing product price data in Excel format."""

    COLUMNS = ["Date & Time", "Product Name", "Price", "Rating", "Availability"]
    BOOK_COLUMNS = [
        "Date & Time",
        "Book Title",
        "Original Price (GBP)",
        "Price (INR)",
        "Availability",
        "Product URL",
    ]
    GBP_TO_INR_RATE = 115
    SUMMARY_COLUMNS = ["Metric", "Value"]

    def __init__(self, file_path: str) -> None:
        self.file_path = Path(file_path)

    def get_latest_price(self, product_name: str) -> float | None:
        """Return the most recent recorded price for a product."""
        if not self.file_path.exists():
            return None

        dataframe = pd.read_excel(self.file_path, engine="openpyxl")

        if dataframe.empty or "Product Name" not in dataframe.columns:
            return None

        product_records = dataframe[dataframe["Product Name"] == product_name]

        if product_records.empty:
            return None

        return float(product_records.iloc[-1]["Price"])

    def read_book_records(self) -> pd.DataFrame:
        """Read previous book records from Excel."""
        if not self.file_path.exists():
            return pd.DataFrame(columns=self.BOOK_COLUMNS)

        dataframe = pd.read_excel(self.file_path, engine="openpyxl")

        if "Book Title" not in dataframe.columns:
            return pd.DataFrame(columns=self.BOOK_COLUMNS)

        return self._normalize_book_records(dataframe)

    def get_previous_book_prices(self) -> dict[str, float]:
        """Return the latest stored price for each book title."""
        dataframe = self.read_book_records()

        if dataframe.empty:
            return {}

        latest_records = dataframe.dropna(subset=["Book Title", "Price (INR)"]).groupby("Book Title").tail(1)
        return dict(zip(latest_records["Book Title"], latest_records["Price (INR)"]))

    def compare_book_prices(self, books: list[BookData]) -> pd.DataFrame:
        """Compare current book prices with previous Excel records."""
        previous_prices = self.get_previous_book_prices()
        comparison_rows = []

        for book in books:
            previous_price = previous_prices.get(book.title)

            if previous_price is None:
                status = "New Record"
                difference = 0.0
            else:
                difference = book.price_inr - float(previous_price)
                if difference > 0:
                    status = "Price Increased"
                elif difference < 0:
                    status = "Price Decreased"
                else:
                    status = "No Change"

            comparison_rows.append(
                {
                    "Book Title": book.title,
                    "Current Price (INR)": book.price_inr,
                    "Previous Price (INR)": previous_price,
                    "Difference (INR)": difference,
                    "Status": status,
                }
            )

        return pd.DataFrame(comparison_rows)

    def save_books(self, books: list[BookData]) -> None:
        """Append scraped book data to the Excel history file."""
        new_records = pd.DataFrame(
            [
                {
                    "Date & Time": book.timestamp,
                    "Book Title": book.title,
                    "Original Price (GBP)": book.original_price_gbp,
                    "Price (INR)": book.price_inr,
                    "Availability": book.availability,
                    "Product URL": book.product_url,
                }
                for book in books
            ],
            columns=self.BOOK_COLUMNS,
        )

        old_records = self.read_book_records()

        if old_records.empty:
            final_records = new_records
        else:
            final_records = pd.concat([old_records, new_records], ignore_index=True)

        final_records.to_excel(self.file_path, index=False, engine="openpyxl")
        self._adjust_column_widths()

    def export_summary_report(self, books: list[BookData], report_path: str) -> None:
        """Export a simple summary report to Excel."""
        dataframe = self.books_to_dataframe(books)

        if dataframe.empty:
            return

        cheapest = dataframe.loc[dataframe["Price (INR)"].idxmin()]
        expensive = dataframe.loc[dataframe["Price (INR)"].idxmax()]
        summary = pd.DataFrame(
            [
                {"Metric": "Total Books Scraped", "Value": len(dataframe)},
                {"Metric": "Cheapest Book", "Value": cheapest["Book Title"]},
                {"Metric": "Cheapest Price (INR)", "Value": cheapest["Price (INR)"]},
                {"Metric": "Most Expensive Book", "Value": expensive["Book Title"]},
                {"Metric": "Most Expensive Price (INR)", "Value": expensive["Price (INR)"]},
                {"Metric": "Average Book Price (INR)", "Value": round(dataframe["Price (INR)"].mean(), 2)},
                {"Metric": "Conversion Note", "Value": "Prices converted using 1 GBP = ₹115"},
            ],
            columns=self.SUMMARY_COLUMNS,
        )

        with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
            summary.to_excel(writer, sheet_name="Summary", index=False)
            dataframe.to_excel(writer, sheet_name="Current Books", index=False)

    def books_to_dataframe(self, books: list[BookData]) -> pd.DataFrame:
        """Convert book dataclass objects into a pandas DataFrame."""
        return pd.DataFrame(
            [
                {
                    "Date & Time": book.timestamp,
                    "Book Title": book.title,
                    "Original Price (GBP)": book.original_price_gbp,
                    "Price (INR)": book.price_inr,
                    "Availability": book.availability,
                    "Product URL": book.product_url,
                }
                for book in books
            ],
            columns=self.BOOK_COLUMNS,
        )

    def _normalize_book_records(self, dataframe: pd.DataFrame) -> pd.DataFrame:
        """Keep older Excel files compatible with the INR schema."""
        normalized = dataframe.copy()

        if "Original Price (GBP)" not in normalized.columns and "Price" in normalized.columns:
            normalized["Original Price (GBP)"] = normalized["Price"]

        if "Price (INR)" not in normalized.columns:
            if "Original Price (GBP)" in normalized.columns:
                normalized["Price (INR)"] = (
                    pd.to_numeric(normalized["Original Price (GBP)"], errors="coerce")
                    * self.GBP_TO_INR_RATE
                ).round(2)
            elif "Price" in normalized.columns:
                normalized["Price (INR)"] = (
                    pd.to_numeric(normalized["Price"], errors="coerce")
                    * self.GBP_TO_INR_RATE
                ).round(2)

        for column in self.BOOK_COLUMNS:
            if column not in normalized.columns:
                normalized[column] = None

        return normalized[self.BOOK_COLUMNS]

    def save_product(self, product: ProductData) -> None:
        """Append the current product details to the Excel file."""
        new_record = pd.DataFrame(
            [
                {
                    "Date & Time": product.timestamp,
                    "Product Name": product.name,
                    "Price": product.price,
                    "Rating": product.rating,
                    "Availability": product.availability,
                }
            ],
            columns=self.COLUMNS,
        )

        if self.file_path.exists():
            old_records = pd.read_excel(self.file_path, engine="openpyxl")
            if old_records.empty:
                final_records = new_record
            else:
                final_records = pd.concat([old_records, new_record], ignore_index=True)
        else:
            final_records = new_record

        final_records.to_excel(self.file_path, index=False, engine="openpyxl")
        self._adjust_column_widths()

    def _adjust_column_widths(self) -> None:
        """Improve Excel readability by adjusting column widths."""
        from openpyxl import load_workbook

        workbook = load_workbook(self.file_path)
        worksheet = workbook.active

        for column_cells in worksheet.columns:
            max_length = 0
            column_letter = column_cells[0].column_letter

            for cell in column_cells:
                if cell.value is not None:
                    max_length = max(max_length, len(str(cell.value)))

            worksheet.column_dimensions[column_letter].width = max_length + 3

        workbook.save(self.file_path)
