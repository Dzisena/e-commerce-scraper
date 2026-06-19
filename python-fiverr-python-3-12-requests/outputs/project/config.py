"""Project settings for the web scraper.

Change BASE_URL and CSS selectors when adapting this scraper to another store.
The default target is a public demo website designed for scraping practice.
"""

from __future__ import annotations

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
LOGS_DIR = ROOT_DIR / "logs"

# Replace this URL with a category or listing page from another store.
BASE_URL = "https://books.toscrape.com/catalogue/page-1.html"

REQUEST_TIMEOUT = 15
REQUEST_DELAY = 0.5
REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/126.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}

# CSS selectors are centralized to make the scraper easy to adapt.
PRODUCT_CARD_SELECTOR = "article.product_pod"
PRODUCT_TITLE_SELECTOR = "h3 a"
PRODUCT_PRICE_SELECTOR = ".price_color"
PRODUCT_AVAILABILITY_SELECTOR = ".availability"
NEXT_PAGE_SELECTOR = "li.next a"

CSV_OUTPUT_PATH = DATA_DIR / "products.csv"
EXCEL_OUTPUT_PATH = DATA_DIR / "products.xlsx"
LOG_FILE_PATH = LOGS_DIR / "scraper.log"
