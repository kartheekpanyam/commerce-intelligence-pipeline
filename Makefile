VENV?=.venv

.PHONY: venv lint test fmt docker-build docker-push dbt-test

venv:
	python -m venv $(VENV) && . $(VENV)/bin/activate && pip install -r requirements.txt

lint:
	ruff check src
	black --check src

test:
	pytest

fmt:
	black src

docker-build:
	docker build -t social-events-producer:local -f infra/docker/producer.Dockerfile .
	docker build -t social-events-stream:local -f infra/docker/stream.Dockerfile .

docker-push:
	@echo "Implement ECR push in CI; placeholder target."

dbt-test:
	cd dbt_project && dbt test
