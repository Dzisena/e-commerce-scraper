"""HTML parsing logic and product data model."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from config import (
    NEXT_PAGE_SELECTOR,
    PRODUCT_AVAILABILITY_SELECTOR,
    PRODUCT_CARD_SELECTOR,
    PRODUCT_PRICE_SELECTOR,
    PRODUCT_TITLE_SELECTOR,
)


@dataclass(slots=True)
class Product:
    """Structured product data collected from an online store."""

    name: str
    price: float
    url: str
    availability: str


class ProductParser:
    """Parse product cards and pagination links from HTML pages."""

    def parse_products(self, html: str, page_url: str) -> list[Product]:
        """Return all products found on the current page."""
        soup = BeautifulSoup(html, "html.parser")
        product_cards = soup.select(PRODUCT_CARD_SELECTOR)

        return [
            product
            for product in (
                self._parse_product_card(card=card, page_url=page_url)
                for card in product_cards
            )
            if product is not None
        ]

    def parse_next_page_url(self, html: str, page_url: str) -> str | None:
        """Return absolute URL of the next page, if pagination exists."""
        soup = BeautifulSoup(html, "html.parser")
        next_page = soup.select_one(NEXT_PAGE_SELECTOR)

        if not next_page:
            return None

        href = next_page.get("href")
        if not href:
            return None

        return urljoin(page_url, href)

    def _parse_product_card(self, card: Tag, page_url: str) -> Product | None:
        """Parse one product card safely and skip invalid items."""
        title_element = card.select_one(PRODUCT_TITLE_SELECTOR)
        price_element = card.select_one(PRODUCT_PRICE_SELECTOR)
        availability_element = card.select_one(PRODUCT_AVAILABILITY_SELECTOR)

        if not title_element or not price_element or not availability_element:
            return None

        product_url = self._extract_product_url(title_element, page_url)
        product_name = self._extract_title(title_element)
        price = self._parse_price(price_element.get_text(strip=True))
        availability = self._normalize_text(availability_element.stripped_strings)

        return Product(
            name=product_name,
            price=price,
            url=product_url,
            availability=availability,
        )

    @staticmethod
    def _extract_product_url(title_element: Tag, page_url: str) -> str:
        href = title_element.get("href", "")
        return urljoin(page_url, href)

    @staticmethod
    def _extract_title(title_element: Tag) -> str:
        title = title_element.get("title")
        if isinstance(title, str) and title.strip():
            return title.strip()

        return title_element.get_text(strip=True)

    @staticmethod
    def _parse_price(raw_price: str) -> float:
        match = re.search(r"\d+(?:[.,]\d+)?", raw_price)
        if not match:
            return 0.0

        normalized_price = match.group(0).replace(",", ".")
        return float(normalized_price)

    @staticmethod
    def _normalize_text(parts: Iterable[str]) -> str:
        return " ".join(part.strip() for part in parts if part.strip())
