"""Data export and reporting utilities."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd

from scraper.parser import Product


@dataclass(slots=True)
class ScrapingReport:
    """Summary metrics for a completed scraping run."""

    total_products: int
    average_price: float
    most_expensive_product: Product | None
    cheapest_product: Product | None


class DataExporter:
    """Export product data to files and calculate report metrics."""

    def __init__(self, products: list[Product]) -> None:
        self.products = products

    def to_csv(self, output_path: Path) -> None:
        """Save products to a CSV file."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self._to_dataframe().to_csv(output_path, index=False, encoding="utf-8-sig")

    def to_excel(self, output_path: Path) -> None:
        """Save products to an Excel workbook."""
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self._to_dataframe().to_excel(output_path, index=False, engine="openpyxl")

    def build_report(self) -> ScrapingReport:
        """Build a report with total count and price statistics."""
        if not self.products:
            return ScrapingReport(
                total_products=0,
                average_price=0.0,
                most_expensive_product=None,
                cheapest_product=None,
            )

        prices = [product.price for product in self.products]

        return ScrapingReport(
            total_products=len(self.products),
            average_price=sum(prices) / len(prices),
            most_expensive_product=max(
                self.products,
                key=lambda product: product.price,
            ),
            cheapest_product=min(
                self.products,
                key=lambda product: product.price,
            ),
        )

    def _to_dataframe(self) -> pd.DataFrame:
        """Convert collected product objects to a Pandas DataFrame."""
        rows: list[dict[str, Any]] = [
            {
                "Name": product.name,
                "Price": product.price,
                "URL": product.url,
                "Availability": product.availability,
            }
            for product in self.products
        ]

        return pd.DataFrame(rows, columns=["Name", "Price", "URL", "Availability"])
