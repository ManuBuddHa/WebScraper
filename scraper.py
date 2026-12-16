import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
HEADERS = {"User-Agent":"learning-scraper/1.0 (student project)"}

def fetch_page(url:str)->str:
    response = requests.get(url,headers=HEADERS,timeout=10)
    response.raise_for_status()
    response.encoding = "utf-8"
    return response.text

def parse_books(html:str)->list[dict]:
    soup = BeautifulSoup(html,"html.parser")
    books = []
    for article in soup.select("article.product_pod"):
        title = article.h3.a["title"]
        price = article.select_one("p.price_color").get_text(strip=True)
        books.append({"title":title,"price":price})
    return books

if __name__ == "__main__":
    html = fetch_page(BASE_URL)
    books = parse_books(html)
    print(f"Found {len(books)} Books")
    for book in books:
        print(book)