# Лабораторная работа № 15 — Вариант 5: Учёт посещаемости

Репозиторий содержит реализацию подсистемы «Учёт посещаемости» (Вариант 5) с разделением на предметную модель, чистое вычислительное ядро (императивная и функциональная версии), источники данных, сервис и CLI.

## Структура репозитория
- `.github/workflows/tests.yml` — автозапуск `unittest` при пуше/PR на GitHub
- `.gitignore` — исключение служебных файлов и кэша Python
- `data/attendance.csv` — синтетический набор из 10 записей (UTF-8)
- `tests/test_attendance.py` — 12 модульных и интеграционных тестов `unittest`
- `main.py` — точка входа CLI
- `model.py` — неизменяемые модели `AttendanceRecord` и `RiskItem` с проверкой инвариантов
- `rules.py` — две эквивалентные реализации правила (`find_at_risk_imperative` и `find_at_risk_functional`)
- `service.py` — сервис `AttendanceService` с явной передачей источника и правила
- `sources.py` — адаптеры источников (`MemorySource`, `CsvTextSource`, `CsvFileSource`)
- `Otchet_Lab15_Variant5_Zolotar_Mikhail.docx` — готовый отчёт по лабораторной работе

## Требования и зависимости
- **Python:** 3.11 или новее.
- **Зависимости:** только стандартная библиотека Python (`dataclasses`, `csv`, `io`, `pathlib`, `collections`, `argparse`, `unittest`). Внешние пакеты не требуются.

## Формат входного CSV
Кодировка **UTF-8**, обязательные столбцы `student_id,lesson_id,status` (допустимые статусы: `present`, `excused`, `absent`):

```csv
student_id,lesson_id,status
101,1,present
101,2,present
101,3,excused
101,4,absent
```

## Команды запуска
```bash
python main.py --source memory --rule imperative --min-rate 0.75
python main.py --source csv --file data/attendance.csv --rule functional --min-rate 0.75
python -m unittest discover -s tests -v
```

## Ограничения
- Данные загружаются в оперативную память целиком в виде кортежа `AttendanceRecord`.
- Для корректного сравнения парадигм используется единая фиксированная политика (`present` и `excused` учитываются как посещённые занятия, граница `min_rate` не входит в группу риска, сортировка по `attendance_rate` и `student_id`).
