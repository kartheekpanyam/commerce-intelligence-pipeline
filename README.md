# Commerce Intelligence Pipeline

End-to-end reference implementation for streaming social events into Databricks, persisting in Snowflake, and generating automated forecasts and alerts. Designed for AWS with IaC, CI/CD, and operational runbooks.

## What you get
- **Streaming**: Kafka → PySpark Structured Streaming on Databricks with exactly-once delivery (Delta + checkpoints).
- **Modeling**: dbt SCD Type 2 models with 30+ tests for Snowflake.
- **Forecasting**: Prophet + XGBoost ensemble jobs running against modeled Snowflake tables.
- **Observability & Alerts**: CloudWatch metrics/logs, Slack alerts, and QuickSight dashboards.
- **Infra**: Terraform for VPC, MSK, ECS/Fargate, S3, IAM, and Databricks connectivity.
- **CI/CD**: GitHub Actions for tests, lint, dbt validation, and Terraform plan.

## Quick start
1) **Bootstrap**  
   - Install Python 3.11+, Terraform 1.7+, dbt-snowflake, and AWS/Docker CLIs.  
   - Copy `infra/terraform/terraform.tfvars.example` to `terraform.tfvars` and fill in secrets.
2) **Local smoke tests**  
   - `python -m venv .venv && source .venv/bin/activate`  
   - `pip install -r requirements.txt`  
   - `make lint test`
3) **Provision infra**  
   - `cd infra/terraform`  
   - `terraform init`  
   - `terraform plan` / `terraform apply`
4) **Deploy services**  
   - Build & push images via GitHub Actions or `make docker-push`.  
   - Databricks job JSON in `src/streaming/job_config.json`.
5) **Run forecasting**  
   - Trigger GitHub Actions workflow `forecast.yml` or run `python src/forecasting/train_forecast.py`.

## Repo layout
- `src/producer/`: Kafka producer & event generator.
- `src/streaming/`: Databricks Structured Streaming job and configs.
- `src/forecasting/`: Forecasting training + inference jobs (Prophet/XGBoost).
- `dbt_project/`: dbt models, seeds, and tests for Snowflake.
- `infra/terraform/`: AWS + Databricks infra modules.
- `.github/workflows/`: CI/CD pipelines.
- `docs/`: Architecture, runbook, cost controls, and ADRs.

## Status
Scaffolded for customization. Replace placeholders (`<ORG>`, `<ENV>`, etc.) with your environment specifics before running.
