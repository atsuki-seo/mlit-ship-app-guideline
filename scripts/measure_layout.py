#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
INTERPRETATION = ("解釈:", "この仕様の要求", "この仕様では", "参照実装は")
JOB_TARGETS = {
    "read_proximity_profile": "spec/proximity-warning.md",
    "read_hazard_profile": "spec/hazard-area-warning.md",
    "lookup_clause_index": "citations/clauses.md",
    "lookup_profile_quotes": "citations/guideline.md",
    "lookup_bundled_pdf": "citations/mlit-guideline.pdf",
    "see_unspecified": "spec/trace.md",
    "see_trace_json": "spec/trace.json",
    "verify_script": "scripts/verify.sh",
    "verify_tests": "tests/test_conformance.py",
    "verify_hazard_tests": "tests/test_hazard_scenarios.py",
}


def md_links(path: Path) -> list[str]:
    if not path.is_file() or path.suffix != ".md":
        return []
    found = []
    for match in LINK.finditer(path.read_text()):
        href = match.group(1).split("#", 1)[0]
        if href and not href.startswith("http"):
            found.append(href)
    return found


def hops_to(root: Path, start: str, target: str) -> int | None:
    queue = [(start, 0)]
    seen = {start}
    wanted = str((root / target).resolve())
    while queue:
        rel, dist = queue.pop(0)
        path = root / rel
        if path.is_file() and str(path.resolve()) == wanted:
            return dist
        if not path.is_file():
            continue
        for href in md_links(path):
            dest = (path.parent / href).resolve()
            try:
                nxt = str(dest.relative_to(root.resolve()))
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


def readme_shape(root: Path) -> dict:
    text = (root / "README.md").read_text()
    headings = [line for line in text.splitlines() if line.startswith("#")]
    return {
        "readme_lines": len(text.splitlines()),
        "readme_headings": len(headings),
        "readme_md_links": len(LINK.findall(text)),
    }


def measure(root: Path, verify: bool) -> dict:
    jobs = {name: hops_to(root, "README.md", target) for name, target in JOB_TARGETS.items()}
    result = {
        "hops_specified": jobs["read_proximity_profile"],
        "hops_unspecified": jobs["see_unspecified"],
        "jobs": jobs,
        "unreachable": [name for name, hops in jobs.items() if hops is None],
        "citation_mix": citation_mix(root),
        "unspecified_count": unspecified_count(root),
        "check_repo": run_check(root),
        **readme_shape(root),
    }
    if verify:
        result["verify"] = run_verify(root)
    return result


def main() -> None:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    verify = "--verify" in sys.argv
    print(json.dumps(measure(root, verify), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
