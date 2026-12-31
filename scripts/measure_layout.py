#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
INTERPRETATION = ("解釈:", "この仕様の要求", "この仕様では", "参照実装は")


def md_links(path: Path) -> list[str]:
    if not path.is_file() or path.suffix != ".md":
        return []
    found = []
    for match in LINK.finditer(path.read_text()):
        href = match.group(1).split("#", 1)[0]
        if href and not href.startswith("http"):
            found.append(href)
    return found


def hops(root: Path, start: str, predicate) -> int | None:
    queue = [(start, 0)]
    seen = {start}
    while queue:
        rel, dist = queue.pop(0)
        path = root / rel
        if path.is_file() and predicate(path):
            return dist
        if not path.is_file():
            continue
        for href in md_links(path):
            target = (path.parent / href).resolve()
            try:
                nxt = str(target.relative_to(root.resolve()))
            except ValueError:
                continue
            if nxt not in seen:
                seen.add(nxt)
                queue.append((nxt, dist + 1))
    return None


def citation_mix(root: Path) -> int:
    citations = root / "citations"
    count = 0
    if not citations.is_dir():
        return 0
    for path in citations.rglob("*"):
        if path.suffix not in {".md", ".json"}:
            continue
        text = path.read_text()
        count += sum(text.count(marker) for marker in INTERPRETATION)
    return count


def unspecified_count(root: Path) -> int | None:
    trace = root / "spec" / "trace.json"
    if trace.is_file():
        return json.loads(trace.read_text()).get("unspecified_count")
    ledger = root / "citations" / "clauses.json"
    if ledger.is_file():
        data = json.loads(ledger.read_text())
        if data["clauses"] and "spec_status" in data["clauses"][0]:
            return sum(1 for row in data["clauses"] if row["spec_status"] == "unspecified")
    return None


def python_bin(root: Path) -> str:
    venv = root / ".venv" / "bin" / "python"
    if venv.exists():
        return str(venv)
    return sys.executable


def run_check(root: Path) -> str:
    script = root / "scripts" / "check_repo.py"
    if not script.is_file():
        return "missing"
    proc = subprocess.run([python_bin(root), str(script)], cwd=root, capture_output=True, text=True)
    if proc.returncode == 0 and "CHECK_REPO_OK" in proc.stdout:
        return "pass"
    err = (proc.stderr or proc.stdout).strip().splitlines()
    return "fail:" + (err[-1] if err else str(proc.returncode))


def run_verify(root: Path) -> str:
    script = root / "scripts" / "verify.sh"
    env = dict(**{k: v for k, v in __import__("os").environ.items()})
    proc = subprocess.run(["bash", str(script)], cwd=root, capture_output=True, text=True, env=env)
    if proc.returncode == 0 and "VERIFY_OK" in proc.stdout:
        return "pass"
    return "fail"


def measure(root: Path, verify: bool) -> dict:
    specified = hops(
        root,
        "README.md",
        lambda p: p.name.endswith((".md", ".json"))
        and "500" in p.read_text()
        and ("prox-1a-warn-500" in p.read_text() or "①A" in p.read_text() or "WARN_M" in p.read_text()),
    )
    unspecified = hops(
        root,
        "README.md",
        lambda p: p.suffix in {".md", ".json"}
        and (
            ("haz-1-warn-500" in p.read_text() and "unspecified" in p.read_text())
            or ("未仕様" in p.read_text() and "危険海域" in p.read_text())
        ),
    )
    result = {
        "hops_specified": specified,
        "hops_unspecified": unspecified,
        "citation_mix": citation_mix(root),
        "unspecified_count": unspecified_count(root),
        "check_repo": run_check(root),
    }
    if verify:
        result["verify"] = run_verify(root)
    return result


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    verify = "--verify" in sys.argv
    print(json.dumps(measure(root, verify), ensure_ascii=False))


if __name__ == "__main__":
    main()
