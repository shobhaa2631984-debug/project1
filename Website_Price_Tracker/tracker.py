"""
Web scraping module for Website Price Tracker.

This module fetches a webpage, parses its HTML, and extracts product
information. It uses a demo website named "Books to Scrape", which is
created for practicing web scraping.
"""

from dataclasses import dataclass
from datetime import datetime
import re
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


class ProductScrapingError(Exception):
    """Custom exception for product scraping related errors."""


@dataclass
class ProductData:
    """Stores product information extracted from the webpage."""

    timestamp: str
    name: str
    price: float
    rating: str
    availability: str
    currency_symbol: str


@dataclass
class BookData:
    """Stores book information extracted from the listing page."""

    timestamp: str
    title: str
    original_price_gbp: float
    price_inr: float
    availability: str
    product_url: str


class PriceTracker:
    """Fetches product and book-listing details from Books to Scrape."""

    REQUEST_TIMEOUT = 15
    GBP_TO_INR_RATE = 115

    def __init__(self) -> None:
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0 Safari/537.36"
            )
        }

    def get_product_details(self, url: str) -> ProductData:
        """Fetch, parse, and return product details from the given URL."""
        if not url.startswith(("http://", "https://")):
            raise ProductScrapingError("Invalid URL. URL must start with http:// or https://")

        html = self._fetch_webpage(url)
        soup = BeautifulSoup(html, "html.parser")

        name = self._extract_name(soup)
        price_text = self._extract_price_text(soup)
        price = self._convert_price_to_float(price_text)
        currency_symbol = self._extract_currency_symbol(price_text)
        rating = self._extract_rating(soup)
        availability = self._extract_availability(soup)

        return ProductData(
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            name=name,
            price=price,
            rating=rating,
            availability=availability,
            currency_symbol=currency_symbol,
        )

    def scrape_books_from_first_page(self, url: str) -> list[BookData]:
        """Extract all books available on the first listing page."""
        if not url.startswith(("http://", "https://")):
            raise ProductScrapingError("Invalid URL. URL must start with http:// or https://")

        html = self._fetch_webpage(url)
        soup = BeautifulSoup(html, "html.parser")
        book_cards = soup.select("article.product_pod")

        if not book_cards:
            raise ProductScrapingError(
                "No books were found. Please enter a Books to Scrape listing page URL."
            )

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        books = []

        for card in book_cards:
            title_element = card.select_one("h3 a")
            price_element = card.select_one("p.price_color")
            availability_element = card.select_one("p.instock.availability")

            if title_element is None or price_element is None:
                continue

            price_text = price_element.get_text(strip=True)
            original_price_gbp = self._convert_price_to_float(price_text)
            product_link = title_element.get("href", "")

            books.append(
                BookData(
                    timestamp=timestamp,
                    title=title_element.get("title", "").strip(),
                    original_price_gbp=original_price_gbp,
                    price_inr=round(original_price_gbp * self.GBP_TO_INR_RATE, 2),
                    availability=self._clean_text(availability_element),
                    product_url=urljoin(url, product_link),
                )
            )

        if not books:
            raise ProductScrapingError("Book details were found, but none could be extracted.")

        return books

    def _fetch_webpage(self, url: str) -> str:
        """Fetch webpage content using requests."""
        try:
            response = requests.get(url, headers=self.headers, timeout=self.REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.text
        except requests.exceptions.MissingSchema as error:
            raise ProductScrapingError("Invalid URL format.") from error
        except requests.exceptions.ConnectionError as error:
            raise ProductScrapingError("Connection error. Please check your internet connection.") from error
        except requests.exceptions.Timeout as error:
            raise ProductScrapingError("Request timed out. Please try again later.") from error
        except requests.exceptions.HTTPError as error:
            raise ProductScrapingError(f"HTTP error occurred: {error}") from error
        except requests.exceptions.RequestException as error:
            raise ProductScrapingError(f"Unable to fetch webpage: {error}") from error

    def _extract_name(self, soup: BeautifulSoup) -> str:
        """Extract product name from page heading."""
        product_name = soup.select_one("div.product_main h1")

        if product_name is None:
            raise ProductScrapingError("Product name element was not found on the page.")

        return product_name.get_text(strip=True)

    def _extract_price_text(self, soup: BeautifulSoup) -> str:
        """Extract product price as text."""
        price = soup.select_one("p.price_color")

        if price is None:
            raise ProductScrapingError("Product price element was not found on the page.")

        return price.get_text(strip=True)

    def _convert_price_to_float(self, price_text: str) -> float:
        """Convert price text such as '£51.77' or '₹1499' into a float."""
        cleaned_price = re.sub(r"[^0-9.]", "", price_text)

        if not cleaned_price:
            raise ProductScrapingError("Price value could not be converted to a number.")

        return float(cleaned_price)

    def _extract_currency_symbol(self, price_text: str) -> str:
        """Extract currency symbol from price text."""
        match = re.search(r"[^0-9.,\s]+", price_text)
        return match.group(0) if match else ""

    def _extract_rating(self, soup: BeautifulSoup) -> str:
        """Extract product rating from star-rating class."""
        rating = soup.select_one("p.star-rating")

        if rating is None:
            return "Not Available"

        rating_words = ["One", "Two", "Three", "Four", "Five"]
        class_names = rating.get("class", [])

        for class_name in class_names:
            if class_name in rating_words:
                return class_name

        return "Not Available"

    def _extract_availability(self, soup: BeautifulSoup) -> str:
        """Extract availability status."""
        availability = soup.select_one("p.instock.availability")

        if availability is None:
            return "Not Available"

        return self._clean_text(availability)

    def _clean_text(self, element: BeautifulSoup | None) -> str:
        """Return clean text from a BeautifulSoup element."""
        if element is None:
            return "Not Available"

        return " ".join(element.get_text(strip=True).split())
