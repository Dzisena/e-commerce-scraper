"""Application entry point for the portfolio web scraper."""

from __future__ import annotations

from config import (
    BASE_URL,
    CSV_OUTPUT_PATH,
    EXCEL_OUTPUT_PATH,
    LOG_FILE_PATH,
    REQUEST_DELAY,
    REQUEST_HEADERS,
    REQUEST_TIMEOUT,
)
from scraper.exporter import DataExporter
from scraper.scraper import ProductScraper


def main() -> None:
    """Run scraping, export data, and print a short analytics report."""
    scraper = ProductScraper(
        base_url=BASE_URL,
        headers=REQUEST_HEADERS,
        timeout=REQUEST_TIMEOUT,
        delay=REQUEST_DELAY,
        log_file=LOG_FILE_PATH,
    )
    products = scraper.scrape()

    exporter = DataExporter(products=products)
    exporter.to_csv(CSV_OUTPUT_PATH)
    exporter.to_excel(EXCEL_OUTPUT_PATH)

    report = exporter.build_report()

    print("\nParsing completed successfully.")
    print(f"Total products found: {report.total_products}")
    print(f"Average price: {report.average_price:.2f}")

    if report.most_expensive_product:
        print(
            "Most expensive product: "
            f"{report.most_expensive_product.name} "
            f"({report.most_expensive_product.price:.2f})"
        )

    if report.cheapest_product:
        print(
            "Cheapest product: "
            f"{report.cheapest_product.name} "
            f"({report.cheapest_product.price:.2f})"
        )

    print(f"CSV saved to: {CSV_OUTPUT_PATH}")
    print(f"Excel saved to: {EXCEL_OUTPUT_PATH}")
    print(f"Log file: {LOG_FILE_PATH}")


if __name__ == "__main__":
    main()
