FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && pip install kafka-python
COPY src/producer/kafka_producer.py .
CMD ["python", "kafka_producer.py"]
