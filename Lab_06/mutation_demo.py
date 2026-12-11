from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parent
MODEL = ROOT / "src" / "shop_project" / "shop" / "models.py"

ORIGINAL = """    def stock_value(self) -> Money:
        return self.product.price * self.quantity
"""

MUTANT = """    def stock_value(self) -> Money:
        return self.product.price * max(0, self.quantity - 1)
"""


def main() -> int:
    source = MODEL.read_text(encoding="utf-8")
    if MUTANT in source:
        print("Mutation вже активна: production-код залишено навмисно зламаним.")
    elif ORIGINAL in source:
        MODEL.write_text(source.replace(ORIGINAL, MUTANT), encoding="utf-8")
        print("Mutation demo: quantity у stock_value навмисно зменшено на один.")
        print("Production-код навмисно залишено мутованим.")
    else:
        print("Не вдалося знайти production-код для mutation demo.")
        return 2
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-v",
        "tests/unit/test_models.py::test_stock_value_is_calculated",
    ]
    process = subprocess.run(command, cwd=ROOT)
    if process.returncode == 0:
        print("ПОМИЛКА DEMO: mutant не був виявлений тестом.")
        return 1

    print("Очікуваний результат: mutant виявлено, test FAILED.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
