import csv
import time
import sys
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from urllib.parse import urljoin
from dataclasses import dataclass, asdict, fields
from pathlib import Path
from decimal import Decimal

import requests
from bs4 import BeautifulSoup

DELAY_SECONDS = 1
BASE_URL = "https://books.toscrape.com/"
HEADERS = {"User-Agent":"learning-scraper/1.0 (student project)"}
RATINGS = {"One":1,"Two":2,"Three":3,"Four":4,"Five":5}

class ParseError(Exception):
    """Raised when the page doesn't have the structure we expect."""


def select_required(parent, selector: str):
    element = parent.select_one(selector)
    if element is None:
        raise ParseError(
            f"Expected an element matching '{selector}' but found none. "
            "The page layout may have changed."
        )
    return element

@dataclass
class Book:
    title: str
    price: Decimal
    rating: int
    in_stock: bool
    
def parse_price(text:str) -> Decimal:
    return Decimal(text.replace("£", "").strip())

def parse_rating(article) -> int:
    classes = select_required(article, "p.star-rating")["class"]
    word = next(c for c in classes if c != "star-rating")
    return RATINGS[word]

def make_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)
    retry = Retry(
        total=3,
        backoff_factor=1,
        status_forcelist=[429, 500, 502, 503, 504],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


def fetch_page(url: str, session: requests.Session) -> str:
    response = session.get(url, timeout=10)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text

def parse_books(html: str) -> list[Book]:
    soup = BeautifulSoup(html, "html.parser")
    books = []
    for article in soup.select("article.product_pod"):
        books.append(
            Book(
                title=select_required(article, "h3 a")["title"],
                price=parse_price(select_required(article, "p.price_color").get_text(strip=True)),
                rating=parse_rating(article),
                in_stock="In stock" in select_required(article, "p.availability").get_text(strip=True),
            )
        )
    return books

def find_next_url(html:str,current_url:str)->str | None:
    soup = BeautifulSoup(html,"html.parser")
    link = soup.select_one("li.next a")
    if link is None:
        return None
    return urljoin(current_url,link["href"])

def scrap_all(start_url: str = BASE_URL,max_pages:int|None=None) -> list[Book]:
    books = []
    url = start_url
    pages = 0
    session = make_session()
    while url:
        print(f"Scarping {url}")
        html = fetch_page(url,session)
        books.extend(parse_books(html))
        pages+=1
        if max_pages is not None and pages>= max_pages:
            break
        url = find_next_url(html,url)
        if url:
            time.sleep(DELAY_SECONDS)
    return books

def save_books(books: list[Book], path: Path) -> None:
    fieldnames = [f.name for f in fields(Book)]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for book in books:
            writer.writerow(asdict(book))

def main() -> int:
    try:
        books = scrape_all()
    except requests.RequestException as error:
        print(f"Network error: {error}", file=sys.stderr)
        return 1
    except ParseError as error:
        print(f"Parse error: {error}", file=sys.stderr)
        return 1
    output = Path("books.csv")
    save_books(books, output)
    print(f"Saved {len(books)} books to {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())