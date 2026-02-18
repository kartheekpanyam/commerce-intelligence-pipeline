with events as (
    select
        date_trunc('day', created_at) as ds,
        event_type,
        source,
        count(*) as events,
        count(distinct user_id) as users
    from {{ ref('stg_social_events') }}
    group by 1,2,3
)

select * from events
