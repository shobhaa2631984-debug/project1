# Website Price Tracker

## Project Abstract

Website Price Tracker is a Python and Streamlit application that scrapes book information from `https://books.toscrape.com`, converts the original British Pound prices into Indian Rupees, displays the extracted data in a simple dashboard, stores price history in Excel, and compares current prices with previous records. The application also generates a price drop alert when any book price is below the user-defined INR threshold.

This project is suitable for a 3rd-semester engineering student because it demonstrates web scraping, data handling, Excel automation, modular programming, charts, and a beginner-friendly frontend.

## Aim

To develop a simple web-based Python application that extracts book prices from an e-commerce demo website, stores the results in Excel, tracks historical prices, and displays alerts and visual reports.

## Objectives

1. Fetch webpage content using `requests`.
2. Parse HTML using `BeautifulSoup`.
3. Extract book title, original GBP price, converted INR price, and stock availability.
4. Extract all books from the first page of Books to Scrape.
5. Display extracted books in a Streamlit table.
6. Show statistics such as total books, cheapest book, most expensive book, and average price.
7. Store scraped data in an Excel file with timestamp.
8. Maintain price history using previous Excel records.
9. Compare current prices with previous records.
10. Detect price increased, price decreased, and no change.
11. Display price drop alerts based on a user-defined INR threshold.
12. Visualize data using charts.
13. Export a summary report to Excel.

## Technologies Used

- Python 3
- Streamlit
- Requests
- BeautifulSoup
- Pandas
- OpenPyXL
- Matplotlib

## Software Requirements

- Python 3.10 or later
- Visual Studio Code, PyCharm, or any Python IDE
- Web browser
- Internet connection

## Hardware Requirements

- Processor: Intel i3 or equivalent
- RAM: Minimum 4 GB
- Storage: Minimum 100 MB free space
- Operating System: Windows, Linux, or macOS

## Project Structure

```text
Website_Price_Tracker/
|
+-- app.py
+-- main.py
+-- tracker.py
+-- excel_handler.py
+-- requirements.txt
+-- product_prices.xlsx
+-- README.md
+-- screenshots/
```

## Website for Scraping

```text
https://books.toscrape.com
```

This website is designed for practicing web scraping.

## Data Extracted

| Field | Description |
|---|---|
| Book Title | Name of the book |
| Original Price (GBP) | Price scraped from the website |
| Price (INR) | Price converted using 1 GBP = ₹115 |
| Stock Availability | Availability status |
| Timestamp | Date and time of scraping |
| Product URL | Link to the book detail page |

## Currency Conversion

The website shows book prices in British Pounds. This project converts every price to Indian Rupees using:

```text
INR Price = GBP Price x 115
```

All dashboard tables, statistics, alerts, price tracking comparisons, and charts use INR prices. The original GBP price is stored in Excel only for reference.

## Installation Guide

1. Open terminal or command prompt.
2. Move to the project folder:

```bash
cd Website_Price_Tracker
```

3. Install required packages:

```bash
pip install -r requirements.txt
```

## Running the Streamlit Frontend

```bash
streamlit run app.py
```

The application opens in the browser.

## Streamlit Frontend Features

1. Project title: Website Price Tracker
2. Website URL input field
3. Price alert threshold input field in INR
4. Scrape Data button
5. Results table with book title, price, and availability
6. Statistics section
7. Excel save button
8. Success message after saving
9. Price tracking section
10. Price drop alert section
11. Price distribution chart
12. Top 10 most expensive books chart
13. Top 10 cheapest books chart
14. Summary report export

## Console Version

The original console version is still available:

```bash
python main.py
```

## Excel Output

The file `product_prices.xlsx` stores historical records in this format:

| Date & Time | Book Title | Original Price (GBP) | Price (INR) | Availability | Product URL |
|---|---|---|---|---|---|
| 2026-06-22 20:30:00 | A Light in the Attic | 51.77 | 5953.55 | In stock | https://books.toscrape.com/... |

## Summary Report

The Streamlit app can export `summary_report.xlsx` with:

- Total books scraped
- Cheapest book
- Cheapest price in INR
- Most expensive book
- Most expensive price in INR
- Average book price in INR
- Currency conversion note
- Current scraped book data

## Algorithm

1. Start the Streamlit application.
2. Display title and input controls.
3. Accept website URL and price alert threshold.
4. When Scrape Data is clicked, validate the URL.
5. Fetch HTML content using `requests`.
6. Parse HTML content using `BeautifulSoup`.
7. Find all book cards from the first page.
8. Extract book title, original GBP price, availability, and product URL.
9. Convert GBP price to INR using 1 GBP = ₹115.
10. Convert extracted data into a pandas DataFrame.
11. Display INR prices in a Streamlit table.
12. Calculate total books, cheapest book, most expensive book, and average INR price.
13. Read previous records from Excel.
14. Compare current INR prices with previous INR prices.
15. Display price increased, price decreased, and no change counts.
16. If any INR price is below the threshold, display PRICE DROP ALERT.
17. Display charts using Matplotlib.
18. Save current data to Excel when Save Data to Excel is clicked.
19. Export summary report when Export Summary Report is clicked.
20. Stop.

## Flowchart

```text
START
  |
  v
Open Streamlit App
  |
  v
Enter URL and Threshold
  |
  v
Click Scrape Data
  |
  v
Fetch Webpage using requests
  |
  v
Connection Successful?
  |---- No ----> Show Error ----> STOP
  |
 Yes
  |
  v
Parse HTML using BeautifulSoup
  |
  v
Extract All Books from First Page
  |
  v
Convert GBP Prices to INR
  |
  v
Display Results Table
  |
  v
Calculate Statistics
  |
  v
Read Previous Excel Records
  |
  v
Compare Current and Previous Prices
  |
  v
Show Price Increased / Decreased / No Change
  |
  v
Any Price Below Threshold?
  |---- Yes ----> Display PRICE DROP ALERT
  |---- No -----> Display No Alert Message
  |
  v
Display Charts
  |
  v
Save Data or Export Report
  |
  v
STOP
```

## Expected Output

After clicking Scrape Data, the dashboard displays:

- A table of books from the first page
- Total Books Scraped
- Cheapest Book
- Most Expensive Book
- Average Book Price in INR
- Price Increased count
- Price Decreased count
- No Change count
- Price distribution chart
- Top 10 most expensive books chart
- Top 10 cheapest books chart
- PRICE DROP ALERT if applicable
- Note: Prices converted using 1 GBP = ₹115

## Important HTML Selectors

```text
Book card    : article.product_pod
Book title   : h3 a
Book price   : p.price_color
Availability : p.instock.availability
```

## Error Handling

The project handles:

- Invalid URL
- Connection errors
- Request timeout
- HTTP errors
- Missing book elements
- Excel reading and writing errors
- Empty scraping result

## Viva Questions and Answers

### 1. What is the main purpose of this project?

The main purpose is to scrape book prices from a website, store the data in Excel, track price history, and display price alerts.

### 2. Why is Streamlit used?

Streamlit is used to create a simple web frontend for Python programs without needing HTML, CSS, or JavaScript.

### 3. What is the use of the requests library?

The `requests` library sends an HTTP request to the website and fetches the webpage content.

### 4. What is BeautifulSoup?

BeautifulSoup is a Python library used to parse HTML and extract required data from webpages.

### 5. Why is pandas used?

Pandas is used to store scraped data in DataFrames, calculate statistics, and write data to Excel.

### 6. Why is OpenPyXL required?

OpenPyXL is used by pandas to read and write `.xlsx` Excel files.

### 7. What is price history?

Price history is the record of prices collected at different times. It helps compare current and previous prices.

### 8. How does the application detect price changes?

It reads the previous INR price of each book from Excel and compares it with the current INR price.

### 9. What is a price threshold?

A price threshold is the target INR price entered by the user. If any book price is below this value, an alert is shown.

### 10. How are book prices converted into Indian Rupees?

The original GBP price is multiplied by 115. For example, GBP 51.77 becomes ₹5953.55.

### 11. What charts are used in this project?

The project uses a price distribution chart, top 10 most expensive books chart, and top 10 cheapest books chart.

### 12. Can this project scrape every website?

No. The selectors are designed for Books to Scrape. Other websites may need different selectors and may block scraping.

### 13. What is the benefit of modular programming here?

Modular programming separates scraping, Excel handling, and frontend code, making the project easier to understand and maintain.

## Future Enhancements

1. Scrape all pages instead of only the first page.
2. Add email alerts.
3. Add scheduled daily scraping.
4. Store data in a database.
5. Add user login.
6. Add category-wise filters.
7. Add downloadable charts.
8. Deploy the dashboard online.

## Conclusion

Website Price Tracker shows how Python can be used to build a practical web scraping and data analysis application. It combines `requests`, `BeautifulSoup`, `pandas`, `openpyxl`, `matplotlib`, and `Streamlit` to create a complete beginner-friendly dashboard. The project extracts book data, converts GBP prices to INR, stores price history, compares prices, generates alerts, and exports reports, making it suitable for academic submission and viva presentation.
