"""Extract one document K times through the cache and write extraction records (Step 10).

Record file: cache/extract/<model_key>/<doc_id>.jsonl, one line per sample k:
{"doc_id", "model", "prompt_version", "k", "temperature", "schema_valid", "errors",
 "structure", "fields": {path: {"value", "span", "verbal_conf", "mean_logprob", ...}},
 "finish_reason", "input_tokens", "output_tokens", "latency_s", "cache_key"}

k = 0 runs at temperature 0; k >= 1 at the sampling temperature. Raw completions
are cached by call_key(model_id, prompt_version, prompt, {temperature, k, seed}),
so re-running never calls the model again (rule 5).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol

from trustswap.common.cache import Cache
from trustswap.common.hashing import call_key
from trustswap.extract.clients import Completion
from trustswap.extract.parse import parse_completion
from trustswap.extract.prompt import PROMPT_VERSION, build_messages

BLOCKED_SPLITS = {"real_test"}  # rule 1: never before Step 19 pre-registration


class Client(Protocol):
    params: dict

    def complete(self, messages: list[dict], *, temperature: float, seed: int) -> Completion: ...


def temperature_for(k: int, sampling_temperature: float = 0.7) -> float:
    return 0.0 if k == 0 else sampling_temperature


def extract_document(doc_id: str, text: str, client: Client, *, model_id: str, cache: Cache,
                     out_dir: Path, k_samples: int = 1, sampling_temperature: float = 0.7,
                     prompt_version: str = PROMPT_VERSION, split: str | None = None,
                     retry_max_tokens: int | None = None, registered_run: bool = False) -> list[dict]:
    """K records for one document. A call cut off by the output limit (finish_reason
    "length", e.g. long model reasoning) is retried once with ``retry_max_tokens``;
    the retry has its own cache key, so the first attempt stays cached too."""
    if split == "real_test" and registered_run:
        import yaml

        registration = Path(__file__).resolve().parents[3] / "prereg/hypotheses.yaml"
        if yaml.safe_load(registration.read_text(encoding="utf-8")).get("status") != "frozen":
            raise PermissionError("Registered extraction requires frozen pre-registration")
    elif split in BLOCKED_SPLITS:
        raise PermissionError(f"{doc_id}: split {split} is locked until pre-registration (Step 19)")
    messages = build_messages(text, prompt_version)
    prompt = json.dumps(messages, ensure_ascii=False)
    records = []
    for k in range(k_samples):
        temperature = temperature_for(k, sampling_temperature)
        params = {**client.params, "temperature": temperature, "k": k, "seed": k}
        key = call_key(model_id, prompt_version, prompt, params)
        cached = cache.has(key)
        raw = cache.get_or_compute(key, lambda: client.complete(messages, temperature=temperature, seed=k).to_cache())
        completion = Completion.from_cache(raw)
        fresh = 0 if cached else (completion.input_tokens or 0) + (completion.output_tokens or 0)
        spent_in, spent_out = completion.input_tokens or 0, completion.output_tokens or 0
        retried = False
        for budget in ((retry_max_tokens, 2 * retry_max_tokens) if retry_max_tokens else ()):
            if completion.finish_reason != "length":
                break  # second, doubled budget only when the first retry is cut off too
            retry_key = call_key(model_id, prompt_version, prompt, {**params, "max_tokens": budget})
            retry_cached = cache.has(retry_key)
            raw = cache.get_or_compute(retry_key, lambda budget=budget: client.complete(
                messages, temperature=temperature, seed=k, max_tokens=budget).to_cache())
            completion = Completion.from_cache(raw)
            fresh += 0 if retry_cached else (completion.input_tokens or 0) + (completion.output_tokens or 0)
            spent_in += completion.input_tokens or 0
            spent_out += completion.output_tokens or 0
            key, cached, retried = retry_key, cached and retry_cached, True
        parsed = parse_completion(completion.text, text, completion.tokens)
        records.append({
            "doc_id": doc_id, "model": model_id, "prompt_version": prompt_version, "k": k,
            "temperature": temperature, "schema_valid": parsed.schema_valid, "errors": parsed.errors,
            "structure": parsed.structure, "fields": parsed.fields,
            "finish_reason": completion.finish_reason, "input_tokens": spent_in,
            "output_tokens": spent_out, "latency_s": completion.latency_s, "cache_key": key, "cached": cached,
            "retried_after_length": retried, "fresh_tokens": fresh,
        })
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{doc_id}.jsonl"
    tmp = path.with_suffix(".tmp")
    tmp.write_text("".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in records),
                   encoding="utf-8")
    tmp.replace(path)
    return records
