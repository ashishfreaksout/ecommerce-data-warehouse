# Data Model

This document explains the tables and model grain used in the E-Commerce Data Warehouse Pipeline.

## Raw Tables

Raw tables are loaded from CSV files into the PostgreSQL `public` schema.

| Raw table | Source file | Description |
| --- | --- | --- |
| `public.raw_customers` | `olist_customers_dataset.csv` | Customer identifiers and location fields |
| `public.raw_orders` | `olist_orders_dataset.csv` | Orders, statuses, and order lifecycle timestamps |
| `public.raw_order_items` | `olist_order_items_dataset.csv` | Order line items, products, sellers, prices, and freight |
| `public.raw_products` | `olist_products_dataset.csv` | Product category and physical product attributes |
| `public.raw_payments` | `olist_order_payments_dataset.csv` | Payment method, installments, and payment value |
| `public.raw_sellers` | `olist_sellers_dataset.csv` | Seller identifiers and location fields |
| `public.raw_reviews` | `olist_order_reviews_dataset.csv` | Review identifiers, scores, comments, and review timestamps |

Raw tables are landing tables. They preserve source structure and are not the primary analytics interface.

## Staging Models

Staging models are dbt views in the `analytics` schema. They clean and type the raw source data.

| Staging model | Source table | Grain | Main purpose |
| --- | --- | --- | --- |
| `analytics.stg_customers` | `raw_customers` | One row per customer record | Standardize customer IDs and location fields |
| `analytics.stg_orders` | `raw_orders` | One row per order | Cast lifecycle timestamps and standardize order status |
| `analytics.stg_order_items` | `raw_order_items` | One row per order item | Cast price and freight; create `order_item_key` |
| `analytics.stg_products` | `raw_products` | One row per product | Cast product attribute fields |
| `analytics.stg_payments` | `raw_payments` | One row per payment sequence per order | Cast payment fields; create `payment_key` |
| `analytics.stg_sellers` | `raw_sellers` | One row per seller | Standardize seller IDs and location fields |
| `analytics.stg_reviews` | `raw_reviews` | One row per review-order record | Cast review score and timestamps; create `review_key` |

## Dimension Tables

Dimension tables describe business entities and provide context for fact tables.

| Dimension | Grain | Primary key | Important columns |
| --- | --- | --- | --- |
| `analytics.dim_customers` | One row per Olist customer record | `customer_id` | `customer_unique_id`, `customer_city`, `customer_state` |
| `analytics.dim_products` | One row per product | `product_id` | `product_category_name`, product size and weight fields |
| `analytics.dim_sellers` | One row per seller | `seller_id` | `seller_city`, `seller_state` |
| `analytics.dim_dates` | One row per calendar date | `date_day` | `year`, `quarter`, `month`, `day_of_week`, `is_weekend` |

## Fact Tables

Fact tables store measurable events and metrics.

### `analytics.fact_orders`

Grain: one row per order.

Primary key:

- `order_id`

Important relationships:

- `customer_id` references `analytics.dim_customers.customer_id`
- `order_purchase_date` references `analytics.dim_dates.date_day`

Important fields:

- `order_status`
- `order_purchase_timestamp`
- `order_approved_at`
- `order_delivered_customer_date`
- `order_estimated_delivery_date`
- `days_to_approve`
- `days_to_deliver`
- `delivery_delay_days`
- `is_delayed`
- `review_count`
- `average_review_score`

### `analytics.fact_order_items`

Grain: one row per item within an order.

Primary key:

- `order_item_key`

Important relationships:

- `order_id` references `analytics.fact_orders.order_id`
- `product_id` references `analytics.dim_products.product_id`
- `seller_id` references `analytics.dim_sellers.seller_id`

Important measures:

- `price`
- `freight_value`
- `total_item_value`

### `analytics.fact_payments`

Grain: one row per payment sequence within an order.

Primary key:

- `payment_key`

Important relationships:

- `order_id` references `analytics.fact_orders.order_id`

Important fields and measures:

- `payment_type`
- `payment_installments`
- `payment_value`

### `analytics.fact_daily_revenue`

Grain: one row per order purchase date.

Primary key:

- `order_date`

Important relationships:

- `order_date` references `analytics.dim_dates.date_day`

Important measures:

- `order_count`
- `total_revenue`
- `total_freight`
- `average_order_value`
- `total_items_sold`

## Important Relationships

The core star-schema relationships are:

```text
dim_customers.customer_id
    -> fact_orders.customer_id

dim_dates.date_day
    -> fact_orders.order_purchase_date
    -> fact_daily_revenue.order_date

fact_orders.order_id
    -> fact_order_items.order_id
    -> fact_payments.order_id

dim_products.product_id
    -> fact_order_items.product_id

dim_sellers.seller_id
    -> fact_order_items.seller_id
```

## Testing Notes

The model includes dbt tests for:

- Primary key uniqueness.
- Required keys and measures.
- Safe relationships between facts and dimensions.
- Accepted values for categorical fields.
- Non-negative numeric measures.

The Olist review data contains review IDs that are not unique by themselves, so the staging layer uses `review_key` to represent the review-order grain.
