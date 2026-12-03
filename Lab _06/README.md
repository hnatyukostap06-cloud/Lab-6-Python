# Лабораторна робота №6 — Варіант 3: Інтернет-магазин

## Вимоги
- Python 3.10 або новіший
- pytest, pytest-cov, pytest-asyncio

## Встановлення (Windows PowerShell)
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -e ".[dev]"
```

Якщо PowerShell не дозволяє активувати середовище, можна встановити залежності без активації:
```powershell
py -m pip install -e ".[dev]"
```

## Запуск усіх тестів із coverage
```powershell
py -m pytest -v --cov=shop --cov-branch --cov-report=term-missing --cov-report=html
```

HTML-звіт створюється в `htmlcov/index.html`.

## Окремі запуски
```powershell
py -m pytest tests/unit -v
py -m pytest tests/integration -v
py -m pytest tests/unit/test_models.py -v
py -m pytest tests/unit/test_services.py::test_catalog_finds_product_by_id -v
```

## Структура
- `src/shop/` — код інтернет-магазину (production code).
- `tests/unit/` — ізольовані перевірки окремих компонентів.
- `tests/integration/` — перевірки взаємодії імпорту, каталогу, обробки та експорту.
- `tests/conftest.py` — спільні fixtures.

У тестах репозиторій підміняється через `Mock(spec=ProductRepository)`, а взаємодія `PricingService` із `DiscountService` перевіряється через `MagicMock(spec=DiscountService)` із `return_value`, `side_effect` та assertions викликів. Асинхронний постачальник тестується через `AsyncMock`.

## Примітка
Проєкт використовує тестові дані та локальні тимчасові файли. Під час тестування немає звернень до інтернету, реальних платіжних сервісів або зовнішніх баз даних.
