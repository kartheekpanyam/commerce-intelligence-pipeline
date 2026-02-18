{% set unique_key = 'user_id' %}

with base as (
    select
        user_id,
        min(created_at) as first_seen,
        max(created_at) as last_seen,
        max_by(payload:campaign::string, created_at) as last_campaign
    from {{ ref('stg_social_events') }}
    group by 1
),

scd as (
    select
        user_id,
        first_seen,
        last_seen,
        last_campaign,
        first_seen as valid_from,
        null as valid_to,
        true as is_current
    from base
)

select * from scd
