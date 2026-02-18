FROM databricksruntime/spark:13.3
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/streaming/job.py .
CMD ["python", "job.py"]
