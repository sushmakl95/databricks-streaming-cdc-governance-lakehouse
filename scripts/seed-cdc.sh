#!/usr/bin/env bash
set -euo pipefail

docker compose exec -T postgres psql -U debezium -d orders -c "
  CREATE TABLE IF NOT EXISTS orders (
    order_id VARCHAR PRIMARY KEY,
    customer_id VARCHAR,
    country CHAR(2),
    currency VARCHAR(3),
    placed_at TIMESTAMP,
    total NUMERIC(18,2),
    email VARCHAR
  );
  INSERT INTO orders VALUES
    ('o-1','c-1','US','USD',now(),100.00,'a@b.com'),
    ('o-2','c-2','IN','INR',now(),2500.00,'c@d.com');
"
echo "[seed] published sample orders to Postgres; Debezium will fan them out to Kafka"
