"""Offline checks for the registered runner. No real documents or model calls."""
import json
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts import run_real as runner
from trustswap.decide.policy import lambda_grid, load_costs
from trustswap.extract.clients import Completion
from trustswap.extract.prompt import gold_answer
from trustswap.common.schema import InterestRateSwap


def test_exact_exclusions_and_size():
    keep = [f"doc{i}" for i in range(123)]
    ids = keep + ["123_a2093388zex-10_52", "1000045_456_d548141dex1015"]
    assert runner.select_ids(ids) == set(keep)
    for invalid in [ids[:-1], ids[1:], ids + [ids[0]], ids + ["456_a2093388zex-10_52"],
                    ids[:-1] + ["999_456_d548141dex1015"]]:
        with pytest.raises(ValueError):
            runner.select_ids(invalid)


def test_kappa_uses_identity_and_all_43_pairs():
    def label(value, offset):
        return {"fixed_leg.fixed_rate": {"status": "explicit", "value": value, "span": [offset, offset + 1]}}

    pairs = [(label("0.04", 0), label("0.040", 8)), (label("0.05", 1), label("0.05", 9))] * 21
    pairs.append(pairs[0])
    assert "| Overall | 43 | undefined | 1.000000 |" in runner.agreement(pairs)
    pairs[0] = (label("0.04", 0), label("0.05", 0))
    assert "1.000000" not in runner.agreement(pairs)
    with pytest.raises(ValueError, match="43"):
        runner.agreement(pairs[:-1])


@pytest.mark.parametrize("n, certified", [(18, False), (20, True)])
def test_crc_excludes_real_and_uses_frozen_h3(tmp_path, n, certified):
    rows = [(str(i), "trade_date", "synthetic", "syn_test", 0, 0.1) for i in range(n)]
    rows += [(str(i), "trade_date", "real", "real_test", 1, 0.0) for i in range(123)]
    risk = pd.DataFrame(rows, columns=["doc_id", "field", "collection", "split", "e", "p_full_logistic"])
    result = runner.calibrate(risk, load_costs(), 0.05)
    assert result["calibration_n"] == n
    assert result["certified"] is certified
    assert result["lambda"] == (lambda_grid()[-1] if certified else 0)
    path = tmp_path / "real_eval.json"
    runner.write_json(path, {"models": {"frontier": {"field": dict(result, mean_doc_loss=0.05)}}})
    verdict, _ = runner.hypotheses._real_verdict(path, "frontier", "frozen", 0.05)
    assert verdict == ("supported" if certified else "not supported")


def test_registered_cache_resumes_after_interruption(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "doc.txt"
    path.write_text("Fixture")
    docs = {"doc": {"_text_path": path, "split": "real_test"}}
    spec = SimpleNamespace(model_id="offline")
    calls = []
    trade = InterestRateSwap(fixed_leg={}, floating_leg={})

    def complete(messages, *, temperature, seed):
        calls.append(seed)
        if len(calls) == 3:
            raise RuntimeError("interruption")
        return Completion(json.dumps(gold_answer(trade, "Fixture")))

    monkeypatch.setattr(runner, "OpenAICompatClient", lambda _: SimpleNamespace(params={}, complete=complete))
    with pytest.raises(RuntimeError, match="interruption"):
        runner.extract("frontier", spec, docs)
    assert len(runner.extract("frontier", spec, docs)["doc"]) == 5
    assert all(r["cached"] for r in runner.extract("frontier", spec, docs)["doc"])
    assert calls == [0, 1, 2, 2, 3, 4]


def test_prepare_uses_retained_overlap_and_exact_source(tmp_path, monkeypatch):
    from contextlib import closing
    from trustswap.annotate import store
    from trustswap.extract.evaluate import load_gold

    monkeypatch.chdir(tmp_path)
    db_path = tmp_path / "fixture.db"
    monkeypatch.setenv("ANNOTATION_DB", str(db_path))
    store.initialize(db_path)
    runner.DATA.mkdir(parents=True)
    ids = ["123_a2093388zex-10_52", "1000045_456_d548141dex1015"] + [f"d{i}" for i in range(123)]
    rows = []
    with closing(store.connect(db_path)) as db, db:
        db.executemany("INSERT INTO users VALUES (?,?,?)", [("a", "A1", b""), ("b", "A2", b"")])
        for i, doc in enumerate(ids):
            overlap = doc == ids[0] or doc in ids[2:45]
            text = f"Trade fixture {i}"
            digest = runner.sha256_bytes(text.encode())
            rows.append(json.dumps(dict(doc_id=doc, collection="real", sha256=digest, text_sha256=digest,
                                        trade={"fixed_leg": {}, "floating_leg": {}},
                                        annotators=["a", "b"] if overlap else ["a"], adjudicated=False)))
            db.execute("INSERT INTO documents VALUES (?,?,?,NULL,?,'[]')", (doc, digest, digest, text))
            db.execute("INSERT INTO cohort VALUES (?,?,0)", (doc, int(overlap)))
            if overlap:
                fields = {"trade_date": {"status": "absent"}}
                for user in ("a", "b"):
                    db.execute("INSERT INTO work VALUES (?,?,'final',1,?)",
                               (doc, user, json.dumps({"form": {"fields": fields}})))
    (runner.DATA / "gold_adjudicated.jsonl").write_text("\n".join(rows))
    docs, gold, report = runner.prepare()
    assert docs.keys() == gold.keys() == load_gold(runner.DATA / "gold.jsonl").keys() == set(ids[2:])
    assert {d["split"] for d in docs.values()} == {"real_test"}
    assert "| trade_date | 43 |" in report
    with closing(store.connect(db_path)) as db, db:
        db.execute("UPDATE documents SET text='changed' WHERE id='d0'")
    with pytest.raises(ValueError, match="source mismatch"):
        runner.prepare()


def test_step22_keeps_both_reports_and_verdicts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner.RESULTS.mkdir()
    outcomes = {"frontier": "not supported", "open_weights": "insufficient data"}

    def hypotheses_command(command, *, check):
        assert check and command[1:3] == ["scripts/hypotheses.py", "--include-real"]
        model = command[command.index("--model") + 1]
        text = "".join(f"## H{i} — Test\n\n**Verdict: {outcomes[model]}.** α = 0.05\n" for i in range(1, 6))
        (runner.RESULTS / "hypotheses.md").write_text(text, encoding="utf-8")

    monkeypatch.setattr(runner.subprocess, "run", hypotheses_command)
    verdicts = {model: runner.step22(model) for model in outcomes}
    for model, verdict in outcomes.items():
        assert list(verdicts[model].values()) == [verdict] * 5
        assert verdict in (runner.RESULTS / f"hypotheses_{model}.md").read_text(encoding="utf-8")
