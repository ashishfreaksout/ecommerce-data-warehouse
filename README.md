# E-Commerce Data Warehouse Pipeline

An end-to-end local data warehouse project for practicing core data engineering workflows with e-commerce data. The project uses the Brazilian Olist e-commerce dataset structure as the source data model and is designed to grow in small, portfolio-ready stages.

This first version intentionally includes only the starter structure, PostgreSQL setup, raw table definitions, and a Python ingestion skeleton. dbt models, Airflow orchestration, and dashboard outputs are planned for later stages.

## Project Overview

The goal of this project is to build a local analytics pipeline that ingests raw CSV files into PostgreSQL, transforms them into clean staging models, and produces star-schema mart tables suitable for reporting.

The project is meant to demonstrate practical junior Data Engineer skills:

- Organizing a data engineering repository
- Loading raw CSV files into a relational database
- Designing raw, staging, and mart layers
- Writing SQL transformations
- Adding dbt tests for data quality
- Orchestrating repeatable pipeline runs with Airflow
- Preparing warehouse tables for BI tools such as Power BI or Tableau

No fake results, dashboards, or screenshots are included.

## Architecture Flow

```text
Raw Olist CSV files
        |
        v
Python ingestion script
        |
        v
PostgreSQL raw schema
        |
        v
dbt staging models
        |
        v
dbt mart models
        |
        v
Star-schema analytics tables
        |
        v
Future BI dashboard outputs
```

## Tools Used

Current starter tools:

- Python
- PostgreSQL
- Docker Compose
- SQL

Planned project tools:

- dbt for transformations, documentation, and tests
- Apache Airflow for orchestration
- Power BI or Tableau for dashboard outputs

## Planned Pipeline Stages

1. **Raw data setup**
   - Place Olist CSV files in `data/raw/`
   - Create PostgreSQL raw tables
   - Load CSV files into the `raw` schema

2. **Staging layer with dbt**
   - Rename columns into consistent formats where useful
   - Cast data types
   - Handle nulls and duplicate records
   - Add source freshness and basic dbt tests

3. **Mart layer with dbt**
   - Build fact and dimension tables
   - Model order, payment, product, customer, seller, and review analytics
   - Add relationship and uniqueness tests

4. **Orchestration with Airflow**
   - Create a DAG that runs ingestion
   - Trigger dbt transformations
   - Validate the pipeline through dbt tests

5. **Dashboard-ready outputs**
   - Connect BI tooling to PostgreSQL marts
   - Build focused reporting views for sales, orders, payments, and delivery performance

## Data Warehouse Design

The intended warehouse design follows a simple layered approach:

- **Raw layer**: Tables mirror the original Olist CSV files as closely as possible.
- **Staging layer**: dbt models clean, type, rename, and standardize source data.
- **Mart layer**: Final analytics tables are organized as a star schema.

Planned mart examples:

- `dim_customers`
- `dim_products`
- `dim_sellers`
- `dim_dates`
- `fact_orders`
- `fact_order_items`
- `fact_payments`
- `fact_reviews`

The first implementation step only creates the raw schema and raw table definitions.

## Repository Structure

```text
ecommerce-data-warehouse/
  data/
    raw/
  ingestion/
    load_raw_data.py
  sql/
    create_raw_tables.sql
  dbt_ecommerce/
  airflow/
    dags/
  docs/
  dashboards/
  docker-compose.yml
  requirements.txt
  README.md
  .gitignore
```

## How to Run Locally

### 1. Start PostgreSQL

From the project root:

```bash
docker compose up -d
```

This starts a local PostgreSQL database with:

- Database: `ecommerce_dw`
- User: `ecommerce_user`
- Password: `ecommerce_password`
- Port: `5432`

### 2. Create raw tables

Run the raw table SQL file inside the PostgreSQL container:

```bash
docker compose exec -T postgres psql -U ecommerce_user -d ecommerce_dw < sql/create_raw_tables.sql
```

### 3. Set up Python dependencies

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Add raw CSV files

Place the Olist CSV files in:

```text
data/raw/
```

Expected file names:

- `olist_customers_dataset.csv`
- `olist_orders_dataset.csv`
- `olist_order_items_dataset.csv`
- `olist_products_dataset.csv`
- `olist_order_payments_dataset.csv`
- `olist_sellers_dataset.csv`
- `olist_order_reviews_dataset.csv`

Raw CSV files are ignored by Git so the repository stays lightweight.

### 5. Run the starter ingestion script

```bash
python ingestion/load_raw_data.py
```

At this stage, the script checks which expected files are present and prints the planned CSV-to-table mapping. The actual bulk load implementation will be added in a later step.

## Future Improvements

- Implement PostgreSQL `COPY` loading in `ingestion/load_raw_data.py`
- Add dbt project configuration and source definitions
- Build staging models for each raw Olist table
- Add dbt tests for uniqueness, not-null fields, accepted values, and relationships
- Build star-schema mart tables for analytics
- Add an Airflow DAG to orchestrate ingestion and dbt runs
- Add documentation for data lineage and model assumptions
- Create dashboard-ready outputs for sales, delivery, customer, product, and seller analysis

