"""Read-only frontend search: literal matching and original UTF-16 offsets."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

SCRIPT = Path(__file__).parents[1] / "src/trustswap/annotate/static/document-search.js"


@pytest.mark.parametrize("text,query,quotes", [
    ("Trade Date; TRADE DATE; trade date", " trade date ", ["Trade Date", "TRADE DATE", "trade date"]),
    ("Trade  \n\t Date", "TRADE \n DATE", ["Trade  \n\t Date"]),
    ("📄 before 😀 Fixed Rate after", "fixed rate", ["Fixed Rate"]),
    ("Rate [.*] and rate [.*]", "[.*]", ["[.*]", "[.*]"]),
    ("Business Day", "", []), ("Business Day", " \n\t ", []),
    ("Business Day", "unmatched", []),
    ("<script>alert(1)</script>", "<script>", ["<script>"]),
])
def test_search_uses_literal_original_spans(text, query, quotes):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is needed for offline frontend tests")
    program = """
const {searchIndex, findMatches} = require(process.argv[1]);
const {text, query} = JSON.parse(process.argv[2]);
const matches = findMatches(searchIndex(text), query);
console.log(JSON.stringify({quotes: matches.map(([start,end]) => text.slice(start,end)), matches, text}));
"""
    result = subprocess.run([node, "-e", program, str(SCRIPT), json.dumps({"text": text, "query": query})],
                            capture_output=True, text=True, check=True)
    actual = json.loads(result.stdout)
    assert actual["quotes"] == quotes
    assert actual["text"] == text
    for start, end in actual["matches"]:
        # JS uses UTF-16 units; Python offsets are deliberately not substituted.
        original = text.encode("utf-16-le")[start * 2:end * 2].decode("utf-16-le")
        assert original in quotes
