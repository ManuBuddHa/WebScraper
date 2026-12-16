# Book Scraper

A Python web scraper that collects book data (title, price, rating,
availability) from [Books to Scrape](https://books.toscrape.com/), a sandbox
site built for scraping practice, and saves it to a CSV file.

## Features
- Fetches pages with `requests` using a session, timeouts, and an honest
  User-Agent
- Parses HTML with BeautifulSoup using CSS selectors
- Follows "next" links to scrape all 50 pages (1000 books) instead of
  relying on a hardcoded page count
- Waits 1 second between requests to avoid overloading the server
- Retries temporary failures (429 and 5xx) with exponential backoff
- Raises clear errors when the page layout changes
- Stores prices as `Decimal` to avoid floating-point errors
- Writes a CSV that opens correctly in Excel

## Setup
```
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Usage
```
python scraper.py
```
This creates `books.csv` in the current folder.

Sample output:
```
title,price,rating,in_stock
A Light in the Attic,51.77,3,True
Tipping the Velvet,53.74,1,True
```

## Project structure
- `scraper.py`: fetching, parsing, pagination, and CSV export
- `tests/test_scraper.py`: offline tests using a small HTML sample
- `requirements.txt`: pinned dependencies

## Design notes
- Fetching and parsing are separate functions, so the parser can be tested
  without network access.
- Required elements fail loudly with `ParseError`; optional ones (such as the
  "next" link on the last page) are allowed to be missing.
- Only GET requests are retried, because they are idempotent.

## Running tests
```
pip install pytest
python -m pytest -v
```

## Responsible scraping
This project targets a site that explicitly permits practice scraping. For any
real site, check `robots.txt` and the terms of service first, keep the request
rate low, and identify your scraper honestly.