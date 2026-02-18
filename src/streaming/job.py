"""
Databricks Structured Streaming job:
- Consumes Kafka topic with exactly-once guarantees via Delta Lake + checkpoints.
- Writes Bronze Delta table, then Silver/Gold via simple transformations.
Pass --start/--end for bounded backfills.
"""

import argparse
import os
from datetime import datetime

from pyspark.sql import SparkSession, functions as F, types as T


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", help="ISO start datetime for backfill")
    parser.add_argument("--end", help="ISO end datetime for backfill")
    return parser.parse_args()


def build_spark():
    return (
        SparkSession.builder.appName("social-events-stream")
        .config("spark.sql.shuffle.partitions", "200")
        .getOrCreate()
    )


def read_stream(spark, start=None, end=None):
    kafka_opts = {
        "kafka.bootstrap.servers": os.getenv("KAFKA_BOOTSTRAP_SERVERS"),
        "subscribe": os.getenv("KAFKA_TOPIC", "social.events"),
        "startingOffsets": "earliest" if start else "latest",
        "failOnDataLoss": "false",
    }
    stream = spark.readStream.format("kafka").options(**kafka_opts).load()

    value_schema = T.StructType(
        [
            T.StructField("id", T.StringType(), False),
            T.StructField("user_id", T.LongType(), False),
            T.StructField("event_type", T.StringType(), False),
            T.StructField("source", T.StringType(), False),
            T.StructField("created_at", T.TimestampType(), False),
            T.StructField("payload", T.MapType(T.StringType(), T.StringType()), True),
        ]
    )

    parsed = (
        stream.selectExpr("CAST(key AS STRING)", "CAST(value AS STRING)", "timestamp")
        .withColumn("json", F.from_json("value", value_schema))
        .select("json.*", "timestamp")
    )

    if start and end:
        start_ts = datetime.fromisoformat(start)
        end_ts = datetime.fromisoformat(end)
        parsed = parsed.filter(
            (F.col("created_at") >= F.lit(start_ts)) & (F.col("created_at") < F.lit(end_ts))
        )

    return parsed


def write_delta(df, path, checkpoint, table_name):
    return (
        df.writeStream.option("checkpointLocation", checkpoint)
        .outputMode("append")
        .format("delta")
        .option("path", path)
        .trigger(processingTime="30 seconds")
        .queryName(table_name)
    )


def main():
    args = parse_args()
    spark = build_spark()

    base_path = os.getenv("DELTA_BASE_PATH", "s3://<bucket>/delta/social_events")
    bronze = read_stream(spark, args.start, args.end)

    bronze_writer = write_delta(
        bronze.dropDuplicates(["id"]).withWatermark("created_at", "10 minutes"),
        path=f"{base_path}/bronze",
        checkpoint=f"{base_path}/_checkpoints/bronze",
        table_name="social_events_bronze",
    )

    silver = (
        bronze.withColumn("ingested_at", F.current_timestamp())
        .withColumn("event_date", F.to_date("created_at"))
        .filter(F.col("event_type").isin("view", "click", "share", "like"))
    )

    silver_writer = write_delta(
        silver,
        path=f"{base_path}/silver",
        checkpoint=f"{base_path}/_checkpoints/silver",
        table_name="social_events_silver",
    )

    gold = (
        silver.groupBy("event_date", "source", "event_type")
        .agg(F.countDistinct("user_id").alias("users"), F.count("*").alias("events"))
        .withColumn("ds", F.col("event_date"))
    )

    gold_writer = write_delta(
        gold,
        path=f"{base_path}/gold",
        checkpoint=f"{base_path}/_checkpoints/gold",
        table_name="social_events_gold",
    )

    bronze_query = bronze_writer.start()
    silver_query = silver_writer.start()
    gold_query = gold_writer.start()
    spark.streams.awaitAnyTermination()


if __name__ == "__main__":
    main()
