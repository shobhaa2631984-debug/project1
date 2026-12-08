"""
Website Price Tracker - Main Application

This file contains the console-based user interface for the project.
It asks the user for a product URL and target price, then runs the
price-tracking workflow.
"""

from excel_handler import ExcelHandler
from tracker import PriceTracker, ProductData, ProductScrapingError


DEFAULT_DEMO_URL = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
DEFAULT_EXCEL_FILE = "product_prices.xlsx"


def print_header() -> None:
    """Display the application title."""
    print("=" * 43)
    print("Website Price Tracker")
    print("=" * 43)


def get_target_price() -> float:
    """Read and validate the target price from the user."""
    while True:
        user_input = input("Enter your target price: ").strip()

        try:
            target_price = float(user_input)
            if target_price < 0:
                print("Target price cannot be negative. Please try again.")
                continue
            return target_price
        except ValueError:
            print("Please enter a valid numeric price, for example: 1500")


def display_product_details(product: ProductData) -> None:
    """Print product details in a user-friendly format."""
    print()
    print(f"Product Name : {product.name}")
    print(f"Price        : {product.currency_symbol}{product.price:.2f}")
    print(f"Rating       : {product.rating}")
    print(f"Availability : {product.availability}")


def display_price_comparison(
    current_price: float,
    previous_price: float | None,
    currency_symbol: str,
) -> None:
    """Display previous price and price difference."""
    print()

    if previous_price is None:
        print("Previous Price : No previous record found")
        print("Price Change   : Not available")
        return

    difference = current_price - previous_price
    sign = "+" if difference > 0 else ""

    print(f"Previous Price : {currency_symbol}{previous_price:.2f}")
    print(f"Price Change   : {sign}{currency_symbol}{difference:.2f}")

    if difference < 0:
        print("Trend          : Price decreased")
    elif difference > 0:
        print("Trend          : Price increased")
    else:
        print("Trend          : No price change")


def display_alert(current_price: float, target_price: float, currency_symbol: str) -> None:
    """Show alert if the product price is below the target price."""
    print()
    print("ALERT:")

    if current_price < target_price:
        print("PRICE DROP ALERT!")
        print(
            f"Price has dropped below your target price of "
            f"{currency_symbol}{target_price:.2f}!"
        )
    else:
        print(
            f"No alert. Current price is above your target price of "
            f"{currency_symbol}{target_price:.2f}."
        )


def main() -> None:
    """Run the complete price tracker application."""
    print_header()

    print("Demo URL:")
    print(DEFAULT_DEMO_URL)
    print()

    url = input("Enter product URL or press Enter to use demo URL: ").strip()
    if not url:
        url = DEFAULT_DEMO_URL

    target_price = get_target_price()

    tracker = PriceTracker()
    excel_handler = ExcelHandler(DEFAULT_EXCEL_FILE)

    try:
        product = tracker.get_product_details(url)
        previous_price = excel_handler.get_latest_price(product.name)
        excel_handler.save_product(product)

        display_product_details(product)
        display_price_comparison(
            current_price=product.price,
            previous_price=previous_price,
            currency_symbol=product.currency_symbol,
        )
        display_alert(
            current_price=product.price,
            target_price=target_price,
            currency_symbol=product.currency_symbol,
        )

        print()
        print("Data successfully saved to Excel.")

    except ProductScrapingError as error:
        print()
        print("Scraping Error:")
        print(error)
    except OSError as error:
        print()
        print("Excel/File Error:")
        print(f"Unable to save or read Excel file. Details: {error}")
    except Exception as error:
        print()
        print("Unexpected Error:")
        print(f"Something went wrong. Details: {error}")

    print()
    print("=" * 43)


if __name__ == "__main__":
    main()
