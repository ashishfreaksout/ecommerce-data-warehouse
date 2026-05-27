with reviews_by_order as (
    select
        order_id,
        count(*) as review_count,
        avg(review_score) as average_review_score
    from {{ ref('stg_reviews') }}
    group by order_id
)

select
    orders.order_id,
    orders.customer_id,
    orders.order_status,
    orders.order_purchase_timestamp,
    orders.order_purchase_timestamp::date as order_purchase_date,
    orders.order_approved_at,
    orders.order_delivered_carrier_date,
    orders.order_delivered_customer_date,
    orders.order_estimated_delivery_date,
    orders.order_approved_at::date - orders.order_purchase_timestamp::date as days_to_approve,
    orders.order_delivered_customer_date::date - orders.order_purchase_timestamp::date as days_to_deliver,
    orders.order_delivered_customer_date::date - orders.order_estimated_delivery_date::date as delivery_delay_days,
    case
        when orders.order_delivered_customer_date is null
            or orders.order_estimated_delivery_date is null
            then null
        when orders.order_delivered_customer_date::date > orders.order_estimated_delivery_date::date
            then true
        else false
    end as is_delayed,
    coalesce(reviews_by_order.review_count, 0) as review_count,
    reviews_by_order.average_review_score

from {{ ref('stg_orders') }} as orders
left join reviews_by_order
    on orders.order_id = reviews_by_order.order_id
