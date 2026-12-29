"""Export an anonymous static supplement. No clients, training, or real data."""
import argparse
import json
from pathlib import Path
import re
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.build_demo import RULE_TEXT, _name, _span
from trustswap.decide.policy import load_costs
from trustswap.extract.evaluate import canonical, consistency
from trustswap.extract.parse import normalise_value
from trustswap.score.features import RULES, SEVERITY, VERDICTS

K, REGISTERED = 5, 9.55
COSTS = load_costs()
RATE, ADDRESS, FREQ = "fixed_leg.fixed_rate", "notice_address", "floating_leg.payment_frequency"
PAYER, RECEIVER, AMOUNT = "fixed_leg.payer", "fixed_leg.receiver", "fixed_leg.notional_amount"
CASES = ["Fixed rate", "Notice address", "Payment frequency", "Swapped parties"]
FOCUS = [RATE, ADDRESS, FREQ, PAYER]
PARTIES = {"Synthetic Party A": "Alpha Bank", "Synthetic Party B": "Beta Corp"}
BLOCK = re.compile(r"donti|yada|github|osf[.]io|wroc[lł]aw|@|http|www[.]", re.I)


def entry(path, raw, value, span, rejection, agreement, verdicts, p, gold, error):
    name = path.split(".")[-1]
    if not 0 <= p <= 1 or len(raw) != K or error not in (0, 1):
        raise ValueError(f"Invalid record for {path}")
    checks = []
    for rule in RULES:
        check = verdicts.get(rule, {})
        status = check.get("verdict", "NONE")
        if status not in VERDICTS:
            raise ValueError(f"Invalid verdict for {rule}")
        default = {"NONE": "No check for this field.", "UNDET": "Insufficient evidence.",
                   "PASS": "Check passed."}.get(status, RULE_TEXT[rule])
        reason = " ".join((check.get("detail") or default).split())
        checks.append(dict(rule=rule, status=status, reason=reason))
    return dict(path=path, name=_name(path), samples=raw, value=value, span=span,
                rejection=rejection, agreement=agreement, checks=checks, p=p, gold=gold,
                error=bool(error), severity=SEVERITY[name], cost=COSTS.c_bar(name), review=COSTS.r(name))


def illustrative(figure):
    """Build the paper confirmation or the independent missing-evidence example."""
    address = "Attn. Swaps Desk, 1 Example Plaza, New York"
    if figure:
        text = ("Notional: USD 10,000,000\nFixed Rate: 3.25% per annum\n"
                "Fixed Amount: USD 412,500\n(semi-annual, 30/360)\n"
                "Fixed Rate Payer: Party A (Alpha Bank)\nFloating Rate Payer: Party B (Beta Corp)\n"
                f"Floating Amounts are payable each month.\nNotices to: {address}")
        rows = [(RATE, "3.25%", "3.25%", .31), (ADDRESS, address, address, .08),
                (FREQ, "each month", "Monthly", .40), (PAYER, "Party B", "Party A", .04),
                (RECEIVER, "Party A", "Party B", .04), (AMOUNT, "10,000,000", "10,000,000", .012)]
    else:
        address = "1 Example Street"
        text = ("Trade parties\nParty A: Alpha Bank\nParty B: Beta Corp\n\nFixed leg\n"
                "Payer: Alpha Bank\nReceiver: Beta Corp\nNotional (USD): 10,000,000\n"
                "Fixed rate: 4.50%\nPayment frequency: Quarterly\nDay count: 30/360\n"
                f"\nNotices\nNotice address: {address}")
        rows = [(RATE, "4.50%", "4.50%", .024), (AMOUNT, "10,000,000", "10,000,000", .17),
                (PAYER, "Alpha Bank", "Alpha Bank", .047), (RECEIVER, "Beta Corp", "Beta Corp", .036),
                ("fixed_leg.payment_frequency", "Quarterly", "Quarterly", .06),
                (ADDRESS, address, address, .08)]
    fields = []
    for path, raw, truth, p in rows:
        start = text.rindex(raw)
        span = [start, start + len(raw)] if figure or path != AMOUNT else None
        checks = {"V1": ("PASS", "Valid field type and format.")}
        if path != ADDRESS or not figure:
            checks["V2"] = ("PASS", "Quoted text found.") if span else ("UNDET", "No evidence span cited.")
        if figure and path == RATE:
            checks["V5"] = ("HARD", "10M x 3.25% x 0.5 = 162,500 != 412,500 stated")
        if not figure and path in (AMOUNT, RATE):
            checks["V5"] = ("UNDET", "No fixed amount stated in the text.")
        if not figure and path == PAYER:
            checks["V6"] = ("PASS", "Payer is the other leg’s receiver.")
        if figure and path in (PAYER, RECEIVER):
            checks = {rule: ("PASS", detail) for rule, detail in zip(RULES, [
                "Both parties are present.", "The cited alias appears in the text.", "Dates remain in order.",
                "Schedule is unchanged.", "Party assignment leaves amounts unchanged.",
                "Both legs still mirror each other.", "Market conventions are unchanged."])}
        rejection = None
        try:
            value = normalise_value(path, raw)
        except ValueError as exc:
            value, rejection = None, str(exc)
            checks["V1"] = ("HARD", "not a CDM period form")
        gold = normalise_value(path, truth)
        verdicts = {k: dict(verdict=v, detail=d) for k, (v, d) in checks.items()}
        fields.append(entry(path, [raw] * K, value, span, rejection, K, verdicts, p, gold,
                            canonical(path, value) != canonical(path, gold)))
    return dict(title="Figure 1 confirmation" if figure else "Missing evidence", focus=RATE if figure else AMOUNT,
                source="Illustrative", text=text, fields=fields)


def alias(value):
    if isinstance(value, str):
        for old, new in PARTIES.items():
            value = value.replace(old, new)
    return value


def jsonl(path):
    with path.open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream if line.strip()]


def cached(root, model):
    base, cache = root / "data/synthetic", root / "cache"
    risk = cache / "risk" / f"{model}.parquet"
    for path in (risk, base / "docs.jsonl", base / "gold.jsonl"):
        if not path.resolve().is_relative_to(path.parent.absolute()):
            raise ValueError("Synthetic inputs must stay in their designated directory")
    if not risk.exists() or not (base / "docs.jsonl").exists():
        return
    scores = pd.read_parquet(risk, filters=[("collection", "==", "synthetic"),
                                           ("split", "in", ["train", "dev", "syn_test"])])
    manifests = {d["doc_id"]: d for d in jsonl(base / "docs.jsonl") if d["collection"] == "synthetic"}
    gold = {d["doc_id"]: d["trade"] for d in jsonl(base / "gold.jsonl") if d["collection"] == "synthetic"}
    for doc, group in scores.groupby("doc_id"):
        if doc not in gold or doc not in manifests or not re.fullmatch(r"[\w.-]+", doc):
            continue
        if not group.split.eq(manifests[doc]["split"]).all():
            continue
        paths = [base / "text" / f"{doc}.txt", cache / "extract" / model / f"{doc}.jsonl",
                 cache / "verify" / model / f"{doc}.json"]
        if not all(p.is_file() and p.resolve().is_relative_to(p.parent.absolute()) for p in paths):
            continue
        text = paths[0].read_text(encoding="utf-8")
        records = sorted(jsonl(paths[1]), key=lambda r: r["k"])
        verify = json.loads(paths[2].read_text(encoding="utf-8"))
        if ([r["k"] for r in records] != list(range(K)) or verify["doc_id"] != doc or
                any(r["doc_id"] != doc or not r["schema_valid"] for r in records)):
            continue
        fields = []
        for row in group.itertuples():
            path = row.field
            items = [r["fields"].get(path, {}) for r in records]
            first = items[0]
            span = _span(first.get("span"), len(text))
            if span:
                span = [len(alias(text[:offset])) for offset in span]
            term = gold[doc]
            for part in path.split("."):
                term = (term or {}).get(part)
            values = [alias(i.get("raw_value") or i.get("value")) for i in items]
            checks = {k: v[path] for k, v in verify["rules"].items() if path in v}
            fields.append(entry(path, values, alias(first.get("value")), span, first.get("normalise_error"),
                                round(K * consistency(records, path)), checks, row.p_full_logistic,
                                alias((term or {}).get("value")), row.e))
        for f in fields:
            for check in f["checks"]:
                check["reason"] = alias(check["reason"])
        if not fields or not all(p in alias(text) for p in PARTIES.values()):
            continue
        if any(f["path"].endswith((".payer", ".receiver")) and
               any(v and v not in PARTIES.values() for v in [*f["samples"], f["value"], f["gold"]])
               for f in fields):
            continue
        result = dict(text=alias(text), fields=fields, source="Cached synthetic", id=doc, model=model)
        if not BLOCK.search(json.dumps(result, ensure_ascii=False)):
            yield result


def numbers(payload):
    """Make the reviewer inventory from the same field values as the page."""
    lines = [
        "# Numerical sources",
        "",
        "Paper settings and controls",
        "",
        "- Figure 1 and stages 1–4 label the pipeline. V1–V7 identify the verifier families. "
        "K = 5, registered λ̂ = 9.55 and α = 0.05 are paper settings.",
        "- Critical 100, major 10, minor 0.2, r = 1 and Γ = 100 come from the cost configuration "
        "and policy loader. Severity follows the feature builder.",
        "- The illustrative log control runs from 0.1 to 100, with ticks at 0.1, 1, 10 and 100. "
        "It displays the selected λ. Thresholds are λ × r / c, giving 0.0955, 0.955 and 47.75 "
        "at reset. Probabilities range from 0 to 1.",
        "- Accepted error counts and review counts are recomputed from the field decisions. "
        "Review when p̂ × c exceeds λ × r. Sum the accepted error costs, cap at 100 and divide by 100. "
        "A single critical error gives loss 1.",
        "",
        "Each section below identifies its source. For illustrative cases, text, sample values, "
        "gold and risks are authored examples. Normalised outputs use the project parser. "
        "Offsets are zero-based, end-exclusive character positions in the displayed source. "
        "Agreement is the modal count out of five. Percentages in the text become decimal rates. "
        "The table gives results at reset. Other slider positions use the same arithmetic.",
    ]
    for doc in payload["docs"]:
        lines += ["", f"## {doc['title']} · {doc['source']}", ""]
        if "id" in doc:
            model, key = doc["model"], doc["id"]
            lines += [f"Inputs: data/synthetic/text/{key}.txt, data/synthetic/gold.jsonl, "
                      f"cache/extract/{model}/{key}.jsonl, cache/verify/{model}/{key}.json "
                      f"and cache/risk/{model}.parquet.", ""]
        elif doc["title"] == "Figure 1 confirmation":
            lines += ["Illustrative switch points: fixed rate is accepted at λ ≥ 31. Payment frequency "
                      "and both party assignments are accepted at λ ≥ 4. Below 4, document loss is 0.", ""]
        lines += ["| Field | Samples | Agree | Span | Normalised | Gold | p̂ | c | p̂ × c |",
                  "|---|---|---:|---|---|---|---:|---:|---:|"]
        errors = []
        reviews = 0
        for f in doc["fields"]:
            cost = f["p"] * f["cost"]
            if cost > payload["registered"] * f["review"]:
                reviews += 1
            elif f["error"]:
                errors.append(f["cost"])
            samples = ", ".join(str(s) if s is not None else "—" for s in f["samples"])
            span = "–".join(map(str, f["span"])) if f["span"] else "—"
            cells = [f["name"], samples, f["agreement"], span, f["value"], f["gold"],
                     f["p"], f["cost"], f"{cost:.10g}"]
            lines.append("| " + " | ".join(str(x).replace("|", " / ") if x is not None else "—"
                                           for x in cells) + " |")
        loss = min(sum(errors), COSTS.B) / COSTS.B
        lines += ["", f"Reviews {reviews} · accepted errors {len(errors)} · total error cost {sum(errors):g} "
                  f"· loss {loss:g}."]
    return "\n".join(lines)


def export(root=ROOT, model="open_weights"):
    extra = []
    for doc in cached(root, model):
        extra.append(dict(doc, title=f"Cached example {len(extra)+1}", focus=doc["fields"][0]["path"]))
        if len(extra) == 3:
            break
    costs = {s: COSTS.severity[s]["likely"] for s in ("critical", "major", "minor")}
    if list(costs.values()) != [100, 10, .2] or COSTS.review != 1 or COSTS.B != 100:
        raise ValueError("Cost configuration differs from the paper")
    payload = dict(costs=costs, review=COSTS.review, budget=COSTS.B, registered=REGISTERED, alpha=.05, k=K,
                   presets=[dict(title=t, path=p) for t, p in zip(CASES, FOCUS)],
                   docs=[illustrative(True), illustrative(False)] + extra)
    data = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False)
    inventory = numbers(payload)
    if BLOCK.search(data) or BLOCK.search(inventory):
        raise ValueError("Anonymous export check failed")
    for folder, name, content in [("data", "docs.json", data),
                                  ("assets", "docs.js", "const DATA = " + data + ";"),
                                  ("", "NUMBERS.md", inventory)]:
        directory = root / "demo" / folder
        directory.mkdir(parents=True, exist_ok=True)
        (directory / name).write_text(content + "\n", encoding="utf-8")
    print(f"{len(extra)} cached synthetic, 2 illustrative")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=["open_weights", "frontier"], default="open_weights")
    export(model=parser.parse_args().model)
