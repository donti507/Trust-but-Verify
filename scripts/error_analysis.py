"""Group extraction errors by field and likely cause, from cache only (no model calls).

Usage: python scripts/error_analysis.py --model frontier --splits dev syn_test
Writes results/error_analysis/<model>_<collection>.md
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re

from trustswap.extract.evaluate import canonical, load_gold, load_records, outcome
from trustswap.synth.render import trade_fields

ROOT = Path(__file__).resolve().parents[1]


def cause(path, record, item, gold_value):
    if record is None:
        return "no extraction cached"
    if record.get("finish_reason") == "length" or record.get("truncated"):
        return "truncated output"
    if not record.get("schema_valid", True):
        return "schema-invalid output"
    if item is None or item.get("value") in (None, "") and item.get("raw_value") in (None, ""):
        return "missing (model left it empty)" if gold_value is not None else "spurious empty"
    raw, value = item.get("raw_value"), item.get("value")
    if gold_value is None:
        return "spurious value (gold says absent)"
    if raw and value is None:
        return "format: raw text not parseable"
    if raw and canonical(path, raw) == canonical(path, gold_value):
        return "format: normalisation mismatch"
    if item.get("span") is None:
        return "value not found in text (no span)"
    if isinstance(value, str) and isinstance(gold_value, str) and \
            re.sub(r"\W", "", value).lower() == re.sub(r"\W", "", gold_value).lower():
        return "format: spelling/punctuation only"
    return "wrong value"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", default="frontier", choices=("frontier", "open_weights"))
    ap.add_argument("--collection", default="synthetic")
    ap.add_argument("--splits", nargs="+", default=["dev", "syn_test"])
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    ap.add_argument("--cache", type=Path, default=ROOT / "cache")
    ap.add_argument("--examples", type=int, default=10)
    a = ap.parse_args(argv)

    import json
    docs = [json.loads(l) for l in open(a.data / a.collection / "docs.jsonl") if l.strip()]
    docs = [d for d in docs if d.get("split") in a.splits]
    gold = load_gold(a.data / a.collection / "gold.jsonl")
    records = load_records(a.cache / "extract" / a.model)

    total, by_cause, by_field, examples = 0, Counter(), Counter(), defaultdict(list)
    for d in docs:
        g = gold.get(d["doc_id"])
        if g is None:
            continue
        recs = records.get(d["doc_id"]) or []
        rec = next((r for r in recs if r.get("k", 0) == 0), recs[0] if recs else None)
        for path, term in trade_fields(g.trade).items():
            total += 1
            item = (rec or {}).get("fields", {}).get(path) if rec else None
            predicted = None if item is None else item.get("value")
            if outcome(path, predicted, term) == "match":
                continue
            gv = None if term is None else term.value
            c = cause(path, rec, item, gv)
            by_cause[c] += 1
            by_field[path] += 1
            if len(examples[c]) < a.examples:
                examples[c].append((d["doc_id"], path, None if item is None else item.get("raw_value"), predicted, gv))

    errors = sum(by_cause.values())
    out = ROOT / "results" / "error_analysis"
    out.mkdir(parents=True, exist_ok=True)
    f = out / f"{a.model}_{a.collection}.md"
    lines = [f"# Error analysis — {a.model}, {a.collection} ({', '.join(a.splits)})", "",
             f"Fields: {total:,} · errors: {errors:,} ({100 * errors / max(total, 1):.2f}%)", "",
             "## By cause", "", "| Cause | Errors | Share |", "| --- | ---: | ---: |"]
    lines += [f"| {c} | {n} | {100 * n / max(errors, 1):.1f}% |" for c, n in by_cause.most_common()]
    lines += ["", "## By field (top 15)", "", "| Field | Errors |", "| --- | ---: |"]
    lines += [f"| {p} | {n} |" for p, n in by_field.most_common(15)]
    for c, rows in examples.items():
        lines += ["", f"## Examples: {c}", "", "| Doc | Field | Raw text | Extracted | Gold |", "| --- | --- | --- | --- | --- |"]
        lines += [f"| {doc} | {p} | `{raw}` | `{pv}` | `{gv}` |" for doc, p, raw, pv, gv in rows]
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {f}: {errors} errors of {total} fields")
    for c, n in by_cause.most_common():
        print(f"  {n:5d}  {c}")


if __name__ == "__main__":
    main()
