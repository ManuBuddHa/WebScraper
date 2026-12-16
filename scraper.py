from dataclasses import dataclass
from decimal import Decimal

import requests
from bs4 import BeautifulSoup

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

if __name__ == "__main__":
    books = parse_books(fetch_page(BASE_URL))
    print(f"Found {len(books)} books")
    for book in books[:5]:
        print(f"{book.title} | {book.price} | {book.rating} stars | in stock: {book.in_stock}")
    print("Total price of all books:", sum(b.price for b in books))
        