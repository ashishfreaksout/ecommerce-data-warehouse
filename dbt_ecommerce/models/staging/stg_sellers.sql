select
    nullif(trim(seller_id), '') as seller_id,
    nullif(trim(seller_zip_code_prefix), '') as seller_zip_code_prefix,
    lower(nullif(trim(seller_city), '')) as seller_city,
    upper(nullif(trim(seller_state), '')) as seller_state

from {{ source('raw', 'raw_sellers') }}
