#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from pdf_pages import GUIDELINE_SHA256, pdf_sha256, quote_on_pdf_page

STRENGTHS = {"すること", "望ましい", "参考", "妨げない"}
TARGETS = {"アプリ", "サーバー", "運用者"}
STATUSES = {"covered", "partial", "unspecified", "informative"}


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    if pdf_sha256() != GUIDELINE_SHA256:
        fail("PDF hash mismatch")
    ledger = json.loads((ROOT / "citations" / "clauses.json").read_text())
    trace = json.loads((ROOT / "spec" / "trace.json").read_text())
    if ledger.get("sha256") != GUIDELINE_SHA256:
        fail("ledger hash does not match PDF")
    ids = []
    pages = set()
    for row in ledger["clauses"]:
        ids.append(row["id"])
        pages.add(row["printed_page"])
        if row["strength"] not in STRENGTHS:
            fail(row["id"] + " strength")
        if not row["targets"] or any(t not in TARGETS for t in row["targets"]):
            fail(row["id"] + " targets")
        if "spec_status" in row:
            fail("citation ledger contains spec_status: " + row["id"])
        if not quote_on_pdf_page(row["text"], row["pdf_page"]):
            fail(row["id"] + " quote missing from PDF page")
        if "解釈" in row["text"] or "この仕様" in row["text"]:
            fail(row["id"] + " quote contains interpretation")
    if len(ids) != len(set(ids)):
        fail("duplicate ledger ids")
    if set(range(0, 29)) - pages:
        fail("ledger missing printed pages: " + ",".join(str(p) for p in sorted(set(range(0, 29)) - pages)))

    reverse = {row["clause_id"]: row for row in trace["reverse"]}
    if set(reverse) != set(ids):
        fail("reverse trace does not cover every ledger id")
    for row in trace["reverse"]:
        if row["spec_status"] not in STATUSES:
            fail(row["clause_id"] + " reverse status")
    forward_ids = {row["clause_id"] for row in trace["forward"]}
    for row in trace["reverse"]:
        covered = row["spec_status"] in {"covered", "partial"}
        if covered and row["clause_id"] not in forward_ids:
            fail("covered clause missing forward trace: " + row["clause_id"])
        if not covered and row["clause_id"] in forward_ids:
            fail("non-covered clause has forward trace: " + row["clause_id"])
        if row["spec_status"] == "unspecified" and row["profiles"]:
            fail("unspecified clause names a profile: " + row["clause_id"])

    citations = (ROOT / "citations" / "guideline.md").read_text()
    if "解釈:" in citations or "この仕様の要求" in citations:
        fail("citations file contains interpretation")
    print("LEDGER_CHECK_OK", len(ids), "unspecified", trace["unspecified_count"])


if __name__ == "__main__":
    main()
