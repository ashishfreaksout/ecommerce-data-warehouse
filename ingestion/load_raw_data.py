"""
Starter ingestion script for the E-Commerce Data Warehouse Pipeline.

This file is intentionally a skeleton for the first project step. In a later
step, the placeholder load function can be expanded to bulk-load each CSV from
data/raw into the matching PostgreSQL raw table.
"""

from pathlib import Path
import os

import psycopg2
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


CSV_TO_RAW_TABLE = {
    "olist_customers_dataset.csv": "raw.olist_customers",
    "olist_orders_dataset.csv": "raw.olist_orders",
    "olist_order_items_dataset.csv": "raw.olist_order_items",
    "olist_products_dataset.csv": "raw.olist_products",
    "olist_order_payments_dataset.csv": "raw.olist_order_payments",
    "olist_sellers_dataset.csv": "raw.olist_sellers",
    "olist_order_reviews_dataset.csv": "raw.olist_order_reviews",
}


def get_database_connection():
    """
    Create a PostgreSQL connection using environment variables.

    Defaults match docker-compose.yml so the project works locally without an
    .env file during early development.
    """
    load_dotenv(PROJECT_ROOT / ".env")

    return psycopg2.connect(
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=os.getenv("POSTGRES_PORT", "5432"),
        database=os.getenv("POSTGRES_DB", "ecommerce_dw"),
        user=os.getenv("POSTGRES_USER", "ecommerce_user"),
        password=os.getenv("POSTGRES_PASSWORD", "ecommerce_password"),
    )


def show_expected_files():
    """Print the raw CSV files this project expects in data/raw."""
    print("Expected raw CSV files:")
    for file_name in CSV_TO_RAW_TABLE:
        file_path = RAW_DATA_DIR / file_name
        status = "found" if file_path.exists() else "missing"
        print(f"  - {file_name}: {status}")


def load_csv_to_raw_table(csv_path: Path, table_name: str):
    """
    Placeholder for loading one CSV file into PostgreSQL.

    Later implementation idea:
    - open the CSV file
    - use PostgreSQL COPY for efficient loading
    - commit the transaction
    - log how many rows were loaded
    """
    print(f"TODO: load {csv_path.name} into {table_name}")


def main():
    """
    Entry point for the ingestion script.

    For now, this confirms which raw files are present and shows the intended
    table mapping. The actual data load will be implemented in the next stage.
    """
    show_expected_files()

    print("\nPlanned CSV to table mapping:")
    for file_name, table_name in CSV_TO_RAW_TABLE.items():
        load_csv_to_raw_table(RAW_DATA_DIR / file_name, table_name)


if __name__ == "__main__":
    main()

