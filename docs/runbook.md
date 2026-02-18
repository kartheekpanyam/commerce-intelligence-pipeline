# Runbook

## Streaming job (Databricks)
- **Check health**: Databricks Jobs UI → `social-events-stream` → look for latest run state. CloudWatch alarm `StreamingLagHigh` should be green.
- **Restart**: Click `Run now`. If stuck, clear checkpoint (`s3://<bucket>/checkpoints/social_events`) only after verifying no active run.
- **Backfill**: Trigger job with `--start 2026-01-01 --end 2026-01-07` to process a bounded range.
- **Data loss**: Validate offsets with `kafka-consumer-groups --describe`. If gaps, replay from offset range using backfill args.

## Forecast job
- Runs daily 06:00 UTC via GitHub Actions `forecast.yml`.
- Rerun: `python src/forecasting/train_forecast.py --date 2026-02-18`.
- Output tables: `analytics.forecast_daily`. Check row count vs prior day; alert if delta >20%.

## Alerts
- **Slack**: `#data-alerts` via webhook in Secrets Manager (`slack_webhook_url`).
- **Dashboards**: QuickSight dataset `social_events_gold`. Refresh failures emit CloudWatch alarm `QuickSightRefreshFailed`.

## Oncall checklist
- Confirm Kafka lag < threshold.
- Confirm Snowflake warehouse credit burn within daily budget.
- Confirm DBT tests pass on latest run.
- Escalate to data platform lead if two consecutive daily runs fail or forecast error (MAPE) > 20%.
