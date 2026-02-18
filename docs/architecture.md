# Architecture

## Data flow
- **Producers** publish social event payloads to AWS MSK Kafka topics (`social.events`), keyed by `user_id` to guarantee ordering.
- **PySpark Structured Streaming** on Databricks consumes the Kafka topic with:
  - Delta Lake sink on S3 with checkpointing for exactly-once semantics.
  - Deduplication using event `id` + watermark (10 minutes) to prevent replay duplicates.
  - Bronze → Silver → Gold Delta tables.
- **dbt** models (Silver → Gold) persist to **Snowflake** with SCD Type 2 dimensions and fact tables.
- **Forecasting jobs** (Prophet + XGBoost) query Snowflake Gold tables, write predictions to a `forecast_daily` table, and emit metrics to CloudWatch + Slack.
- **Visualization** via QuickSight dashboards pointed at Snowflake / materialized views.

## Reliability and data loss prevention
- Kafka topic with 3x replication, `acks=all`, idempotent producers, and `enable.idempotence=true`.
- Structured Streaming uses Delta sink with checkpoint + `outputMode=append`, `failOnDataLoss=false`, and auto-restart via Databricks Jobs.
- Backfills use the same code path with bounded processing time windows.

## Cost controls
- Dev/test clusters use Databricks spot, auto-termination after 20 minutes idle.
- ECS/Fargate tasks set CPU/memory reservations and CloudWatch alarms for runaway consumers.
- QuickSight dashboards refresh on schedule; ad-hoc heavy queries limited via Snowflake resource monitor.

## Security
- Secrets from AWS Secrets Manager; CI pulls via OIDC role.
- Private subnets for MSK + Databricks cross-account VPC peering.
- S3 buckets encrypted (SSE-S3) with lifecycle to Glacier for cold data.
