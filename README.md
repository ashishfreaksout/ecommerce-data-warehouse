# E-Commerce Data Warehouse Pipeline

Portfolio-ready local data engineering project that ingests Brazilian Olist e-commerce CSV data into PostgreSQL, transforms it with dbt, validates it with dbt tests, and orchestrates the full workflow with Apache Airflow.

## Professional Summary

This project demonstrates a practical analytics engineering workflow for a junior Data Engineer role. It uses a local Docker environment to run PostgreSQL and Airflow, a Python ingestion script to load raw CSV files, and dbt to build a cleaned staging layer plus a star-schema mart layer for analysis.

The final pipeline is intentionally local and reproducible. It does not include fake metrics, fake dashboards, or generated business results.

## Problem Statement

Raw e-commerce datasets are usually delivered as separate CSV files with inconsistent data types and limited documentation. Analysts need clean, tested, business-ready tables that connect customers, orders, products, sellers, payments, reviews, and revenue.

This project solves that problem by building a small local warehouse pipeline that:

- Loads raw Olist CSV files into PostgreSQL.
- Standardizes and casts data through dbt staging models.
- Builds fact and dimension tables for analytics.
- Runs dbt data quality tests.
- Orchestrates the workflow with Airflow.

## Solution Overview

The pipeline follows a layered warehouse design:

1. **Raw layer**: Python loads source CSV files into PostgreSQL `public.raw_*` tables.
2. **Staging layer**: dbt creates cleaned `analytics.stg_*` views with consistent types and names.
3. **Mart layer**: dbt creates `analytics.dim_*` and `analytics.fact_*` tables for reporting.
4. **Testing layer**: dbt validates uniqueness, not-null rules, relationships, accepted values, and non-negative measures.
5. **Orchestration layer**: Airflow runs ingestion, dbt transformations, and dbt tests in order.

## Architecture Flow

```text
Apache Airflow DAG
        |
        v
Python ingestion reads Olist CSV files in data/raw/
        |
        v
PostgreSQL public.raw_* tables
        |
        v
dbt analytics.stg_* views
        |
        v
dbt analytics.dim_* and analytics.fact_* tables
        |
        v
dbt data quality tests
```

More detail is available in [docs/architecture.md](docs/architecture.md).

## Tools Used

- **Python**: CSV ingestion into PostgreSQL
- **pandas**: CSV reading and table loading support
- **SQLAlchemy**: PostgreSQL connection handling
- **PostgreSQL**: Local data warehouse database
- **Docker Compose**: Local service orchestration
- **dbt**: SQL transformations, model organization, and tests
- **Apache Airflow**: Pipeline orchestration
- **SQL**: Analytics modeling and validation queries

## Dataset Description

This project assumes the public Brazilian Olist e-commerce dataset structure from Kaggle:

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

Expected raw CSV files:

- `olist_customers_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_products_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_order_reviews_dataset.csv`

Raw CSV files are stored locally in `data/raw/` and are intentionally excluded from Git.

## Pipeline Workflow

The Airflow DAG runs the complete pipeline:

1. `start_pipeline`
2. `load_raw_data`
3. `run_dbt_staging`
4. `run_dbt_marts`
5. `run_dbt_tests`
6. `end_pipeline`

The DAG name is:

```text
ecommerce_data_warehouse_pipeline
```

## Raw Layer

The raw layer stores source data in PostgreSQL tables that closely match the CSV files. The ingestion script loads all columns as text and leaves type casting for dbt.

Raw tables in the `public` schema:

- `raw_customers`
- `raw_orders`
- `raw_order_items`
- `raw_products`
- `raw_payments`
- `raw_sellers`
- `raw_reviews`

During local development, the ingestion script replaces existing raw tables. If dbt views already depend on raw tables, the script drops the raw tables with `CASCADE`; dbt then rebuilds the downstream models in the same Airflow run.

## Staging Layer

The staging layer contains one dbt model per raw source table. These models keep one row per source record and focus on cleaning, typing, and standardizing fields.

Staging models in the `analytics` schema:

- `stg_customers`
- `stg_orders`
- `stg_order_items`
- `stg_products`
- `stg_payments`
- `stg_sellers`
- `stg_reviews`

Examples of staging transformations:

- Trim blank strings and convert them to nulls.
- Lowercase status and categorical values.
- Cast order timestamps to timestamp fields.
- Cast price, freight, and payment values to numeric fields.
- Create stable keys such as `order_item_key`, `payment_key`, and `review_key`.

## Mart Layer

The mart layer turns cleaned staging models into business-ready tables for analytics. These models are materialized as dbt tables in the `analytics` schema.

The mart layer supports analysis of:

- Revenue trends
- Order volume
- Freight cost
- Average order value
- Product category performance
- Seller performance
- Customer geography
- Delivery delays
- Payment type distribution

## Star Schema Design

The warehouse uses a beginner-friendly star schema. Dimensions describe business entities, while facts store measurable business events.

### Dimension Tables

| Table | Grain | Description |
| --- | --- | --- |
| `analytics.dim_customers` | One row per Olist customer record | Customer IDs and customer location fields |
| `analytics.dim_products` | One row per product | Product category and product attributes |
| `analytics.dim_sellers` | One row per seller | Seller IDs and seller location fields |
| `analytics.dim_dates` | One row per calendar date | Date attributes for order and revenue analysis |

### Fact Tables

| Table | Grain | Description |
| --- | --- | --- |
| `analytics.fact_orders` | One row per order | Order status, customer key, lifecycle timestamps, delivery metrics, review summary |
| `analytics.fact_order_items` | One row per order item | Product key, seller key, item price, freight value, total item value |
| `analytics.fact_payments` | One row per payment sequence per order | Payment type, installments, payment value |
| `analytics.fact_daily_revenue` | One row per order purchase date | Daily order count, revenue, freight, average order value, items sold |

More detail is available in [docs/data_model.md](docs/data_model.md).

## dbt Testing Strategy

The project uses dbt tests to validate the staging and mart layers.

Implemented test types:

- `not_null` tests on important primary and foreign keys.
- `unique` tests on dimension keys and fact grain keys.
- `relationships` tests between safe, expected parent-child relationships.
- `accepted_values` tests for fields such as order status and delay flags.
- Custom `non_negative` generic tests for measures such as price, freight, payment value, and revenue.

Current dbt test result from the completed pipeline:

```text
PASS=85 WARN=0 ERROR=0 SKIP=0 NO-OP=0 TOTAL=85
```

## Airflow Orchestration

Airflow is included through Docker Compose with:

- `airflow-webserver`
- `airflow-scheduler`
- `airflow-postgres` metadata database

The project warehouse database remains separate as the `postgres` service with database `ecommerce_dw`.

Inside the Airflow containers, the project is mounted at:

```text
/opt/airflow/project
```

Airflow runs pipeline commands from that mounted project path. The Airflow image also creates an isolated virtual environment at:

```text
/opt/airflow/pipeline_venv
```

This keeps pandas, SQLAlchemy, psycopg2, and dbt dependencies separate from Airflow's own Python environment.

## Screenshots

### Airflow DAG Success

![Airflow DAG Success](screenshots/airflow_dag_success.png)

### dbt Tests Success

![dbt Tests Success](screenshots/dbt_tests_success.png)

### Fact Daily Revenue Query

![Fact Daily Revenue Query](screenshots/fact_daily_revenue_query.png)

## How to Run Locally

### 1. Clone the Repository

```bash
git clone <your-repository-url>
cd ecommerce-data-warehouse
```

### 2. Add the Olist CSV Files

Place the required CSV files in:

```text
data/raw/
```

Expected files:

```text
olist_customers_dataset.csv
olist_orders_dataset.csv
olist_order_items_dataset.csv
olist_products_dataset.csv
olist_order_payments_dataset.csv
olist_sellers_dataset.csv
olist_order_reviews_dataset.csv
```

### 3. Start the Full Local Stack

```bash
docker compose up -d --build
```

This starts:

- PostgreSQL warehouse on port `5432`
- Airflow UI on port `8080`
- Airflow scheduler
- Airflow metadata database

### 4. Open Airflow

Open:

```text
http://localhost:8080
```

Local credentials:

- Username: `airflow`
- Password: `airflow`

Find and trigger:

```text
ecommerce_data_warehouse_pipeline
```

### 5. Optional: Run Pipeline Commands Manually

Create and activate a local virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Load raw data:

```bash
python ingestion/load_raw_data.py
```

Run dbt:

```bash
cd dbt_ecommerce
dbt debug
dbt run --select staging
dbt run --select marts
dbt test
```

## Verification Commands

Check running containers:

```bash
docker compose ps
```

Check Airflow DAG import errors:

```bash
docker compose exec airflow-scheduler airflow dags list-import-errors
```

Trigger the Airflow DAG from terminal:

```bash
docker compose exec airflow-scheduler airflow dags trigger ecommerce_data_warehouse_pipeline
```

Check recent DAG runs:

```bash
docker compose exec airflow-scheduler airflow dags list-runs -d ecommerce_data_warehouse_pipeline --no-backfill
```

Check mart row counts:

```bash
docker compose exec postgres psql -U postgres -d ecommerce_dw
```

```sql
SELECT 'dim_customers' AS model_name, COUNT(*) AS row_count FROM analytics.dim_customers
UNION ALL
SELECT 'dim_products', COUNT(*) FROM analytics.dim_products
UNION ALL
SELECT 'dim_sellers', COUNT(*) FROM analytics.dim_sellers
UNION ALL
SELECT 'dim_dates', COUNT(*) FROM analytics.dim_dates
UNION ALL
SELECT 'fact_orders', COUNT(*) FROM analytics.fact_orders
UNION ALL
SELECT 'fact_order_items', COUNT(*) FROM analytics.fact_order_items
UNION ALL
SELECT 'fact_payments', COUNT(*) FROM analytics.fact_payments
UNION ALL
SELECT 'fact_daily_revenue', COUNT(*) FROM analytics.fact_daily_revenue
ORDER BY model_name;
```

Useful analytics queries are available in [docs/sample_queries.sql](docs/sample_queries.sql).

## Example Business Questions Answered

- What is daily revenue over time?
- What is average order value by day?
- Which customer states generate the most revenue?
- Which product categories generate the most revenue?
- Which sellers generate the most revenue?
- How many orders were delivered after the estimated delivery date?
- How are payments distributed by payment type?
- How do freight charges compare with item revenue over time?

## Resume-Ready Bullets

- Built a local end-to-end e-commerce data warehouse pipeline using Python, PostgreSQL, Docker, dbt, Airflow, and SQL.
- Loaded raw Olist CSV files into PostgreSQL and modeled cleaned staging views plus star-schema mart tables.
- Created dbt data quality tests for uniqueness, not-null constraints, relationships, accepted values, and non-negative financial measures.
- Orchestrated raw ingestion, dbt model builds, and dbt tests with an Apache Airflow DAG running in Docker Compose.
- Designed analytics-ready fact and dimension tables for revenue, orders, payments, customers, products, sellers, and delivery performance.

## Repository Structure

```text
ecommerce-data-warehouse/
  airflow/
    dags/
      ecommerce_data_warehouse_dag.py
    dbt_profiles/
      profiles.yml
    Dockerfile
    requirements.txt
  data/
    raw/
  dbt_ecommerce/
    models/
      staging/
      marts/
    tests/
  docs/
    architecture.md
    data_model.md
    sample_queries.sql
  ingestion/
    load_raw_data.py
  screenshots/
    airflow_dag_success.png
    dbt_tests_success.png
    fact_daily_revenue_query.png
  sql/
    create_raw_tables.sql
  docker-compose.yml
  requirements.txt
  README.md
```

## Future Improvements

- Add BI dashboard outputs in Power BI or Tableau.
- Add dbt documentation generation and host the documentation site locally.
- Add freshness checks for raw sources.
- Add incremental models for larger datasets.
- Add a lightweight CI workflow for SQL linting and dbt validation.
- Expand marts with customer repeat-purchase and seller performance metrics.
