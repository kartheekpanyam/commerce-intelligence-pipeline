with source as (
    select
        id,
        user_id,
        event_type,
        source,
        created_at,
        payload,
        _ingested_at as ingested_at
    from {{ source('bronze', 'social_events') }}
),

deduped as (
    select *,
        row_number() over (partition by id order by ingested_at desc) as rn
    from source
)

select
    id,
    user_id,
    event_type,
    source,
    created_at,
    payload,
    ingested_at
from deduped
where rn = 1
