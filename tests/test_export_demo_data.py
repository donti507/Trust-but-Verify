"""Offline checks for the reviewer supplement, using only generated fixtures."""
import json

import pandas as pd

from scripts import export_demo_data as demo


def write(path, *rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


def test_illustrations_and_offline_copy(tmp_path):
    demo.export(tmp_path)
    root = tmp_path / "demo"
    raw = (root / "data/docs.json").read_text(encoding="utf-8")
    assert (root / "assets/docs.js").read_text(encoding="utf-8") == "const DATA = " + raw.rstrip() + ";\n"
    data = json.loads(raw)
    assert data["registered"] / data["costs"]["critical"] == 0.0955
    assert round(data["registered"] / data["costs"]["major"], 5) == 0.955
    assert len(data["docs"]) == 2
    for doc in data["docs"]:
        assert doc["source"] == "Illustrative"
        for f in doc["fields"]:
            assert len(f["samples"]) == 5 and len(f["checks"]) == 7
            if f["span"]:
                assert doc["text"][slice(*f["span"])] == f["samples"][0]


def test_cached_synthetic_only_with_alias_offsets(tmp_path):
    base = tmp_path / "data/synthetic"
    cache = tmp_path / "cache"
    text = "Synthetic Party A and Synthetic Party B\nFixed rate 5.25%"
    meta = dict(doc_id="fixture", collection="synthetic", split="syn_test")
    write(base / "docs.jsonl", meta)
    write(base / "gold.jsonl", dict(meta, trade={"fixed_leg": {"fixed_rate": {"value": "0.0425"}}}))
    (base / "text").mkdir()
    (base / "text/fixture.txt").write_text(text)
    (cache / "risk").mkdir(parents=True)
    row = dict(meta, field=demo.RATE, p_full_logistic=.4, e=1)
    pd.DataFrame([row, dict(row, collection="real", split="real_test", p_full_logistic=.1)]).to_parquet(
        cache / "risk/open_weights.parquet")
    records = [dict(doc_id="fixture", schema_valid=True, k=i, fields={demo.RATE: {
        "value": .0525 if i < 4 else .0425, "raw_value": "5.25%" if i < 4 else "4.25%",
        "span": [text.index("5.25%"), len(text)]}}) for i in range(5)]
    path = cache / "extract/open_weights/fixture.jsonl"
    write(path, *reversed(records))
    write(cache / "verify/open_weights/fixture.json",
          dict(doc_id="fixture", rules={"V5": {demo.RATE: {"verdict": "HARD", "detail": "Mismatch"}}}))
    demo.export(tmp_path)
    doc = json.loads((tmp_path / "demo/data/docs.json").read_text())["docs"][2]
    assert doc["source"] == "Cached synthetic"
    field, = doc["fields"]
    assert field["p"] == .4 and field["agreement"] == 4 and field["gold"] == "0.0425"
    assert doc["text"] == "Alpha Bank and Beta Corp\nFixed rate 5.25%"
    assert doc["text"][slice(*field["span"])] == "5.25%"
    assert field["checks"][4]["reason"] == "Mismatch"
    write(path, *records[:4])
    assert not list(demo.cached(tmp_path, "open_weights"))


def test_paper_presets_share_one_illustrative_confirmation():
    doc = demo.illustrative(True)
    fields = {f["path"]: f for f in doc["fields"]}
    expected = [(demo.RATE, .31, 100, False), (demo.ADDRESS, .08, .2, False),
                ("floating_leg.payment_frequency", .40, 10, True),
                (demo.PAYER, .04, 100, True), (demo.RECEIVER, .04, 100, True)]
    assert doc["title"] == "Figure 1 confirmation"
    for path, p, cost, error in expected:
        field = fields[path]
        assert (field["p"], field["cost"], field["error"], field["agreement"]) == (p, cost, error, 5)
    assert [c["status"] for c in fields[demo.FREQ]["checks"]] == ["HARD", "PASS"] + ["NONE"] * 5
    assert [c["status"] for c in fields[demo.RATE]["checks"]] == ["PASS", "PASS", "NONE", "NONE", "HARD", "NONE", "NONE"]
    assert fields[demo.RATE]["checks"][4]["reason"] == "10M x 3.25% x 0.5 = 162,500 != 412,500 stated"
    for path in (demo.PAYER, demo.RECEIVER):
        assert all(c["status"] == "PASS" for c in fields[path]["checks"])
