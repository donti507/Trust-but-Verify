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
RATE, ADDRESS, FREQ = "fixed_leg.fixed_rate", "notice_address", "fixed_leg.payment_frequency"
PAYER, RECEIVER, AMOUNT = "fixed_leg.payer", "fixed_leg.receiver", "fixed_leg.notional_amount"
CASES = ["Fixed rate", "Notice address", "Payment frequency", "Swapped parties", "Missing evidence"]
FOCUS = [RATE, ADDRESS, FREQ, PAYER, AMOUNT]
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


def illustrative(index):
    """Small hand-authored examples. Only the normaliser and cost lookups run here."""
    swap = index == 3
    rate = ["4.25%", "3.50%", "4.00%", "3.75%", "4.50%"][index]
    frequency = "each month" if index == 2 else "Quarterly"
    address = "1 Example Street"
    text = ("Trade parties\nParty A: Alpha Bank\nParty B: Beta Corp\n\n"
            "Fixed leg\nPayer: Alpha Bank\nReceiver: Beta Corp\n"
            f"Notional (USD): 10,000,000\nFixed rate: {rate}\nPayment frequency: {frequency}\n"
            "Day count: 30/360\n")
    if index == 0:
        text += "Fixed amount: USD 106,250\nIndicative rate: 5.25%\n"
    text += f"\nNotices\nNotice address: {address}"
    rows = [
        (RATE, "5.25%" if index == 0 else rate, rate, .32 if index == 0 else .024),
        (AMOUNT, "10,000,000", "10,000,000", .17 if index == 4 else .012),
        (PAYER, "Beta Corp" if swap else "Alpha Bank", "Alpha Bank", .047),
        (RECEIVER, "Alpha Bank" if swap else "Beta Corp", "Beta Corp", .036),
        (FREQ, frequency, "Monthly" if index == 2 else frequency, .98 if index == 2 else .06),
        (ADDRESS, "1 Example St." if index == 1 else address, address, .99 if index == 1 else .08),
    ]
    fields = []
    for path, raw, truth, p in rows:
        samples = [raw] * K
        start = text.rfind(raw)
        span = None if start < 0 or (index == 4 and path == AMOUNT) else [start, start + len(raw)]
        reason = None
        try:
            value = normalise_value(path, raw)
        except ValueError as exc:
            value, reason = None, str(exc)
        gold = normalise_value(path, truth)
        checks = {"V1": ("PASS", "Valid field type and format."),
                  "V2": ("PASS", "Value matches the cited text.") if span else ("UNDET", "No evidence span cited.")}
        if path in (AMOUNT, RATE):
            checks["V5"] = ("UNDET", "No fixed amount stated in the text.")
        if path == PAYER:
            checks["V6"] = ("PASS", "Payer is the other leg’s receiver.")
        if index == 0 and path in (RATE, AMOUNT):
            checks["V5"] = ("HARD", RULE_TEXT["V5"] + " USD 106,250 vs 131,250.")
            if path == RATE:
                samples[-2:] = [rate, rate]
        if index == 1 and path == ADDRESS:
            span = None
            checks["V2"] = ("UNDET", "No evidence span cited.")
            samples[-1] = truth
        if reason:
            checks = {"V1": ("HARD", RULE_TEXT["V1"]), "V2": ("UNDET", "No value to ground.")}
        if swap and path in (PAYER, RECEIVER):
            # Figure 1 illustrates a trade-wide pass, including date and schedule checks.
            checks = {key: ("PASS", detail) for key, detail in zip(RULES, [
                "Both parties are present.", "Both names occur in the text.", "Dates remain in order.",
                "Schedule is unchanged.", "Amounts are unchanged.", "Both legs still mirror each other.",
                "Market conventions are unchanged."])}
        verdicts = {k: dict(verdict=v, detail=d) for k, (v, d) in checks.items()}
        fields.append(entry(path, samples, value, span, reason, samples.count(raw), verdicts, p, gold,
                            canonical(path, value) != canonical(path, gold)))
    return dict(title=CASES[index], focus=FOCUS[index], source="Illustrative", text=text, fields=fields)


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


def matches(doc, index):
    terms = {f["path"]: f for f in doc["fields"]}
    f = terms.get(FOCUS[index])
    if not f:
        return False
    accepted = f["p"] * f["cost"] <= REGISTERED * f["review"]
    if index == 0:
        return not accepted and f["checks"][4]["status"] == "HARD"
    if index == 1:
        return accepted and f["samples"][0] is not None
    if index == 2:
        return f["error"] and f["rejection"] and f["samples"][0] == "each month"
    if index == 3:
        other = terms.get(RECEIVER)
        return (accepted and f["error"] and other and other["value"] == f["gold"]
                and f["value"] == other["gold"] and all(c["status"] == "PASS" for c in f["checks"]))
    return not f["span"] and f["value"] is not None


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
        else:
            lines += ["Illustrative confirmation quantities include the USD 10,000,000 notional, "
                      "30/360 day count and the street number 1. Quarterly normalises to 3M, monthly to 1M.", ""]
            if doc["focus"] == RATE:
                lines += ["Illustrative quarterly accruals are 10,000,000 × 4.25% / 4 = 106,250 "
                          "and 10,000,000 × 5.25% / 4 = 131,250.", ""]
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
    docs, extra = {}, []
    for doc in cached(root, model):
        case = next((i for i in range(len(CASES)) if i not in docs and matches(doc, i)), None)
        if case is not None:
            docs[case] = dict(doc, title=CASES[case], focus=FOCUS[case])
        elif len(extra) < 3:
            extra.append(dict(doc, title=f"Cached example {len(extra)+1}", focus=doc["fields"][0]["path"]))
        if len(docs) == len(CASES) and len(extra) == 3:
            break
    costs = {s: COSTS.severity[s]["likely"] for s in ("critical", "major", "minor")}
    if list(costs.values()) != [100, 10, .2] or COSTS.review != 1 or COSTS.B != 100:
        raise ValueError("Cost configuration differs from the paper")
    payload = dict(costs=costs, review=COSTS.review, budget=COSTS.B, registered=REGISTERED, alpha=.05, k=K,
                   docs=[docs[i] if i in docs else illustrative(i) for i in range(len(CASES))] + extra)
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
    print(f"{len(docs)+len(extra)} cached synthetic, {len(CASES)-len(docs)} illustrative")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", choices=["open_weights", "frontier"], default="open_weights")
    export(model=parser.parse_args().model)
