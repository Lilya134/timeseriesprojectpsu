# tscli — обработчик временных рядов

Итоговый проект по курсу «Программирование на Python»: консольная утилита
для фильтрации, сглаживания и анализа временных рядов (например, температур).

- Прошева Анастасия Евгеньевна
- ИТ-3
- **Репозиторий:** [ссылка на GitHub]

## Предметная область

Утилита загружает временной ряд из JSON или CSV, фильтрует его по диапазону
дат и порогам значений, сглаживает скользящим средним, считает статистику
(среднее, минимум, максимум, тренд) и группировку по месяцам.

## Структура каталогов

```
timeseries-cli/
├── README.md, REPORT.md, LICENSE, requirements.txt, .gitignore
├── main.py                # CLI-интерфейс
├── data/
│   ├── timeseries.json    # пример входных данных
│   ├── timeseries.csv
│   ├── output.json        # результат (в .gitignore)
│   ├── app.log            # журнал (в .gitignore)
│   └── perf_big.json    # генерируется для профилирования (в .gitignore)
├── src/tscli/
│   ├── __init__.py        # реэкспорт публичного API
│   ├── logger.py          # настройка логирования
│   ├── factories/transformers.py   # фабрики-замыкания
│   ├── decorators/tools.py         # декораторы
│   ├── analyzers/analyzer.py       # класс TimeSeries
│   └── pipeline/processor.py       # класс-конвейер
├── tests/
│   ├── __init__.py
│   ├── test_factories.py
│   ├── test_analyzers.py
│   └── test_pipeline.py
└── examples/
    └── demo_usage.sh
```

## Установка и запуск

```bash
pip install -r requirements.txt
python3 main.py -i data/timeseries.json --mode stats
```

## Примеры запуска

```bash
python3 main.py -i data/timeseries.json --mode stats
python3 main.py -i data/timeseries.json --mode process --start-date 2026-12-01 --end-date 2026-12-05
python3 main.py -i data/timeseries.json --mode process --min-value 21 --window 3
python3 main.py -i data/timeseries.csv --mode analyze --min-value 21
python3 main.py -i data/timeseries.json --mode stats -v
python3 main.py -i missing.json --mode stats   # код выхода 1
```

## Формат входного файла

JSON — массив точек с полями `date` и `value`:

```json
[
  {"date": "2026-12-01", "value": 20.5},
  {"date": "2026-12-02", "value": 22.0}
]
```

CSV — с заголовком `date,value`:

```csv
date,value
2026-12-01,20.5
```

## Аргументы CLI

| Аргумент | Короткий | Тип | Назначение |
|---|:---:|---|---|
| `--input` | `-i` | str | путь к входному файлу (.json или .csv), обязателен |
| `--output` | `-o` | str | путь к выходному файлу (по умолчанию `data/output.json`) |
| `--mode` | `-m` | str | режим работы: `process` / `analyze` / `stats`, обязателен |
| `--verbose` | `-v` | флаг | подробный вывод (уровень логов DEBUG) |
| `--start-date` | — | str | начало диапазона дат, YYYY-MM-DD |
| `--end-date` | — | str | конец диапазона дат, YYYY-MM-DD |
| `--min-value` | — | float | оставить только значения >= порога |
| `--max-value` | — | float | оставить только значения <= порога |
| `--window` | — | int | окно скользящего среднего (1 — не сглаживать) |
| `--smooth-only` | — | флаг | сглаживание без фильтров |

## Коды выхода

| Код | Ситуация |
|:---:|---|
| 0 | успех |
| 1 | входной файл не найден |
| 2 | некорректный формат данных |
| 3 | некорректные аргументы |

## Тесты и профилирование

```bash
python3 -m unittest discover tests -v          # 40 тестов
python3 -m coverage run --source=src/tscli -m unittest discover tests
python3 -m coverage report -m                  # покрытие 86%
```
# timeseriesprojectpsu
# timeseriesprojectpsu
# timeseriesprojectpsu
# timeseriesprojectpsu
# timeseriesprojectpsu
