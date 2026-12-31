#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "README.md",
    "LICENSE",
    "NOTICE",
    "citations/guideline.md",
    "citations/mlit-guideline.pdf",
    "citations/figures/proximity-warning.png",
    "citations/figures/hazard-area-warning.png",
    "citations/figures/navigation-support.png",
    "citations/figures/pre-voyage-info.png",
    "citations/figures/other-info.png",
    "citations/figures/emergency-contact.png",
    "spec/proximity-warning.md",
    "formal/Proximity.tla",
    "formal/wrap.pv",
    "src/proximity_warn/core.py",
    "tests/test_conformance.py",
    "scripts/verify.sh",
    "docs/experiments.md",
    "docs/open-preferences.md",
    "docs/out-of-conformance.md",
]

GUIDELINE_SHA256 = "3a5e9e6964e7a2be33801e0a080dd1b33221ace9386d86850b602dfd755d76bf"

README_HEADINGS = [
    "## Spec",
    "## License",
    "## Attribution",
]
README_FORBIDDEN_HEADINGS = [
    "## Scope",
    "## Quick Start",
]

CLAUSES = ["①A", "③", "④", "⑤", "⑥", "⑦", "⑧A", "⑧B", "蓄積", "秘匿"]
SCENARIOS = [
    "warn_at_500",
    "no_warn_beyond_500",
    "display_1000",
    "display_across_cell",
    "mute_keeps_display",
    "send_period",
    "own_outage",
    "peer_stale",
    "payload_fields",
    "admin_cannot_read",
]
OUT_OF_SCOPE = ["画面", "音", "振動", "本番 Firestore", "判定方法B", "AIS"]
DECIDED = [
    ("公開文の言語", "日本語"),
    ("ライセンスの種類", "CC0"),
    ("ガイドライン本文の引用範囲", "正本 PDF を同梱"),
    ("実際の公開", "公開する"),
]
PUBLIC_BLOCK = ("artifacts/", "states/", "decisions.tsv", ".venv/", ".pytest_cache/")


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def gitignore_patterns() -> list[str]:
    path = ROOT / ".gitignore"
    if not path.is_file():
        fail("missing .gitignore")
    return [line.strip() for line in path.read_text().splitlines() if line.strip() and not line.startswith("#")]


def ignored(rel: str, patterns: list[str]) -> bool:
    for pattern in patterns:
        if pattern.endswith("/"):
            prefix = pattern
            if rel == pattern[:-1] or rel.startswith(prefix):
                return True
        elif pattern.startswith("*"):
            if rel.endswith(pattern[1:]):
                return True
        elif rel == pattern or rel.startswith(pattern + "/"):
            return True
    return False


def public_files(patterns: list[str]) -> list[str]:
    found: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = str(path.relative_to(ROOT))
        if ignored(rel, patterns):
            continue
        found.append(rel)
    return sorted(found)


def main() -> None:
    missing = [name for name in REQUIRED if not (ROOT / name).is_file()]
    if missing:
        fail("missing files: " + ", ".join(missing))

    readme = (ROOT / "README.md").read_text()
    positions = []
    for heading in README_HEADINGS:
        index = readme.find(heading)
        if index < 0:
            fail("README missing heading: " + heading)
        positions.append(index)
    if positions != sorted(positions):
        fail("README headings are out of order")
    for heading in README_FORBIDDEN_HEADINGS:
        if heading in readme:
            fail("README still has heading: " + heading)
    if "Living Standard" not in readme:
        fail("README missing Living Standard")
    if "非公式" not in readme:
        fail("README missing unofficial Living Standard")
    if "加工していない" not in readme:
        fail("README missing unmodified PDF source")
    if "判定方法A" not in readme or "他船接近警告 Profile" not in readme:
        fail("README missing current normative Profile")
    abstract = readme.split("## Spec", 1)[0]
    if "](spec/proximity-warning.md)" not in abstract and 'href="spec/proximity-warning.md"' not in abstract:
        fail("README abstract missing Profile link")
    if "他船接近警告 Profile" not in abstract:
        fail("README abstract missing Profile name")
    spec_section = readme.split("## Spec", 1)[1].split("## License", 1)[0]
    profile_at = spec_section.find("](spec/proximity-warning.md)")
    citations_at = spec_section.find("](citations/")
    docs_at = spec_section.find("](docs/")
    if profile_at < 0 or citations_at < 0 or docs_at < 0:
        fail("README Spec missing Profile, citations, or references")
    if not (profile_at < citations_at < docs_at):
        fail("README Spec does not put the normative Profile before informative citations and references")
    if "scripts/verify.sh" in readme or "FIRESTORE_EMULATOR_HOST" in readme:
        fail("README still has Quick Start how-to")

    spec = (ROOT / "spec/proximity-warning.md").read_text()
    citations = (ROOT / "citations/guideline.md").read_text()
    notice = (ROOT / "NOTICE").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    if "解釈:" in citations or "この仕様の要求" in citations:
        fail("citations file contains interpretation")
    if "他船が少なくとも５００ｍ以内に近づいた場合に警告を発すること。" not in citations:
        fail("citations file missing clause ①A quote")
    if "他船が少なくとも５００ｍ以内に近づいた場合に警告を発すること。" in spec:
        fail("normative spec quotes guideline clause ①A; keep quotes in citations/")
    if "未決" in citations or "公開時の引用範囲は未決" in spec:
        fail("citation range is still marked undecided")
    for needle in (
        "https://www.mlit.go.jp/common/001176064.pdf",
        "https://www.mlit.go.jp/maritime/maritime_tk6_000019.html",
        "公共データ利用規約（第1.0版）",
        "citations/mlit-guideline.pdf",
        GUIDELINE_SHA256,
        "抜き出したことは編集である",
    ):
        if needle not in citations:
            fail("citations file missing attribution: " + needle)
    pdf = (ROOT / "citations/mlit-guideline.pdf").read_bytes()
    digest = hashlib.sha256(pdf).hexdigest()
    if digest != GUIDELINE_SHA256:
        fail("bundled guideline PDF hash mismatch: " + digest)
    if "CC0 1.0 Universal" not in license_text:
        fail("LICENSE is not CC0 1.0")
    if "It does not apply to the MLIT guideline PDF" not in license_text:
        fail("LICENSE does not carve out the guideline PDF")
    if "CC0 の対象外" not in notice or "citations/mlit-guideline.pdf" not in notice:
        fail("NOTICE does not carve out the guideline PDF")
    if "CC0" not in readme or "citations/mlit-guideline.pdf" not in readme:
        fail("README missing license or bundled PDF")
    for needle in (
        "https://www.mlit.go.jp/maritime/maritime_tk6_000019.html",
        "https://www.mlit.go.jp/common/001176064.pdf",
        "国土交通省ウェブサイト",
        "公式仕様ではない",
        'src="citations/figures/proximity-warning.png"',
        'src="citations/figures/hazard-area-warning.png"',
        'src="citations/figures/navigation-support.png"',
        'src="citations/figures/pre-voyage-info.png"',
        'src="citations/figures/other-info.png"',
        'src="citations/figures/emergency-contact.png"',
        'width="200"',
        '<div align="center">',
        "他船接近警告",
        "危険海域警告",
        "航行支援情報提供",
        "航海前情報提供",
        "その他情報提供",
        "緊急連絡",
        "](spec/proximity-warning.md)",
        'href="spec/proximity-warning.md"',
        ">他船接近警告 Profile</a>",
        "](citations/guideline.md)",
        "](citations/mlit-guideline.pdf)",
        "](docs/experiments.md)",
        "](docs/open-preferences.md)",
        "](docs/out-of-conformance.md)",
    ):
        if needle not in readme:
            fail("README missing landing requirement: " + needle)
    if "WARN_M" in readme or "DISPLAY_M" in readme:
        fail("README still copies decided constraint names")
    if "保証しない" in readme:
        fail("README still has the warranty disclaimer sentence")
    if "```\nREADME.md\n" in readme:
        fail("README still has a directory tree")
    for name in (
        "proximity-warning.png",
        "hazard-area-warning.png",
        "navigation-support.png",
        "pre-voyage-info.png",
        "other-info.png",
        "emergency-contact.png",
    ):
        figure = ROOT / "citations/figures" / name
        if figure.stat().st_size < 10000:
            fail("extracted figure is too small: " + name)
    for phrase in OUT_OF_SCOPE:
        if phrase not in spec:
            fail("profile missing out-of-scope phrase: " + phrase)
    for clause in CLAUSES:
        if clause not in spec:
            fail("spec missing clause: " + clause)
    for name in SCENARIOS:
        if name not in spec:
            fail("spec missing scenario: " + name)

    prefs = (ROOT / "docs/open-preferences.md").read_text()
    for item, value in DECIDED:
        if item not in prefs or value not in prefs:
            fail("open preferences missing decision: " + item)

    verify = (ROOT / "scripts/verify.sh").read_text()
    if "/tmp/pws-tools" in verify or "/home/atsuki/" in verify:
        fail("verify.sh still hardcodes a machine path")
    if "need_cmd java" not in verify or "need_cmd proverif" not in verify:
        fail("verify.sh does not look up PATH tools")
    if "command -v" not in verify:
        fail("verify.sh does not look up PATH tools")

    patterns = gitignore_patterns()
    for needed in ("artifacts/", "states/", "decisions.tsv"):
        if needed not in patterns:
            fail(".gitignore missing " + needed)

    public = public_files(patterns)
    leaked = [rel for rel in public if rel.startswith(PUBLIC_BLOCK) or rel in {"decisions.tsv"}]
    if leaked:
        fail("public candidate still has generated or judgment files: " + ", ".join(leaked))
    if "spec/proximity-warning.md" not in public:
        fail("public candidate missing normative spec")
    if any(rel.startswith("docs/guideline-clauses.md") or rel == "docs/trace.md" for rel in public):
        fail("split citation or trace files remain")

    sys.path.insert(0, str(ROOT / "src"))
    from proximity_warn.scenarios import SCENARIOS as runtime_scenarios

    if sorted(runtime_scenarios) != sorted(SCENARIOS):
        fail("scenario names drifted from the spec list")

    print("CHECK_REPO_OK")
    print("public_files", len(public))


if __name__ == "__main__":
    main()
