SHELL := bash
PY := python

.PHONY: help install lint test ci compose-up run-streaming seed asset-bundle-validate notebooks-run clean

help:
	@echo "install                   - install python + spark test deps"
	@echo "lint                      - ruff + black --check + yamllint"
	@echo "test                      - pytest unit tests (pure-python + chispa)"
	@echo "ci                        - full CI (matches GH Actions)"
	@echo "compose-up                - start redpanda + debezium + polaris + localstack + azurite"
	@echo "run-streaming             - kick the CDC consumer"
	@echo "seed                      - publish sample CDC events"
	@echo "asset-bundle-validate     - databricks bundle validate (offline check)"
	@echo "notebooks-run             - run notebooks sequentially"
	@echo "clean                     - remove build artifacts"

install:
	$(PY) -m pip install -U pip
	$(PY) -m pip install -r requirements-dev.txt

lint:
	ruff check .
	black --check .
	yamllint .

test:
	pytest tests/unit -v

ci: lint test

compose-up:
	docker compose up -d

run-streaming:
	spark-submit --packages io.delta:delta-spark_2.12:3.1.0 src/pyspark/streaming/cdc_consumer.py

seed:
	bash scripts/seed-cdc.sh

asset-bundle-validate:
	bash scripts/validate-bundle.sh

notebooks-run:
	bash scripts/run-notebooks.sh

clean:
	rm -rf target .pytest_cache .ruff_cache build dist spark-warehouse derby.log metastore_db
	find . -type d -name __pycache__ -exec rm -rf {} +
