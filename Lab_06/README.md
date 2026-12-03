# Лабораторна робота №6 — інтернет-магазин

Варіант 3. Невеликий Python-проєкт інтернет-магазину з автоматизованими unit та integration tests на `pytest`.

## Встановлення

З кореневої папки проєкту виконайте:

```powershell
python -m pip install -e ".[dev]"
```

## Запуск тестів і coverage

```powershell
python -m pytest -v
```

Команда запускає всі тести, показує statement і branch coverage та створює HTML-звіт у папці `htmlcov/`. Щоб переглянути його, відкрийте `htmlcov/index.html`.

## Структура

- `src/shop/` — моделі товарів і кошика, грошовий тип, сервіси, протоколи, репозиторій та JSON-експортер.
- `tests/unit/` — unit-тести компонентів.
- `tests/integration/` — інтеграційні тести оформлення та експорту замовлення.
- `pyproject.toml` — залежності й конфігурація pytest та coverage.

Для розробки встановлюються `pytest`, `pytest-cov` та `pytest-asyncio` як dev-залежності.
