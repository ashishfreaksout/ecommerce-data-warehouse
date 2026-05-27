-- Sample analytics queries for the E-Commerce Data Warehouse Pipeline.
-- Run these against the ecommerce_dw PostgreSQL database after the dbt marts are built.

-- 1. Daily revenue trend
select
    order_date,
    order_count,
    total_revenue,
    total_freight,
    average_order_value,
    total_items_sold
from analytics.fact_daily_revenue
order by order_date;


-- 2. Revenue by customer state
select
    customers.customer_state,
    count(distinct orders.order_id) as order_count,
    sum(items.price) as total_revenue,
    sum(items.freight_value) as total_freight
from analytics.fact_order_items as items
inner join analytics.fact_orders as orders
    on items.order_id = orders.order_id
inner join analytics.dim_customers as customers
    on orders.customer_id = customers.customer_id
group by customers.customer_state
order by total_revenue desc;


-- 3. Revenue by product category
select
    coalesce(products.product_category_name, 'unknown') as product_category_name,
    count(items.order_item_key) as item_count,
    count(distinct items.order_id) as order_count,
    sum(items.price) as total_revenue,
    sum(items.freight_value) as total_freight
from analytics.fact_order_items as items
inner join analytics.dim_products as products
    on items.product_id = products.product_id
group by coalesce(products.product_category_name, 'unknown')
order by total_revenue desc;


-- 4. Average order value by month
select
    date_trunc('month', order_date)::date as order_month,
    sum(total_revenue) as total_revenue,
    sum(order_count) as order_count,
    round(sum(total_revenue) / nullif(sum(order_count), 0), 2) as average_order_value
from analytics.fact_daily_revenue
group by date_trunc('month', order_date)::date
order by order_month;


-- 5. Delayed orders
select
    order_id,
    customer_id,
    order_status,
    order_purchase_date,
    order_delivered_customer_date,
    order_estimated_delivery_date,
    delivery_delay_days
from analytics.fact_orders
where is_delayed = true
order by delivery_delay_days desc nulls last;


-- 6. Payment type distribution
select
    payment_type,
    count(*) as payment_record_count,
    count(distinct order_id) as order_count,
    sum(payment_value) as total_payment_value,
    round(avg(payment_value), 2) as average_payment_value
from analytics.fact_payments
group by payment_type
order by total_payment_value desc;


-- 7. Top sellers by revenue
select
    sellers.seller_id,
    sellers.seller_city,
    sellers.seller_state,
    count(items.order_item_key) as item_count,
    count(distinct items.order_id) as order_count,
    sum(items.price) as total_revenue,
    sum(items.freight_value) as total_freight
from analytics.fact_order_items as items
inner join analytics.dim_sellers as sellers
    on items.seller_id = sellers.seller_id
group by
    sellers.seller_id,
    sellers.seller_city,
    sellers.seller_state
order by total_revenue desc
limit 20;
