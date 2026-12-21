"""Registered real evaluation. Run via scripts/run_real.sh from a tagged checkout."""
from collections import defaultdict
from contextlib import closing
from itertools import chain
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

import joblib
import pandas as pd

from scripts import hypotheses
from scripts.full_extraction import verify_record, write_json
from trustswap.annotate import adjudicate, labels
from trustswap.common.agreement import cohen_kappa
from trustswap.common.cache import Cache
from trustswap.common.hashing import sha256_bytes
from trustswap.common.records import GoldRecord
from trustswap.decide.crc import calibrate_lambda, doc_loss_matrix
from trustswap.decide.policy import evaluate_lambda, lambda_grid, load_costs
from trustswap.extract.clients import OpenAICompatClient, load_models
from trustswap.extract.prompt import prompt_sha
from trustswap.extract.run import extract_document
from trustswap.score.features import build_table
from trustswap.verify.evaluate import verifier_hash

DATA = Path("data/real")
CACHE = Path("cache")
EVAL_CACHE = CACHE / "real_test"
RESULTS = Path("results")
REGISTRATION = Path("prereg/hypotheses.yaml")
EXCLUSIONS = (r".*a2093388zex-10_52", r"1000045_.*d548141dex1015")


def check_freeze():
    for tag, paths in (
        ("prereg-v1", ["prereg", "configs/costs.yaml", "configs/models.yaml",
                       "src/trustswap/extract/prompts", "src/trustswap/extract/prompt.py",
                       "src/trustswap/score", "src/trustswap/decide", "src/trustswap/eval",
                       "scripts/hypotheses.py"]),
        ("verifier-v1.0", ["src/trustswap/verify", "src/trustswap/ref/conventions.yaml"]),
    ):
        if subprocess.run(["git", "diff", "--exit-code", "--stat", f"refs/tags/{tag}", "--", *paths]).returncode:
            raise ValueError(f"Missing tag or changed frozen files relative to {tag}")
    status, registered = hypotheses.registration(REGISTRATION)
    if status != "frozen":
        raise ValueError("Step 19 registration is not frozen")
    if prompt_sha() != json.loads(Path("prereg/prompt-freeze.json").read_text())["prompt_sha256"]:
        raise ValueError("Prompt v1 hash mismatch")
    if verifier_hash() != json.loads(Path("prereg/verifier-v1.0.json").read_text())["verifier_hash"]:
        raise ValueError("Verifier hash mismatch")
    return registered["H3"][1]


def select_ids(ids):
    unique = set(ids)
    if len(unique) != len(ids):
        raise ValueError("Duplicate gold document ID")
    for pattern in EXCLUSIONS:
        matches = [doc for doc in unique if re.fullmatch(pattern, doc)]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one exclusion matching {pattern}, found {len(matches)}")
        unique.remove(matches[0])
    if len(unique) != 123:
        raise ValueError(f"Expected 123 documents after exclusions, got {len(unique)}")
    return unique


def agreement(pairs):
    if len(pairs) != 43:
        raise ValueError(f"Expected 43 independent annotation pairs, got {len(pairs)}")
    fields = defaultdict(list)
    for left, right in pairs:
        for path in sorted(left.keys() & right.keys()):
            fields[path].append((labels.identity(path, left[path]), labels.identity(path, right[path])))
    if not fields:
        raise ValueError("No paired fields for kappa")
    lines = ["# Cohen’s kappa", "", "43 double-annotated documents. Shared fields only. "
             "Joint categories use status and normalized value, ignoring spans.", "",
             "| Field | Pairs | Status κ | Joint κ |", "|---|---:|---:|---:|"]
    for path, values in [("Overall", list(chain.from_iterable(fields.values()))), *sorted(fields.items())]:
        a, b = zip(*values)
        scores = [cohen_kappa([v[0] for v in a], [v[0] for v in b]), cohen_kappa(a, b)]
        cells = ["undefined" if k is None else f"{k:.6f}" for k in scores]
        lines.append(f"| {path} | {len(values)} | {' | '.join(cells)} |")
    return "\n".join(lines) + "\n"


def prepare():
    source = DATA / "gold_adjudicated.jsonl"
    rows = [json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip()]
    ids = select_ids([row["doc_id"] for row in rows])
    original = {row["doc_id"]: row for row in rows}
    gold = {doc: GoldRecord.model_validate(original[doc]) for doc in sorted(ids)}
    db_path = Path(os.getenv("ANNOTATION_DB", "annotation.db")).resolve()
    if not db_path.is_file():
        raise FileNotFoundError(f"Set ANNOTATION_DB to the adjudication database, missing {db_path}")
    docs, pairs = {}, []
    with closing(sqlite3.connect(db_path.as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        for row in db.execute("SELECT doc, overlap, text, raw_hash FROM cohort JOIN documents ON doc=id"):
            doc = row["doc"]
            if doc not in original:
                raise ValueError(f"Unexpected annotation document {doc}")
            if doc not in ids:
                continue
            text = row["text"]
            if (original[doc]["sha256"] != row["raw_hash"] or
                    original[doc]["text_sha256"] != sha256_bytes(text.encode())):
                raise ValueError(f"Annotation source mismatch for {doc}")
            if row["overlap"]:
                work = [adjudicate.finalized(db, doc, role) for role in ("A1", "A2")]
                if not all(work):
                    raise ValueError(f"Missing finalized annotations for {doc}")
                pairs.append([labels.typed_fields(w["data"]["form"]["fields"]) for w in work])
            if gold[doc].collection != "real":
                raise ValueError(f"Invalid real gold document {doc}")
            path = EVAL_CACHE / "text" / f"{doc}.txt"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode())
            docs[doc] = dict(doc_id=doc, collection="real", split="real_test", _text_path=path)
    if docs.keys() != ids:
        raise ValueError("Annotation database does not cover all 123 real_test documents")
    kappa = agreement(pairs)
    # GoldRecord forbids split. Split belongs to document metadata and every scored row.
    target = DATA / "gold.jsonl"
    tmp = target.with_suffix(".jsonl.tmp")
    tmp.write_text("".join(json.dumps(original[d]) + "\n" for d in gold), encoding="utf-8")
    tmp.replace(target)
    return docs, gold, kappa


def calibrate(risk, costs, alpha):
    syn = risk.loc[risk.collection.eq("synthetic") & risk.split.eq("syn_test")]
    if (syn.empty or syn.duplicated(["doc_id", "field"]).any() or
            not syn.p_full_logistic.between(0, 1).all() or not syn.e.isin([0, 1]).all()):
        raise ValueError("Missing or invalid synthetic syn_test risk rows for CRC")
    grid = lambda_grid()
    ids, losses = doc_loss_matrix(syn, "p_full_logistic", costs, "field", grid)
    lam, certified = calibrate_lambda(losses, grid, alpha)
    return {"calibration_split": "syn_test", "calibration_n": len(ids), "alpha": alpha,
            "lambda": lam, "certified": bool(certified)}


def prerequisites(model, costs, alpha, docs):
    train, tables, _, _ = hypotheses.load_tables(CACHE, model, status="frozen")
    if train.empty or any(table.empty for table in tables.values()):
        raise ValueError(f"{model} requires Step 13–14 train, syn_test and adv_test caches")
    if any(table.doc_id.isin(docs).any() for table in (train, *tables.values())):
        raise ValueError(f"{model} real_test document ID overlaps another split")
    risk = pd.read_parquet(CACHE / "risk" / f"{model}.parquet",
                           filters=[("collection", "==", "synthetic"), ("split", "==", "syn_test")])
    labels_by_key = tables["syn_test"].set_index(hypotheses.KEYS)["e"]
    if not risk.set_index(hypotheses.KEYS)["e"].eq(labels_by_key).all():
        raise ValueError(f"{model} syn_test risk labels differ from the feature cache")
    calibration = calibrate(risk, costs, alpha)
    predictors = {}
    for column in hypotheses.P_COLS:
        path = RESULTS / "models" / model / f"{column[2:]}.joblib"
        predictors[column] = joblib.load(path)
        if predictors[column].name != column[2:]:
            raise ValueError(f"Unexpected risk model in {path}")
    return calibration, predictors


def extract(model, spec, docs):
    client = OpenAICompatClient(spec)
    raw = Cache(CACHE / "raw" / model)
    records = {}
    for i, (doc, meta) in enumerate(sorted(docs.items()), 1):
        print(f"{model} {i}/{len(docs)} {doc}", flush=True)
        text = meta["_text_path"].read_bytes().decode()
        samples = extract_document(doc, text, client, model_id=spec.model_id, cache=raw,
                                   out_dir=CACHE / "extract" / model, k_samples=5, retry_max_tokens=16384,
                                   split=meta["split"], registered_run=True)
        if [s["k"] for s in samples] != list(range(5)):
            raise ValueError(f"{model} {doc} requires K=5")
        for sample in samples:
            if not sample["schema_valid"] or sample["finish_reason"] == "length":
                raise ValueError(f"{model} {doc} invalid extraction k={sample['k']}, see cache/extract/{model}")
        records[doc] = samples
    return records


def score(model, docs, gold, records, predictors, costs, calibration):
    directory = CACHE / "verify" / model
    for doc, samples in records[model].items():
        result = verify_record(samples[0], docs[doc]["_text_path"].read_bytes().decode())
        if "trade_error" in result:
            raise ValueError(f"{model} {doc} verifier trade error: {result['trade_error']}")
        write_json(directory / f"{doc}.json", result)
    other = next((values for name, values in records.items() if name != model), None)
    features = build_table(docs, gold, records[model], directory, other)
    if set(features.doc_id) != set(gold) or features.isna().any().any():
        raise ValueError(f"{model} incomplete real_test features")
    risk = features[[*hypotheses.KEYS, "model", "defect", "is_control", "e"]].copy()
    for column, predictor in predictors.items():
        risk[column] = predictor.predict(features)
        if not risk[column].between(0, 1).all():
            raise ValueError(f"{model} invalid {column} probabilities")
    metrics = evaluate_lambda(risk, "p_full_logistic", calibration["lambda"], costs, mode="field")
    if metrics["n_docs"] != 123:
        raise ValueError(f"{model} expected 123 scored documents")
    for folder, table in (("features", features), ("risk", risk)):
        # Give Step 22 a combined view without rewriting training or calibration artifacts.
        path = EVAL_CACHE / folder / f"{model}.parquet"
        path.parent.mkdir(parents=True, exist_ok=True)
        existing = pd.read_parquet(CACHE / folder / path.name)
        keep = existing.loc[existing.split.ne("real_test")]
        if keep.doc_id.isin(gold).any():
            raise ValueError(f"Real test document ID overlaps another split in {path}")
        tmp = path.with_suffix(".tmp")
        pd.concat([keep, table], ignore_index=True).to_parquet(tmp, index=False)
        tmp.replace(path)
    return {**calibration, **metrics}


def step22(model):
    subprocess.run([sys.executable, "scripts/hypotheses.py", "--include-real", "--model", model,
                    "--cache", str(EVAL_CACHE), "--results", str(RESULTS), "--data", "data"], check=True)
    report = (RESULTS / "hypotheses.md").read_text(encoding="utf-8")
    headings = re.findall(r"^## (H[1-5]) — .*?\n\n\*\*Verdict: (.*?)\.\*\*", report, re.M)
    if [key for key, _ in headings] != list(hypotheses.WORDING):
        raise ValueError(f"Missing H1–H5 verdicts for {model}")
    (RESULTS / f"hypotheses_{model}.md").write_text(report, encoding="utf-8")
    return dict(headings)


def summary(models, verdicts):
    lines = ["# Real evaluation", "",
             "The [OSF pre-registration](https://osf.io/43bna/overview) of 21 Dec 2026 replaced "
             "the original real_cal design with synthetic calibration. Each model uses its own "
             "syn_test field CRC threshold unchanged on real_test (K=5, full logistic).", "",
             "| Model | Calibration n | α | λ | Certified | Real n | Mean automated document loss | Field automation |",
             "|---|---:|---:|---:|---|---:|---:|---:|"]
    for model, result in models.items():
        f = result["field"]
        lines.append(f"| {model} | {f['calibration_n']} | {f['alpha']} | {f['lambda']!r} | {f['certified']} "
                     f"| {f['n_docs']} | {f['mean_doc_loss']!r} | {f['automated']:.2%} |")
    lines += ["", "## Step 22 verdicts", "", "| Model | H1 | H2 | H3 | H4 | H5 |", "|---|---|---|---|---|---|"]
    for model, results in verdicts.items():
        lines.append(f"| [{model}](hypotheses_{model}.md) | " + " | ".join(results.values()) + " |")
    return "\n".join(lines) + "\n\n[Inter-annotator agreement](kappa.md)\n"


def main():
    alpha = check_freeze()
    docs, gold, kappa = prepare()
    costs = load_costs()
    specs = load_models()
    models = ["frontier"]
    if os.getenv("OPEN_WEIGHTS_BASE_URL"):
        models.append("open_weights")
    # Step 22 also reads adversarial k=0 extractions and verifier records for H4.
    for folder in ("extract", "verify"):
        link = EVAL_CACHE / folder
        if not link.is_symlink():
            link.symlink_to(Path("..") / folder, target_is_directory=True)
        if link.resolve() != (CACHE / folder).resolve():
            raise ValueError(f"Unexpected cache link {link}")
    inputs = {}
    for model in models:
        specs[model].check_pinned()
        inputs[model] = prerequisites(model, costs, alpha, docs)
    records = {model: extract(model, specs[model], docs) for model in models}
    evaluation = {}
    for model in models:
        calibration, predictors = inputs[model]
        evaluation[model] = {"field": score(model, docs, gold, records, predictors, costs, calibration)}
    write_json(RESULTS / "real_eval.json", {"models": evaluation})
    verdicts = {model: step22(model) for model in models}
    (RESULTS / "kappa.md").write_text(kappa, encoding="utf-8")
    (RESULTS / "real_summary.md").write_text(summary(evaluation, verdicts), encoding="utf-8")
    print("Wrote results/real_summary.md")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        sys.exit(f"run_real failed ({type(error).__name__}): {error}")
