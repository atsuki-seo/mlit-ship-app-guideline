#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from ledger_records import CLAUSES
from trace_records import TRACE

OUT_JSON = ROOT / "spec" / "trace.json"
OUT_MD = ROOT / "spec" / "trace.md"

PROFILE_TITLES = {
    "proximity-warning": "他船接近警告",
    "hazard-area-warning": "危険海域警告",
}


def format_test(name: str) -> str:
    if "/" in name:
        return f"[{name}](../{name})"
    return name


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    by_id = {row["id"]: row for row in CLAUSES}
    traced = {row["clause_id"] for row in TRACE}
    for row in TRACE:
        if row["clause_id"] not in by_id:
            fail("trace names unknown clause: " + row["clause_id"])
        status = by_id[row["clause_id"]]["spec_status"]
        if status not in {"covered", "partial"}:
            fail("trace covers a clause that is not covered or partial: " + row["clause_id"])
    for row in CLAUSES:
        if row["spec_status"] in {"covered", "partial"} and row["id"] not in traced:
            fail("covered clause missing from trace: " + row["id"])
        if row["spec_status"] in {"unspecified", "informative"} and row["id"] in traced:
            fail("unspecified or informative clause appears in trace: " + row["id"])

    reverse = []
    for clause in CLAUSES:
        hits = [row for row in TRACE if row["clause_id"] == clause["id"]]
        reverse.append(
            {
                "clause_id": clause["id"],
                "spec_status": clause["spec_status"],
                "profiles": clause["profiles"],
                "trace_rows": len(hits),
            }
        )

    profiles = sorted({row["profile"] for row in TRACE})
    payload = {
        "profiles": profiles,
        "forward": TRACE,
        "reverse": reverse,
        "unspecified_count": sum(1 for row in CLAUSES if row["spec_status"] == "unspecified"),
        "covered_count": sum(1 for row in CLAUSES if row["spec_status"] == "covered"),
        "partial_count": sum(1 for row in CLAUSES if row["spec_status"] == "partial"),
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")

    lines = [
        "# 条項追跡",
        "",
        "この文書は規範 Profile と条項台帳の対応である。引用本文は [条項索引](../citations/clauses.md) にある。",
        "導出要求はガイドラインが数値や手順を書いていない項目である。",
        "",
    ]
    for profile in profiles:
        title = PROFILE_TITLES.get(profile, profile)
        rows = [row for row in TRACE if row["profile"] == profile]
        lines.extend(
            [
                f"## {title}（条項から仕様）",
                "",
                "| 条項 | 種類 | Profile | 仕様の位置 | 要求 | 試験 |",
                "| --- | --- | --- | --- | --- | --- |",
            ]
        )
        for row in rows:
            tests = ", ".join(format_test(name) for name in row["tests"]) if row["tests"] else "なし"
            lines.append(
                f"| `{row['clause_id']}` | {row['kind']} | {row['profile']} | {row['spec_anchor']} | {row['requirement']} | {tests} |"
            )
        lines.append("")

    lines.extend(
        [
            "## 仕様から条項",
            "",
            "| 条項 | 仕様の状態 | Profile |",
            "| --- | --- | --- |",
        ]
    )
    for row in reverse:
        if row["spec_status"] in {"covered", "partial"}:
            profile_list = ", ".join(row["profiles"]) if row["profiles"] else "なし"
            lines.append(f"| `{row['clause_id']}` | {row['spec_status']} | {profile_list} |")
    lines.extend(
        [
            "",
            "## 未仕様",
            "",
            f"未仕様の条項は {payload['unspecified_count']} 件である。",
            "",
            "| 条項 | 仕様の状態 |",
            "| --- | --- |",
        ]
    )
    for row in reverse:
        if row["spec_status"] == "unspecified":
            lines.append(f"| `{row['clause_id']}` | unspecified |")
    lines.append("")
    OUT_MD.write_text("\n".join(lines) + "\n")
    print("TRACE_OK", len(TRACE), "unspecified", payload["unspecified_count"])


if __name__ == "__main__":
    main()
