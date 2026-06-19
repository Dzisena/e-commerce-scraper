"""Network layer and scraping workflow."""

from __future__ import annotations

import logging
import time
from pathlib import Path

import requests
from requests import Response, Session
from requests.exceptions import RequestException

from scraper.parser import Product, ProductParser


class ProductScraper:
    """Collect product data from a paginated online store."""

    def __init__(
        self,
        base_url: str,
        headers: dict[str, str],
        timeout: int,
        delay: float,
        log_file: Path,
    ) -> None:
        self.base_url = base_url
        self.headers = headers
        self.timeout = timeout
        self.delay = delay
        self.parser = ProductParser()
        self.session: Session = requests.Session()
        self.session.headers.update(headers)
        self.logger = self._setup_logger(log_file)

    def scrape(self) -> list[Product]:
        """Scrape all products from all available pages."""
        products: list[Product] = []
        current_url: str | None = self.base_url
        page_number = 1

        self.logger.info("Scraping started from %s", self.base_url)

        while current_url:
            print(f"Parsing page {page_number}: {current_url}")
            self.logger.info("Parsing page %s: %s", page_number, current_url)

            response = self._fetch_page(current_url)
            if response is None:
                break

            page_products = self.parser.parse_products(
                html=response.text,
                page_url=current_url,
            )
            products.extend(page_products)

            print(
                f"Found {len(page_products)} products on page {page_number}. "
                f"Total: {len(products)}"
            )
            self.logger.info(
                "Found %s products on page %s. Total: %s",
                len(page_products),
                page_number,
                len(products),
            )

            current_url = self.parser.parse_next_page_url(
                html=response.text,
                page_url=current_url,
            )
            page_number += 1

            if current_url:
                time.sleep(self.delay)

        self.logger.info("Scraping finished. Total products: %s", len(products))
        return products

    def _fetch_page(self, url: str) -> Response | None:
        """Load one page and handle network or HTTP errors."""
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            return response
        except RequestException as error:
            self.logger.exception("Failed to fetch page %s: %s", url, error)
            print(f"Network error. Page skipped: {url}")
            return None

    @staticmethod
    def _setup_logger(log_file: Path) -> logging.Logger:
        """Create a file logger for scraper runtime events."""
        log_file.parent.mkdir(parents=True, exist_ok=True)

        logger = logging.getLogger("product_scraper")
        logger.setLevel(logging.INFO)
        logger.handlers.clear()

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(
            logging.Formatter(
                "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
            )
        )

        logger.addHandler(file_handler)
        return logger
