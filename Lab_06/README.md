# Лабораторна робота №6 — автоматизоване тестування

**Варіант 3: Інтернет-магазин**

## Мета

Створити приклад предметної області інтернет-магазину та перевірити його pytest-тестами: нормальні сценарії, межі й помилки введення, роботу репозиторію, імпорт/експорт файлів, конфігурацію, взаємодію з mock-залежностями й асинхронним зовнішнім провайдером.

## Структура

```text
src/application/
  __init__.py
  models.py               Product
  services.py             каталог, знижки та async stock
  repositories.py         ProductRepository і in-memory реалізація
  config.py               ShopConfig та environment configuration
  exporters.py            JSON export
  importers.py            CSV та ProductImportError
tests/
  conftest.py             fixtures products, catalog і module-scoped product_factory
  unit/
    test_models.py
    test_services.py
    test_validators.py
    test_configuration.py
    test_exporters.py
  integration/
    test_import_export.py
    test_configuration.py
```

## Test matrix

| Область | Перевірки |
|---|---|
| Models/validators | коректне створення; мінімальна додатна ціна; порожні/нестрокові поля; price ≤ 0, NaN, infinity, bool та нечисловий ввід; quantity < 0, дробове, рядок і bool; quantity = 0 |
| Services/repository | додавання, пошук, фільтрація, inventory value, знижки, середня кількість із `pytest.approx`, stock boundary, duplicate/missing SKU, autospec та взаємодія з repository |
| Configuration | `SHOP_MINIMUM_STOCK` через `monkeypatch`, default/invalid config unit-тестами; наскрізна перевірка конфігурації каталогу окремо |
| JSON exporter | прямий export product і порожньої колекції через `tmp_path` |
| Dependencies | `monkeypatch.setattr` із `MagicMock`; pricing `Mock.return_value`/`side_effect`; autospecced `AsyncMock`, invalid data та timeout |
| Files | CSV import, порожній файл, неправильний заголовок, зайві колонки, malformed CSV/record та exception chaining; JSON export; `tmp_path` |
| Integration | CSV import → async stock refresh → discount processing → JSON export; конфігурація → low-stock filtering |

## Запуск

```powershell
python -m pip install -e ".[dev]"
python -m pytest
```

`python -m pytest` запускає весь suite, виводить statement/branch coverage,
створює `htmlcov/index.html` і вимагає щонайменше 90% coverage.
Integration-тести позначені marker-ом `integration`; для вибіркового запуску без
coverage gate використовуйте `python -m pytest -m integration --no-cov`.

## Ключові рішення

- Ціни зберігаються як `Decimal`, щоб уникнути похибок двійкової арифметики для грошей.
- Каталог залежить від `ProductRepository` (Protocol), тож інфраструктуру можна замінити mock-ом або іншою реалізацією.
- `minimum_stock` включний: товари нижче або рівно на порозі вважаються низьким запасом; конфігурацію можна передати явно або прочитати з `SHOP_MINIMUM_STOCK`.
- Discount policy повертає частку від `0` до `1`; некоректні значення та помилки pricing dependency не маскуються.
- Імпортер зупиняється на першому некоректному рядку й повідомляє його номер, зберігаючи exception cause; некоректні external stock values також відхиляються.
- Integration-тест перевіряє CSV → catalog/search → async stock refresh → discount calculation → JSON export.
- `product_factory` має module scope, тоді як `products` і `catalog` використовують стандартний function scope; це демонструє різний життєвий цикл fixtures без спільного mutable тестового стану.
- `monkeypatch.setattr` разом із `MagicMock` демонструє тимчасову заміну методу; `monkeypatch.setenv`/`delenv` ізолюють конфігураційні тести.
- `--import-mode=importlib` дає змогу мати рекомендовані однойменні `test_configuration.py` у unit та integration без конфлікту імпортів.
- Coverage threshold — 90%; fixtures, autospec, custom `integration` marker та exception chaining демонструють додаткові можливості pytest.

## Перевірені результати

Останній повний запуск: **64 passed, 0 failed** (57 unit + 7 integration).
Statement coverage — **145/145 (100%)**; branch coverage — **34/34 (100%)**.
Окремо перевірено випадок кількості, рівної `minimum_stock`, і failure paths
для CSV, pricing dependency та async stock provider.

## Контрольні питання (короткі відповіді)

1. **Автоматизований тест** — кодова перевірка очікуваної поведінки програми; він швидко повторюється й допомагає знаходити дефекти та регресії.
2. **Unit test** перевіряє одну невелику одиницю ізольовано; **integration test** перевіряє взаємодію компонентів. Піраміда тестування передбачає багато швидких unit-тестів, менше integration і ще менше повільних end-to-end.
3. **pytest** — фреймворк тестування Python. Він знаходить `test_*.py`/`*_test.py` і функції `test_*`; `-v` дає докладний перелік, `-x` зупиняє запуск на першій помилці.
4. **Arrange–Act–Assert** — підготувати дані, виконати дію, перевірити результат. `assert` фіксує умову, а `pytest.approx` враховує похибки float. Для помилок використовують `pytest.raises`, `match` перевіряє текст, а `exc_info.value` дає об’єкт exception.
5. **Boundary testing** перевіряє значення на межах і поруч із ними (наприклад, для 0–100: -0.01, 0, 0.01, 50, 99.99, 100, 100.01). `parametrize` запускає один тест на багатьох наборах; `ids` дають їм зрозумілі назви.
6. **Fixture** готує повторно використовувані дані/ресурси; код після `yield` прибирає ресурс. Scopes: function (типовий), class, module, package, session. `conftest.py` автоматично надає спільні fixtures. `tmp_path` — ізольована тимчасова тека.
7. **monkeypatch** тимчасово змінює змінні середовища, атрибути чи функції та автоматично відкочує зміни після тесту. Це забезпечує ізоляцію середовища.
8. **Test doubles:** Dummy — невикористовуваний заповнювач; Stub повертає задані відповіді; Fake має спрощену робочу реалізацію; Mock перевіряє виклики; Spy записує взаємодію. `spec` обмежує mock API; `return_value` задає результат, `side_effect` — послідовність або exception. Patch роблять там, де ім’я використовується. `AsyncMock` дозволяє перевіряти `await`-виклики.
9. **Flaky test** час від часу дає різний результат без зміни коду; він небезпечний, бо зменшує довіру до тестів. Unit-тест не повинен залежати від мережі; мокати все також погано — це перевіряє лише моки.
10. **Coverage** вимірює виконання коду: statement coverage — рядків/операторів, branch coverage — обох напрямків умов. `pytest-cov`, `--cov-report=term-missing` і HTML-звіт показують покриття та пропуски. 100% coverage не доводить відсутність багів; важливі змістовні assertions і незалежність тестів.

## Висновок

Реалізовано предметну область інтернет-магазину та ізольований test suite із unit- і integration-перевірками, fixture, параметризацією, обробкою винятків, файловими операціями, mock/async dependencies і coverage-конфігурацією. Повторний запуск усіх перевірок виконується однією командою `python -m pytest`.
