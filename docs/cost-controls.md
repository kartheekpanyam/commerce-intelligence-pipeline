# Cost Controls

- **Snowflake**: Resource monitor caps daily credits; warehouse auto-suspend after 5 minutes idle; use `XS` for dev, `S` for prod scheduled workloads.
- **Databricks**: Spot instances for dev; auto-terminate clusters after 20 minutes; limit max clusters per workspace.
- **Kafka/MSK**: Use tiered storage; retention 7 days for raw; 3 days for DLQ; scale down broker size in non-prod.
- **ECS/Fargate**: CPU/memory reservations sized to P95; enable `ExecuteCommand` for debugging instead of bigger tasks; turn on autoscaling based on Kafka lag metric.
- **QuickSight**: SPICE capacity sized to active datasets; scheduled refresh only where dashboards are used.
- **S3**: Lifecycle to Glacier after 90 days for Bronze data; delete checkpoints older than 30 days in non-prod.
