# Contributing

## Dev setup
```bash
python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements-dev.txt
```

## Before pushing
```bash
make ci
```

## Adding a new streaming source
1. Add Debezium connector JSON in `src/debezium/`.
2. Add a new bronze Pyspark job in `src/pyspark/bronze/`.
3. Register catalog entry in `src/polaris/catalog.json`.
4. Add unit tests in `tests/unit/`.
