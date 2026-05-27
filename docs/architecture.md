# Architecture

This project uses a local ELT-style architecture for the Brazilian Olist e-commerce dataset. Raw CSV files are loaded into PostgreSQL first, then dbt handles SQL-based transformations into staging and mart models. Airflow orchestrates the workflow.

## High-Level Flow

```text
Apache Airflow DAG
    |
    v
ingestion/load_raw_data.py reads data/raw/*.csv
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
dbt tests and Airflow task logs
```

## Raw CSV Ingestion

The ingestion layer is implemented in `ingestion/load_raw_data.py`.

Responsibilities:

- Read expected Olist CSV files from `data/raw/`.
- Connect to PostgreSQL using environment variables with local defaults.
- Load each CSV into a matching raw table.
- Print row counts after loading each table.
- Skip missing files with clear messages.
- Drop existing raw tables with `CASCADE` before reloading during local development.

The script loads raw CSV values as text. This keeps ingestion simple and moves typing rules into dbt, where transformations are easier to document and test.

## PostgreSQL Raw Layer

The raw layer lives in the PostgreSQL `public` schema.

Raw tables:

- `raw_customers`
- `raw_orders`
- `raw_order_items`
- `raw_products`
- `raw_payments`
- `raw_sellers`
- `raw_reviews`

These tables mirror the original dataset structure closely. They are not intended for direct analytics. They provide a repeatable landing zone for downstream dbt models.

## dbt Staging Layer

The staging layer lives in the PostgreSQL `analytics` schema.

Staging models:

- `stg_customers`
- `stg_orders`
- `stg_order_items`
- `stg_products`
- `stg_payments`
- `stg_sellers`
- `stg_reviews`

Staging responsibilities:

- Standardize column names.
- Trim text fields.
- Convert blank strings to nulls.
- Cast timestamps, dates, integers, and numeric fields.
- Create stable record keys where the source table does not provide a single unique key.
- Keep one row per source record.

The staging layer avoids business aggregations. Its purpose is to prepare reliable, typed source models for marts.

## dbt Marts Layer

The mart layer also lives in the `analytics` schema.

Dimension models:

- `dim_customers`
- `dim_products`
- `dim_sellers`
- `dim_dates`

Fact models:

- `fact_orders`
- `fact_order_items`
- `fact_payments`
- `fact_daily_revenue`

Mart responsibilities:

- Organize data into a star schema.
- Separate descriptive business entities from measurable events.
- Add delivery metrics such as `days_to_approve`, `days_to_deliver`, `delivery_delay_days`, and `is_delayed`.
- Aggregate daily revenue from order-item level data.
- Provide analytics-ready tables for SQL queries and future dashboard tools.

## Airflow Orchestration

Airflow runs the project as one repeatable workflow through the DAG:

```text
ecommerce_data_warehouse_pipeline
```

DAG task order:

1. `start_pipeline`
2. `load_raw_data`
3. `run_dbt_staging`
4. `run_dbt_marts`
5. `run_dbt_tests`
6. `end_pipeline`

Airflow uses `BashOperator` tasks to run the same commands a developer would run manually:

- `python ingestion/load_raw_data.py`
- `dbt run --select staging`
- `dbt run --select marts`
- `dbt test`

## Docker Local Environment

Docker Compose provides the local services needed to run the project.

Services:

- `postgres`: PostgreSQL warehouse database for `ecommerce_dw`.
- `airflow-postgres`: PostgreSQL metadata database used only by Airflow.
- `airflow-webserver`: Airflow UI on `http://localhost:8080`.
- `airflow-scheduler`: Airflow scheduler that executes DAG tasks.
- `airflow-init`: One-time Airflow database migration and local user creation.

The warehouse database and Airflow metadata database are separate so Airflow system tables do not mix with analytics tables.

## Container Path Mapping

The project root is mounted into Airflow containers at:

```text
/opt/airflow/project
```

Important paths inside Airflow:

- Project root: `/opt/airflow/project`
- DAGs: `/opt/airflow/dags`
- Raw CSV files: `/opt/airflow/project/data/raw/`
- dbt project: `/opt/airflow/project/dbt_ecommerce/`
- dbt profile: `/opt/airflow/project/airflow/dbt_profiles/profiles.yml`
- Pipeline virtual environment: `/opt/airflow/pipeline_venv`

This path mapping lets Airflow run the local project code while keeping dependencies reproducible inside Docker.
