import csv
import time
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

@dataclass
class Book:
    title: str
    price: Decimal
    rating: int
    in_stock: bool
    
def parse_price(text:str) -> Decimal:
    return Decimal(text.replace("£", "").strip())

def parse_rating(article) -> int:
    classes = article.select_one("p.star-rating")["class"]
    word = next(c for c in classes if c!= "star-rating")
    return RATINGS[word]

def fetch_page(url:str)->str:
    response = requests.get(url,headers=HEADERS,timeout=10)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text

def parse_books(html:str)->list[dict]:
    soup = BeautifulSoup(html,"html.parser")
    books = []
    for article in soup.select("article.product_pod"):
        books.append(
            Book(
                title = article.h3.a["title"],
                price = parse_price(article.select_one("p.price_color").get_text(strip=True)),
                rating = parse_rating(article),
                in_stock="In Stock" in article.select_one("p.availability").get_text(strip=True),   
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
    while url:
        print(f"Scarping {url}")
        html = fetch_page(url)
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

if __name__ == "__main__":
    books = scrap_all()
    output = Path("books.csv")
    save_books(books, output)
    print(f"Saved {len(books)} books to {output}")