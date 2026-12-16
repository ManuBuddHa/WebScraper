import csv
from decimal import Decimal

import pytest

from scraper import (
    Book,
    ParseError,
    find_next_url,
    parse_books,
    parse_price,
    save_books,
)

SAMPLE_HTML = """
<html><body>
  <article class="product_pod">
    <p class="star-rating Three"></p>
    <h3><a href="a.html" title="A Light in the Attic">A Light in the ...</a></h3>
    <div class="product_price">
      <p class="price_color">£51.77</p>
      <p class="instock availability">
        <i class="icon-ok"></i>
        In stock
      </p>
    </div>
  </article>
</body></html>
"""


def test_parse_price_removes_currency_symbol():
    assert parse_price("£51.77") == Decimal("51.77")


def test_parse_books_extracts_fields():
    books = parse_books(SAMPLE_HTML)
    assert books == [
        Book(
            title="A Light in the Attic",
            price=Decimal("51.77"),
            rating=3,
            in_stock=True,
        )
    ]


def test_missing_price_raises_parse_error():
    broken_html = SAMPLE_HTML.replace('<p class="price_color">£51.77</p>', "")
    with pytest.raises(ParseError):
        parse_books(broken_html)


def test_save_books_keeps_commas_in_titles(tmp_path):
    path = tmp_path / "books.csv"
    title = "Starving Hearts (Triangular Trade Trilogy, #1)"
    save_books([Book(title, Decimal("13.99"), 2, True)], path)
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 1
    assert rows[0]["title"] == title
    assert rows[0]["price"] == "13.99"


def test_find_next_url_returns_absolute_url():
    html = '<ul><li class="next"><a href="page-2.html">next</a></li></ul>'
    result = find_next_url(html, "https://books.toscrape.com/")
    assert result == "https://books.toscrape.com/page-2.html"


def test_find_next_url_returns_none_on_last_page():
    assert find_next_url("<ul></ul>", "https://books.toscrape.com/page-50.html") is None