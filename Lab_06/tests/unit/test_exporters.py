import json

from shop.exporters import export_order


def test_export_order_round_trip(tmp_path):
    output = tmp_path / "order.json"
    order = {"id": 1, "total": 100.0, "status": "paid"}
    export_order(order, output)
    assert output.exists()
    assert json.loads(output.read_text(encoding="utf-8")) == order
