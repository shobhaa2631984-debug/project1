"""
Streamlit frontend for Website Price Tracker.

Run this file with:
    streamlit run app.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from excel_handler import ExcelHandler
from tracker import PriceTracker, ProductScrapingError


DEFAULT_URL = "https://books.toscrape.com/"
EXCEL_FILE = "product_prices.xlsx"
REPORT_FILE = "summary_report.xlsx"


def format_inr(value: float | int | None) -> str:
    """Format a numeric value as Indian Rupees for display."""
    if pd.isna(value):
        return "Not Available"

    amount = float(value)
    if amount < 0:
        return f"-₹{abs(amount):.2f}"

    return f"₹{amount:.2f}"


def configure_page() -> None:
    """Configure Streamlit page settings and custom styling."""
    st.set_page_config(
        page_title="Website Price Tracker",
        page_icon="WPT",
        layout="wide",
    )

    st.markdown(
        """
        <style>
        .main {
            background-color: #f7f9fc;
        }
        div[data-testid="stMetric"] {
            background-color: #1e293b;
            border: 1px solid #334155;
            border-radius: 8px;
            padding: 16px;
            box-shadow: 0 8px 20px rgba(15, 23, 42, 0.18);
        }
        div[data-testid="stMetric"] label,
        div[data-testid="stMetric"] label p {
            color: #cbd5e1 !important;
            font-weight: 600;
        }
        div[data-testid="stMetricValue"],
        div[data-testid="stMetricValue"] div,
        div[data-testid="stMetricValue"] span {
            color: #ffffff !important;
            font-weight: 800 !important;
        }
        div[data-testid="stMetricDelta"],
        div[data-testid="stMetricDelta"] div,
        div[data-testid="stMetricDelta"] span {
            color: #e2e8f0 !important;
            font-weight: 700 !important;
        }
        .stButton > button {
            border-radius: 6px;
            border: 0;
            background-color: #2563eb;
            color: white;
            font-weight: 600;
        }
        .stButton > button:hover {
            background-color: #1d4ed8;
            color: white;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def create_price_distribution_chart(dataframe: pd.DataFrame) -> plt.Figure:
    """Create a histogram showing price distribution."""
    figure, axis = plt.subplots(figsize=(8, 4))
    axis.hist(dataframe["Price (INR)"], bins=8, color="#2563eb", edgecolor="white")
    axis.set_title("Price Distribution")
    axis.set_xlabel("Price (INR)")
    axis.set_ylabel("Number of Books")
    axis.grid(axis="y", alpha=0.25)
    return figure


def create_bar_chart(dataframe: pd.DataFrame, title: str, color: str) -> plt.Figure:
    """Create a horizontal bar chart for book prices."""
    figure, axis = plt.subplots(figsize=(8, 5))
    axis.barh(dataframe["Book Title"], dataframe["Price (INR)"], color=color)
    axis.set_title(title)
    axis.set_xlabel("Price (INR)")
    axis.invert_yaxis()
    axis.grid(axis="x", alpha=0.25)
    return figure


def display_statistics(dataframe: pd.DataFrame) -> None:
    """Display total, cheapest, most expensive, and average price."""
    cheapest_book = dataframe.loc[dataframe["Price (INR)"].idxmin()]
    expensive_book = dataframe.loc[dataframe["Price (INR)"].idxmax()]

    column1, column2, column3, column4 = st.columns(4)
    column1.metric("Total Books Scraped", len(dataframe))
    column2.metric("Cheapest Book", cheapest_book["Book Title"], f"₹{cheapest_book['Price (INR)']:.2f}")
    column3.metric(
        "Most Expensive Book",
        expensive_book["Book Title"],
        f"₹{expensive_book['Price (INR)']:.2f}",
    )
    column4.metric("Average Book Price", f"₹{dataframe['Price (INR)'].mean():.2f}")


def display_price_tracking(comparison_dataframe: pd.DataFrame) -> None:
    """Show price change status based on previous Excel records."""
    status_counts = comparison_dataframe["Status"].value_counts()

    column1, column2, column3 = st.columns(3)
    column1.metric("Price Increased", int(status_counts.get("Price Increased", 0)))
    column2.metric("Price Decreased", int(status_counts.get("Price Decreased", 0)))
    column3.metric("No Change", int(status_counts.get("No Change", 0)))

    display_dataframe = comparison_dataframe.copy()
    price_columns = ["Current Price (INR)", "Previous Price (INR)", "Difference (INR)"]

    for column in price_columns:
        display_dataframe[column] = display_dataframe[column].apply(format_inr)

    st.dataframe(display_dataframe, use_container_width=True, hide_index=True)


def display_charts(dataframe: pd.DataFrame) -> None:
    """Display dashboard charts."""
    st.subheader("Dashboard")

    left_column, right_column = st.columns(2)

    with left_column:
        st.pyplot(create_price_distribution_chart(dataframe), clear_figure=True)

    top_expensive = dataframe.sort_values("Price (INR)", ascending=False).head(10)
    top_cheapest = dataframe.sort_values("Price (INR)", ascending=True).head(10)

    with right_column:
        st.pyplot(
            create_bar_chart(top_expensive, "Top 10 Most Expensive Books", "#dc2626"),
            clear_figure=True,
        )

    st.pyplot(
        create_bar_chart(top_cheapest, "Top 10 Cheapest Books", "#16a34a"),
        clear_figure=True,
    )


def main() -> None:
    """Run the Streamlit application."""
    configure_page()

    st.title("Website Price Tracker")
    st.write("Scrape book prices from Books to Scrape and track price changes over time.")
    st.info("Prices converted using 1 GBP = ₹115")

    tracker = PriceTracker()
    excel_handler = ExcelHandler(EXCEL_FILE)

    with st.sidebar:
        st.header("Input Section")
        website_url = st.text_input("Website URL", value=DEFAULT_URL)
        threshold = st.number_input(
            "Price alert threshold (INR)",
            min_value=0.0,
            value=3000.0,
            step=100.0,
        )
        scrape_button = st.button("Scrape Data", use_container_width=True)

    if scrape_button:
        try:
            with st.spinner("Scraping books from the first page..."):
                books = tracker.scrape_books_from_first_page(website_url)

            dataframe = excel_handler.books_to_dataframe(books)
            comparison_dataframe = excel_handler.compare_book_prices(books)

            st.session_state["books"] = books
            st.session_state["dataframe"] = dataframe
            st.session_state["comparison_dataframe"] = comparison_dataframe

            st.success("Data scraped successfully.")

        except ProductScrapingError as error:
            st.error(str(error))
        except Exception as error:
            st.error(f"Unexpected error: {error}")

    dataframe = st.session_state.get("dataframe")
    comparison_dataframe = st.session_state.get("comparison_dataframe")
    books = st.session_state.get("books")

    if dataframe is None or comparison_dataframe is None or books is None:
        st.info("Enter a Books to Scrape URL and click Scrape Data to begin.")
        return

    st.subheader("Results")
    results_dataframe = dataframe[["Book Title", "Price (INR)", "Availability"]].copy()
    results_dataframe["Price (INR)"] = results_dataframe["Price (INR)"].apply(format_inr)

    st.dataframe(
        results_dataframe,
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Statistics")
    display_statistics(dataframe)

    st.subheader("Price Tracking")
    display_price_tracking(comparison_dataframe)

    st.subheader("Alert Section")
    alert_books = dataframe[dataframe["Price (INR)"] < threshold]

    if alert_books.empty:
        st.info("No book is currently below the selected threshold.")
    else:
        st.error("PRICE DROP ALERT!")
        alert_dataframe = alert_books[["Book Title", "Price (INR)", "Availability"]].copy()
        alert_dataframe["Price (INR)"] = alert_dataframe["Price (INR)"].apply(format_inr)

        st.dataframe(
            alert_dataframe,
            use_container_width=True,
            hide_index=True,
        )

    display_charts(dataframe)

    st.subheader("Excel Section")
    left_column, right_column = st.columns(2)

    with left_column:
        if st.button("Save Data to Excel", use_container_width=True):
            excel_handler.save_books(books)
            st.success(f"Data saved successfully to {EXCEL_FILE}.")

    with right_column:
        if st.button("Export Summary Report", use_container_width=True):
            excel_handler.export_summary_report(books, REPORT_FILE)
            st.success(f"Summary report exported to {REPORT_FILE}.")

    if Path(EXCEL_FILE).exists():
        with open(EXCEL_FILE, "rb") as file:
            st.download_button(
                "Download Price History Excel",
                data=file,
                file_name=EXCEL_FILE,
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )


if __name__ == "__main__":
    main()
