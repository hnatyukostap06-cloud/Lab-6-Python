import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path

from .exceptions import MalformedProductRecordError


REQUIRED_FIELDS = {
    "id",
    "name",
    "category_id",
    "category_name",
    "price",
    "currency",
    "quantity",
}


def import_products_csv(path: str | Path) -> list[dict]:
    with Path(path).open("r", encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames is None or not REQUIRED_FIELDS.issubset(reader.fieldnames):
            raise MalformedProductRecordError("CSV не містить усіх обов'язкових полів")

        records: list[dict] = []
        for line_number, row in enumerate(reader, start=2):
            try:
                record_id = int(row["id"])
                category_id = int(row["category_id"])
                quantity = int(row["quantity"])
                price = Decimal(row["price"])
            except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
                raise MalformedProductRecordError(
                    f"Некоректний запис товару у рядку {line_number}"
                ) from exc

            if not price.is_finite():
                raise MalformedProductRecordError(
                    f"Некоректна ціна товару у рядку {line_number}"
                )
            if record_id <= 0 or category_id <= 0 or quantity < 0 or price < 0:
                raise MalformedProductRecordError(
                    f"Некоректні значення товару у рядку {line_number}"
                )
            if not row["name"].strip() or not row["category_name"].strip():
                raise MalformedProductRecordError(
                    f"Порожня назва товару або категорії у рядку {line_number}"
                )
            currency = row["currency"].strip().upper()
            if len(currency) != 3 or not currency.isalpha():
                raise MalformedProductRecordError(
                    f"Некоректна валюта товару у рядку {line_number}"
                )

            records.append(
                {
                    "id": record_id,
                    "name": row["name"].strip(),
                    "category_id": category_id,
                    "category_name": row["category_name"].strip(),
                    "price": price,
                    "currency": currency,
                    "quantity": quantity,
                    "description": (row.get("description") or "").strip(),
                }
            )
    return records
