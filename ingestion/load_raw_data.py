import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"


CSV_TO_RAW_TABLE = {
    "olist_customers_dataset.csv": "raw_customers",
    "olist_orders_dataset.csv": "raw_orders",
    "olist_order_items_dataset.csv": "raw_order_items",
    "olist_products_dataset.csv": "raw_products",
    "olist_order_payments_dataset.csv": "raw_payments",
    "olist_sellers_dataset.csv": "raw_sellers",
    "olist_order_reviews_dataset.csv": "raw_reviews",
}


def build_database_url() -> URL:
    """
    Build a SQLAlchemy database URL from environment variables.

    The default values match docker-compose.yml, so a .env file is optional
    during local development.
    """
    load_dotenv(PROJECT_ROOT / ".env")

    return URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("POSTGRES_USER", "postgres"),
        password=os.getenv("POSTGRES_PASSWORD", "postgres"),
        host=os.getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.getenv("POSTGRES_DB", "ecommerce_dw"),
    )


def get_existing_csv_files() -> list[tuple[Path, str]]:
    """Return the expected CSV files that are currently available."""
    existing_files = []

    for file_name, table_name in CSV_TO_RAW_TABLE.items():
        csv_path = RAW_DATA_DIR / file_name

        if not csv_path.exists():
            print(f"SKIP: {file_name} was not found in {RAW_DATA_DIR}")
            continue

        existing_files.append((csv_path, table_name))

    return existing_files


def load_csv_to_table(engine, csv_path: Path, table_name: str) -> int:
    """Load one CSV file into PostgreSQL and return the loaded row count."""
    print(f"LOADING: {csv_path.name} -> {table_name}")

    # Keep raw ingestion simple: load source columns as text and leave type
    # casting/business rules for later transformation layers.
    dataframe = pd.read_csv(csv_path, dtype=str, keep_default_na=False)

    # During local development, dbt views may already depend on raw tables.
    # Dropping with CASCADE lets the pipeline reload raw data first, then dbt
    # recreates the staging and mart layers later in the DAG.
    with engine.begin() as connection:
        connection.execute(text(f'DROP TABLE IF EXISTS public."{table_name}" CASCADE'))

    dataframe.to_sql(
        name=table_name,
        con=engine,
        schema="public",
        if_exists="append",
        index=False,
        chunksize=1_000,
        method="multi",
    )

    with engine.connect() as connection:
        row_count = connection.execute(
            text(f'SELECT COUNT(*) FROM public."{table_name}"')
        ).scalar_one()

    print(f"LOADED: {table_name} ({row_count:,} rows)")
    return row_count


def main():
    """Load available Olist CSV files from data/raw into PostgreSQL."""
    print("Starting raw data ingestion...")
    print(f"Raw data directory: {RAW_DATA_DIR}\n")

    files_to_load = get_existing_csv_files()

    if not files_to_load:
        print("\nNo expected CSV files were found. Add files to data/raw/ and run again.")
        return

    engine = create_engine(build_database_url())
    loaded_counts = {}

    for csv_path, table_name in files_to_load:
        loaded_counts[table_name] = load_csv_to_table(engine, csv_path, table_name)

    print("\nIngestion complete. Loaded row counts:")
    for table_name, row_count in loaded_counts.items():
        print(f"  - {table_name}: {row_count:,}")


if __name__ == "__main__":
    main()
