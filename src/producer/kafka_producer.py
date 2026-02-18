"""
Kafka producer that streams social events with idempotent writes.
Run inside ECS/Fargate or locally with MSK bootstrap servers.
"""

import json
import os
import random
import string
import time
from datetime import datetime, timezone

from kafka import KafkaProducer  # type: ignore


KAFKA_TOPIC = os.getenv("KAFKA_TOPIC", "social.events")
BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092").split(",")
EVENT_RATE = float(os.getenv("EVENTS_PER_SEC", "10"))


def random_id(length: int = 12) -> str:
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def build_producer() -> KafkaProducer:
    return KafkaProducer(
        bootstrap_servers=BOOTSTRAP_SERVERS,
        acks="all",
        enable_idempotence=True,
        max_in_flight_requests_per_connection=5,
        linger_ms=50,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
        key_serializer=lambda v: v.encode("utf-8"),
    )


def generate_event() -> dict:
    user_id = random.randint(1, 100000)
    return {
        "id": random_id(),
        "user_id": user_id,
        "event_type": random.choice(["view", "click", "share", "like"]),
        "source": random.choice(["mobile", "web", "email"]),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "payload": {"campaign": random.choice(["spring", "summer", "fall"])},
    }


def main() -> None:
    producer = build_producer()
    interval = 1.0 / EVENT_RATE
    while True:
        event = generate_event()
        producer.send(KAFKA_TOPIC, key=str(event["user_id"]), value=event)
        print(f"sent {event['id']}")
        time.sleep(interval)


if __name__ == "__main__":
    main()
