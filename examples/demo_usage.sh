#!/usr/bin/env bash
# Демонстрация всех режимов утилиты tscli.
set -e
cd "$(dirname "$0")/.."

echo "=== 1. Режим stats ==="
python3 main.py -i data/timeseries.json --mode stats

echo "=== 2. Режим process: фильтр дат + сглаживание ==="
python3 main.py -i data/timeseries.json --mode process \
  --start-date 2026-12-01 --end-date 2026-12-05 --window 2

echo "=== 3. Режим analyze: порог значения ==="
python3 main.py -i data/timeseries.json --mode analyze --min-value 21

echo "=== 4. CSV на входе ==="
python3 main.py -i data/timeseries.csv --mode stats

echo "=== 5. Код выхода 1: несуществующий файл ==="
python3 main.py -i missing.json --mode stats || echo "код выхода: $?"
