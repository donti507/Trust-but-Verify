#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if (( $# )); then
    cat <<'HELP'
Usage: scripts/run_real.sh

This sends public EDGAR text to the pinned frontier model (up to 615
uncached calls). Set FRONTIER_API_KEY and the provider's FRONTIER_BASE_URL.
Set OPEN_WEIGHTS_BASE_URL and OPEN_WEIGHTS_API_KEY to run that model second.

Use a checkout with both Git tags, the annotation extra, the Step 12–14
caches and trusted fitted models in results/models/<model>/. Provide
data/real/gold_adjudicated.jsonl and the adjudication database at
ANNOTATION_DB (default annotation.db). The database is opened read-only.

Rerun the same command to resume from cache/raw. The runner replaces
data/real/gold.jsonl, writes combined tables under cache/real_test/ and
writes reports under results/. See results/real_summary.md.
HELP
    if [[ $# == 1 && ( $1 == --help || $1 == -h ) ]]; then exit 0; fi
    exit 2
fi
export PYTHONPATH="$PWD/src${PYTHONPATH:+:$PYTHONPATH}"
exec python -m scripts.run_real
