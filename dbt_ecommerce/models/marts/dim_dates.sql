with date_bounds as (
    select
        min(order_purchase_timestamp::date) as start_date,
        max(
            greatest(
                coalesce(order_purchase_timestamp::date, '1900-01-01'::date),
                coalesce(order_approved_at::date, '1900-01-01'::date),
                coalesce(order_delivered_carrier_date::date, '1900-01-01'::date),
                coalesce(order_delivered_customer_date::date, '1900-01-01'::date),
                coalesce(order_estimated_delivery_date::date, '1900-01-01'::date)
            )
        ) as end_date
    from {{ ref('stg_orders') }}
),

date_spine as (
    select generate_series(start_date, end_date, interval '1 day')::date as date_day
    from date_bounds
)

select
    date_day,
    extract(year from date_day)::integer as year,
    extract(quarter from date_day)::integer as quarter,
    extract(month from date_day)::integer as month,
    trim(to_char(date_day, 'Month')) as month_name,
    extract(day from date_day)::integer as day_of_month,
    extract(isodow from date_day)::integer as day_of_week,
    trim(to_char(date_day, 'Day')) as day_name,
    (extract(isodow from date_day)::integer in (6, 7)) as is_weekend

from date_spine
