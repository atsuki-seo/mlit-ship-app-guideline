#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ledger_records import CLAUSES, LEDGER_META
from pdf_pages import GUIDELINE_SHA256, all_pages, pdf_sha256, quote_on_pdf_page

OUT_JSON = ROOT / "citations" / "clauses.json"
OUT_MD = ROOT / "citations" / "clauses.md"

STRENGTHS = ("すること", "望ましい", "参考", "妨げない")
TARGETS = ("アプリ", "サーバー", "運用者")
STATUSES = ("covered", "partial", "unspecified", "informative")


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def validate(pages: dict[int, str]) -> None:
    if pdf_sha256() != GUIDELINE_SHA256:
        fail("PDF hash mismatch")
    seen: set[str] = set()
    for row in CLAUSES:
        cid = row["id"]
        if cid in seen:
            fail("duplicate clause id: " + cid)
        seen.add(cid)
        if row["strength"] not in STRENGTHS:
            fail(cid + " has unknown strength")
        if not row["targets"] or any(t not in TARGETS for t in row["targets"]):
            fail(cid + " has unknown target")
        if row["spec_status"] not in STATUSES:
            fail(cid + " has unknown spec_status")
        pdf_page = row["pdf_page"]
        if pdf_page not in pages:
            fail(cid + " pdf_page out of range")
        if not quote_on_pdf_page(row["text"], pdf_page):
            fail(cid + " text not found on PDF page " + str(pdf_page) + ": " + row["text"])
        if row["printed_page"] != pdf_page - 1:
            fail(cid + " printed_page is not pdf_page-1")


def write_json() -> None:
    payload = {
        **LEDGER_META,
        "sha256": GUIDELINE_SHA256,
        "clause_count": len(CLAUSES),
        "clauses": [
            {
                "id": row["id"],
                "printed_page": row["printed_page"],
                "pdf_page": row["pdf_page"],
                "section": row["section"],
                "function": row["function"],
                "text": row["text"],
                "strength": row["strength"],
                "targets": row["targets"],
            }
            for row in CLAUSES
        ],
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def write_md() -> None:
    lines = [
        "# ガイドライン条項台帳",
        "",
        "このファイルは引用の索引である。解釈と要求は仕様側にある。",
        "正本は加工していない `citations/mlit-guideline.pdf` である。",
        "各行の本文は、その PDF の頁から抜き出した文である。抜き出したことは編集である。",
        "",
        "| ID | 頁 | 強さ | 対象 | 本文 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in CLAUSES:
        text = row["text"].replace("|", "\\|")
        targets = "、".join(row["targets"])
        lines.append(
            f"| `{row['id']}` | {row['printed_page']} | {row['strength']} | {targets} | {text} |"
        )
    lines.append("")
    OUT_MD.write_text("\n".join(lines))


def main() -> None:
    pages = all_pages()
    validate(pages)
    write_json()
    write_md()
    print("LEDGER_OK", len(CLAUSES))


if __name__ == "__main__":
    main()
