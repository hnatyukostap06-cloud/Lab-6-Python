import json

from shop.exporters import export_catalog_json


def test_exporter_writes_json_catalog(tmp_path, catalog):
    output = tmp_path / "catalog.json"
    export_catalog_json(catalog, output)

    data = json.loads(output.read_text(encoding="utf-8"))
    assert len(data) == 3
    assert data[0]["currency"] == "UAH"
