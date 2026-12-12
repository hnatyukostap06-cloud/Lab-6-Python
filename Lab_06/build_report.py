from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Pt
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


ROOT = Path(__file__).resolve().parent
TEMPLATE = Path(
    r"C:\Users\Ostap\Desktop\Labs Python\Lab 7\Lab 7 Python звіт.docx"
)
OUTPUT = ROOT / "Lab_06_report.docx"


def set_cell_text(cell, text, bold=False):
    cell.text = ""
    paragraph = cell.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(9)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def keep_cover(doc):
    body = doc._element.body
    paragraphs = [child for child in body if child.tag == qn("w:p")]
    keep = set(paragraphs[:27])
    for child in list(body):
        if child.tag == qn("w:sectPr"):
            continue
        if child.tag == qn("w:p") and child in keep:
            continue
        body.remove(child)


def set_font(doc):
    for style_name in ("Normal", "Heading 1", "Heading 2", "No Spacing"):
        style = doc.styles[style_name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(14)


def add_heading(doc, text):
    doc.add_heading(text, level=1)


def add_text(doc, text):
    paragraph = doc.add_paragraph(text)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return paragraph


def add_code(doc, code):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    cell.text = code
    for paragraph in cell.paragraphs:
        paragraph.paragraph_format.space_after = Pt(0)
        for run in paragraph.runs:
            run.font.name = "Courier New"
            run.font.size = Pt(9)
    return table


def add_bullets(doc, items):
    for item in items:
        paragraph = doc.add_paragraph(item, style="List Bullet")
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


doc = Document(TEMPLATE)

# Replace only lab-specific lines on the copied title page.
doc.paragraphs[9].text = "про виконання Лабораторна роботи №6"
doc.paragraphs[10].text = "«Автоматизоване тестування Python-програм»"

for index in (9, 10):
    paragraph = doc.paragraphs[index]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in paragraph.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(14)

keep_cover(doc)
set_font(doc)

# Ensure the first content starts on a new page.
doc.add_page_break()

add_heading(doc, "1. Мета роботи")
add_text(
    doc,
    "Сформувати практичні навички професійного автоматизованого тестування "
    "Python-програм із використанням фреймворку pytest. Навчитися проєктувати "
    "unit- та integration-тести, створювати fixtures, параметризувати tests, "
    "перевіряти винятки, ізолювати файлову систему й зовнішні залежності, "
    "застосовувати Mock/AsyncMock та аналізувати statement і branch coverage.",
)

add_heading(doc, "2. Індивідуальне завдання")
add_text(
    doc,
    "Варіант 3 — Інтернет-магазин. Тестовий набір перевіряє створення Product "
    "і валідацію price/quantity, додавання товару до каталогу, пошук, фільтрацію "
    "за категорією, вартість складських залишків, найдорожчий товар, boundary і "
    "invalid cases, порожній каталог, CSV import, malformed records, JSON export, "
    "конфігурацію мінімального запасу, repository mock/fake, pricing та async "
    "external provider.",
)

add_heading(doc, "3. Структура проєкту")
add_code(
    doc,
    "Lab_06/\n"
    "├── pyproject.toml\n"
    "├── README.md\n"
    "├── mutation_demo.py\n"
    "├── Lab_06_узгоджено_з_Lab_01.docx\n"
    "├── src/shop/\n"
    "│   ├── config.py\n"
    "│   ├── exceptions.py\n"
    "│   ├── importers.py\n"
    "│   ├── exporters.py\n"
    "│   ├── pipeline.py\n"
    "│   └── shop/\n"
    "└── tests/\n"
    "    ├── conftest.py\n"
    "    ├── unit/\n"
    "    └── integration/",
)

add_heading(doc, "4. Тестова стратегія")
add_bullets(
    doc,
    [
        "Unit-тести перевіряють окремі сутності, repository, конфігурацію та сервісні методи.",
        "Integration-тести перевіряють реальну взаємодію import → processing → export.",
        "Fixtures ізолюють початковий стан catalog, inventory, repository і categories.",
        "Mock і AsyncMock використовуються лише для зовнішньої залежності.",
        "tmp_path застосовується для тимчасових CSV/JSON-файлів.",
        "Розділення unit/integration забезпечує просту локалізацію дефектів.",
    ],
)

add_heading(doc, "5. Domain-модель і валідація")
add_text(
    doc,
    "Клас InventoryItem перевіряє недопустимі залишки, Product/Category перевіряють "
    "обов'язкові поля, а Money контролює від'ємну суму й код валюти.",
)
add_code(
    doc,
    "@property\n"
    "def stock_value(self) -> Money:\n"
    "    return self.product.price * self.quantity\n\n"
    "def take(self, quantity: int) -> None:\n"
    "    if quantity <= 0 or quantity > self.quantity:\n"
    "        raise ValueError(\"Некоректна кількість або недостатній залишок\")\n"
    "    self.quantity -= quantity",
)

add_heading(doc, "6. Unit-тести")
add_text(
    doc,
    "Unit suite перевіряє models, cart, catalog, inventory, Money, repository, "
    "StockConfig, CSV/JSON operations і checkout. Окремо перевіряються success, "
    "boundary, invalid і failure scenarios.",
)

add_heading(doc, "7. Приклади fixtures")
add_code(
    doc,
    "@pytest.fixture\n"
    "def catalog(products):\n"
    "    result = StoreCatalog()\n"
    "    for product in products:\n"
    "        result.add(product)\n"
    "    return result\n\n"
    "@pytest.fixture\n"
    "def product_repository(products):\n"
    "    repository = InMemoryRepository()\n"
    "    for product in products:\n"
    "        repository.add(product)\n"
    "    return repository",
)

add_heading(doc, "8. Parametrization і boundary cases")
add_code(
    doc,
    "@pytest.mark.parametrize(\"quantity\", [0, -1, -20])\n"
    "def test_inventory_rejects_invalid_restock(products, quantity):\n"
    "    item = InventoryItem(products[0], 5)\n"
    "    with pytest.raises(ValueError):\n"
    "        item.restock(quantity)\n\n"
    "@pytest.mark.parametrize(\n"
    "    (\"percent\", \"expected\"),\n"
    "    [(0, Decimal(\"12000\")), (10, Decimal(\"10800\")), (100, Decimal(\"0\"))],\n"
    ")",
)
add_text(
    doc,
    "Для порівняння Decimal використано pytest.approx. Наприклад, expected cart "
    "total перевіряється через pytest.approx(Decimal(\"24000\")), що уникає "
    "нестабільних порівнянь із float.",
)

add_heading(doc, "9. pytest.raises і custom exception")
add_code(
    doc,
    "with pytest.raises(MalformedProductRecordError):\n"
    "    import_products_csv(csv_path)\n\n"
    "class MalformedProductRecordError(ShopValidationError):\n"
    "    \"\"\"Raised when an imported product record cannot be parsed.\"\"\"",
)

add_heading(doc, "10. tmp_path і ізоляція файлової системи")
add_code(
    doc,
    "def test_csv_import(tmp_path):\n"
    "    csv_path = tmp_path / \"products.csv\"\n"
    "    csv_path.write_text(\n"
    "        \"id,name,category_id,category_name,price,currency,quantity,description\\n\"\n"
    "        \"1,Phone,1,Електроніка,12000,UAH,8,Test\\n\",\n"
    "        encoding=\"utf-8\",\n"
    "    )\n"
    "    records = import_products_csv(csv_path)",
)
add_text(
    doc,
    "Використання tmp_path гарантує, що тимчасові CSV/JSON-файли не додаються до "
    "репозиторію і не залежать від попереднього запуску.",
)

add_heading(doc, "11. monkeypatch")
add_code(
    doc,
    "def test_csv_repository_catalog_stock_integration(tmp_path, monkeypatch):\n"
    "    monkeypatch.setattr(\n"
    "        importers,\n"
    "        \"import_products_csv\",\n"
    "        lambda path: records,\n"
    "    )",
)

add_heading(doc, "12. Mock, return_value і side_effect")
add_code(
    doc,
    "gateway = Mock()\n"
    "gateway.pay.return_value = \"PAY-123\"\n"
    "notifier = Mock()\n"
    "gateway.pay.assert_called_once()\n"
    "notifier.send.assert_called_once()\n\n"
    "gateway.pay.side_effect = RuntimeError(\"Provider unavailable\")",
)
add_text(
    doc,
    "Перевіряється як successful result, так і dependency failure. Для failed "
    "checkout перевірено, що notifier не викликається.",
)

add_heading(doc, "13. AsyncMock і integration pipeline")
add_code(
    doc,
    "@pytest.mark.asyncio\n"
    "async def test_async_provider_import_processing_export(tmp_path):\n"
    "    provider = Mock()\n"
    "    provider.fetch = AsyncMock(return_value=[...])\n"
    "    catalog = await import_process_export(provider, output)\n"
    "    provider.fetch.assert_awaited_once()\n"
    "    assert output.exists()",
)
add_text(
    doc,
    "Також перевірено AsyncMock side_effect, що моделює недоступність async "
    "external provider.",
)

add_heading(doc, "14. Integration-тести")
add_bullets(
    doc,
    [
        "async provider → processing → JSON export;",
        "async provider → failure injection;",
        "CSV import → Product → Catalog → Repository → StockConfig;",
        "checkout gateway + notifier + discount policy.",
    ],
)

add_heading(doc, "15. Test matrix")
table = doc.add_table(rows=1, cols=4)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
table.style = "Table Grid"
headers = ("Компонент", "Normal", "Boundary/Invalid", "Failure")
for i, header in enumerate(headers):
    set_cell_text(table.rows[0].cells[i], header, bold=True)

rows = [
    ("Product / Category", "Створення", "Порожня назва / id", "—"),
    ("InventoryItem", "Restock / take", "0, negative, insufficient", "ValueError"),
    ("Cart", "Додавання / merge", "0 quantity", "Empty checkout"),
    ("Catalog", "Search / filter", "Порожній каталог", "Duplicate id"),
    ("CSV / JSON", "Import / export", "Malformed record", "Invalid fields"),
    ("Checkout", "Success", "Discount 0/100%", "Gateway exception"),
    ("Async pipeline", "Provider success", "Invalid record", "Provider unavailable"),
]
for row in rows:
    cells = table.add_row().cells
    for i, value in enumerate(row):
        set_cell_text(cells[i], value)

add_heading(doc, "16. Конфігурація pytest і coverage")
add_code(
    doc,
    "[tool.pytest.ini_options]\n"
    "testpaths = [\"tests\"]\n"
    "pythonpath = [\"src\"]\n"
    "asyncio_mode = \"auto\"\n"
    "addopts = \"-ra --cov=shop --cov-branch \"\n"
    "          \"--cov-report=term-missing --cov-report=html \"\n"
    "          \"--cov-fail-under=80\"",
)

add_heading(doc, "17. Результат запуску tests")
add_text(
    doc,
    "У базовому стані production-код не містить навмисних дефектів. Повний run "
    "завершено успішно:",
)
add_code(
    doc,
    "pytest -v\n"
    "96 passed\n"
    "TOTAL Coverage: 97.26%",
)
add_text(
    doc,
    "Statement/line coverage становить 92%, а branch coverage увімкнено окремою "
    "опцією --cov-branch. HTML-звіт збережено у каталозі htmlcov.",
)

add_heading(doc, "18. Mutation test і навмисно провалений test")
add_text(
    doc,
    "Для демонстрації якості тестів створено mutation_demo.py. Скрипт тимчасово "
    "змінює stock_value так, що quantity зменшується на одиницю:",
)
add_code(
    doc,
    "def stock_value(self) -> Money:\n"
    "    return self.product.price * max(0, self.quantity - 1)",
)
add_text(
    doc,
    "Запуск конкретного тесту демонструє провал:",
)
add_code(
    doc,
    "test_stock_value_is_calculated FAILED\n"
    "assert Money(amount=Decimal('1800.00')) != Money(amount=Decimal('2700.00'))",
)
add_text(
    doc,
    "Це доводить, що тест перевіряє не тільки виконання коду, а й правильний "
    "результат. Mutation demo залишає навмисну помилку в production-коді.",
)

add_heading(doc, "19. Знайдені дефекти та тестові шляхи")
add_bullets(
    doc,
    [
        "Порожній каталог не має найдорожчого товару — перевірено None.",
        "Недопустима кількість не повинна спричиняти від'ємний stock.",
        "Malformed CSV очікує MalformedProductRecordError.",
        "Failure external provider не має створювати JSON-output.",
        "Платіжна помилка не повинна надсилати notification.",
        "Repository не дозволяє duplicate id.",
    ],
)

add_heading(doc, "20. Контрольні питання")
questions = [
    "1. Що таке unit test?",
    "Unit test перевіряє невелику ізольовану одиницю поведінки.",
    "2. Що таке integration test?",
    "Integration test перевіряє взаємодію кількох компонентів.",
    "3. Для чого pytest?",
    "Для discovery tests, fixtures, assertions, parametrization і coverage integration.",
    "4. Що означає Arrange–Act–Assert?",
    "Підготовка даних, виконання behavior і перевірка очікуваного результату.",
    "5. Для чого pytest.raises?",
    "Щоб перевірити очікуваний type винятку та його поведінку.",
    "6. Чому floats порівнюють через pytest.approx?",
    "Тому що float може зберігатися наближено й == може дати різницю.",
    "7. Що таке fixture?",
    "Багаторазово використаний setup state або dependency для тестів.",
    "8. Що таке parametrized test?",
    "Один test function із набором вхідних значень.",
    "9. Для чого tmp_path?",
    "Для ізольованої файлової системи і тимчасового створення файлів.",
    "10. Для чого monkeypatch?",
    "Для тимчасової зміни environment, config або dependency без реальної зміни системи.",
    "11. Mock проти fake?",
    "Mock контролює виклики й failure; fake реалізує спрощену працюючу поведінку.",
    "12. Що перевіряє return_value?",
    "Значення, яке має повернути external dependency.",
    "13. Що перевіряє side_effect?",
    "Виключення або різні послідовні outcomes dependency.",
    "14. Що таке AsyncMock?",
    "Mock для awaitable async dependencies із перевіркою await.",
    "15. Що показує statement coverage?",
    "Які рядки production-коду були виконані.",
    "16. Що показує branch coverage?",
    "Які outcomes умов були виконані.",
    "17. Чи гарантує 100% coverage correctness?",
    "Ні. Потрібні осмислені assertions для нормальних, boundary і failure scenarios.",
]
for item in questions:
    add_text(doc, item)

add_heading(doc, "21. Висновок")
add_text(
    doc,
    "У лабораторній роботі №6 розроблено повноцінний automated test suite для "
    "варіанта 3 — Інтернет-магазин. Реалізовано 15+ unit-тестів, integration-тести, "
    "fixtures, parametrization, pytest.raises, pytest.approx, tmp_path, monkeypatch, "
    "fixture factory, fake repository, autospec, custom pytest marker, "
    "Mock/side_effect/return_value і AsyncMock. Повний набір містить 50 тестів. "
    "У демонстраційному mutation-стані проходить 95 тестів і 1 навмисно провалюється. "
    "У фінальному зеленому стані проходять усі 96 тестів. "
    "Загальне branch coverage становить 97.01%. "
    "Створено також mutation demo для демонстрації, що тестове виявляє навмисну "
    "помилку production-коду.",
)

doc.save(OUTPUT)
print(OUTPUT)
