select
    nullif(trim(order_id), '') || '-' || nullif(trim(payment_sequential), '') as payment_key,
    nullif(trim(order_id), '') as order_id,
    cast(nullif(trim(payment_sequential), '') as integer) as payment_sequential,
    lower(nullif(trim(payment_type), '')) as payment_type,
    cast(nullif(trim(payment_installments), '') as integer) as payment_installments,
    cast(nullif(trim(payment_value), '') as numeric(12, 2)) as payment_value

from {{ source('raw', 'raw_payments') }}
