with order_item_revenue as (
    select
        orders.order_purchase_date as order_date,
        items.order_id,
        items.order_item_key,
        items.price,
        items.freight_value
    from {{ ref('fact_order_items') }} as items
    inner join {{ ref('fact_orders') }} as orders
        on items.order_id = orders.order_id
)

select
    order_date,
    count(distinct order_id) as order_count,
    sum(price) as total_revenue,
    sum(freight_value) as total_freight,
    round(sum(price) / nullif(count(distinct order_id), 0), 2) as average_order_value,
    count(order_item_key) as total_items_sold

from order_item_revenue
group by order_date
