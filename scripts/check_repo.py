#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = [
    "README.md",
    "LICENSE",
    "NOTICE",
    "citations/guideline.md",
    "citations/clauses.json",
    "citations/clauses.md",
    "citations/mlit-guideline.pdf",
    "citations/figures/proximity-warning.png",
    "citations/figures/hazard-area-warning.png",
    "citations/figures/navigation-support.png",
    "citations/figures/pre-voyage-info.png",
    "citations/figures/other-info.png",
    "citations/figures/emergency-contact.png",
    "spec/proximity-warning.md",
    "spec/hazard-area-warning.md",
    "spec/trace.json",
    "spec/trace.md",
    "spec/decisions.md",
    "formal/Proximity.tla",
    "formal/wrap.pv",
    "src/proximity_spec/core.py",
    "src/proximity_spec/hazard.py",
    "src/proximity_spec/hazard_scenarios.py",
    "src/proximity_spec/ports.py",
    "src/proximity_warn/adapters/memory.py",
    "src/proximity_warn/adapters/firestore.py",
    "src/proximity_warn/adapters/scripted_position.py",
    "tests/test_conformance.py",
    "tests/test_hazard_scenarios.py",
    "scripts/verify.sh",
    "scripts/check_ledger.py",
    "scripts/build_figures.py",
    "scripts/check_figures.py",
    "docs/experiments.md",
    "docs/open-preferences.md",
    "spec/figures/proximity-distance.svg",
    "spec/figures/proximity-distance.png",
    "spec/figures/proximity-outage.svg",
    "spec/figures/proximity-outage.png",
    "spec/figures/proximity-mute.svg",
    "spec/figures/proximity-mute.png",
    "spec/figures/proximity-admin.svg",
    "spec/figures/proximity-admin.png",
    "spec/figures/proximity-tick.svg",
    "spec/figures/proximity-tick.png",
    "spec/figures/proximity-wrap.svg",
    "spec/figures/proximity-wrap.png",
    "spec/figures/hazard-approach.svg",
    "spec/figures/hazard-approach.png",
    "spec/figures/hazard-caution.svg",
    "spec/figures/hazard-caution.png",
    "spec/figures/hazard-mute.svg",
    "spec/figures/hazard-mute.png",
    "spec/figures/hazard-outage.svg",
    "spec/figures/hazard-outage.png",
]

GUIDELINE_SHA256 = "3a5e9e6964e7a2be33801e0a080dd1b33221ace9386d86850b602dfd755d76bf"

README_HEADINGS = [
    "## Audience",
    "## Assumptions",
    "## Spec",
    "## Repository",
    "## License",
    "## Attribution",
]

PROGRESS_NOTES = (
    "未仕様の条項は未仕様のまま残す",
    "他機能の Profile はまだ書いていない",
    "この Profile がまだ書かないものは画面",
)
README_FORBIDDEN_HEADINGS = [
    "## Scope",
    "## Quick Start",
]

PROFILE_MARKERS = ["prox-1a-warn-500", "warn_at_500", "no_warn_beyond_500"]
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
HAZARD_MARKERS = ["haz-1-warn-500", "warn_ahead_500", "no_warn_abeam_400"]
HAZARD_SCENARIOS = [
    "warn_ahead_500",
    "no_warn_abeam_400",
    "no_warn_astern_400",
    "no_warn_ahead_501",
    "caution_on_enter",
    "no_caution_before_enter",
    "mute_keeps_hazard_display",
    "hazard_shows_type_red",
    "caution_shows_type_warm",
    "outage_unless_preloaded",
]
DECIDED = [
    ("公開文の言語", "日本語"),
    ("ライセンスの種類", "CC0"),
    ("ガイドライン本文の引用範囲", "正本 PDF を同梱"),
    ("実際の公開", "公開する"),
    ("リポジトリ名の最終文字列", "mlit-ship-app-guideline"),
    ("GitHub 説明の言い回し", "国土交通省ガイドラインを実装向けの仕様にする"),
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
    if "判定方法A" in readme:
        fail("README still names judgment method A")
    if "他船接近警告 Profile" not in readme:
        fail("README missing current Profile")
    for heading in ("## Audience", "## Assumptions", "## Repository"):
        if heading not in readme:
            fail("README missing heading: " + heading)
    if "Firebase" not in readme or "GCP" not in readme:
        fail("README Assumptions missing Firebase and GCP relay")
    for folder in (
        "citations/",
        "spec/",
        "docs/",
        "formal/",
        "src/",
        "tests/",
        "scripts/",
    ):
        if folder not in readme:
            fail("README Repository missing folder: " + folder)
    for note in PROGRESS_NOTES:
        if note in readme:
            fail("README still has progress notes")
    if "現状定義している" not in readme:
        fail("README missing currently defined wording")
    if "規範" in readme:
        fail("README still uses normative jargon")
    abstract = readme.split("## Spec", 1)[0]
    if "正本は" in abstract or "加工していない" in abstract:
        fail("README abstract still explains the PDF source")
    spec_section = readme.split("## Spec", 1)[1].split("## Repository", 1)[0]
    if "現状定義している仕様は以下の通りである。" not in spec_section:
        fail("README Spec missing currently defined lead")
    if "](spec/proximity-warning.md)" not in spec_section:
        fail("README Spec missing proximity Profile link")
    if "](spec/hazard-area-warning.md)" not in spec_section:
        fail("README Spec missing hazard Profile link")
    if "](citations/" in spec_section or "](docs/" in spec_section:
        fail("README Spec still lists citations or references")
    if "scripts/verify.sh" in readme or "FIRESTORE_EMULATOR_HOST" in readme:
        fail("README still has Quick Start how-to")

    spec = (ROOT / "spec/proximity-warning.md").read_text()
    citations = (ROOT / "citations/guideline.md").read_text()
    clauses_md = (ROOT / "citations/clauses.md").read_text()
    notice = (ROOT / "NOTICE").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    if "解釈:" in citations or "この仕様の要求" in citations:
        fail("citations file contains interpretation")
    if "解釈:" in clauses_md or "この仕様の要求" in clauses_md:
        fail("clause ledger contains interpretation")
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
    if "citations/clauses.md" not in notice:
        fail("NOTICE does not carve out the clause ledger")
    if "CC0" not in readme or "](LICENSE)" not in readme:
        fail("README missing license")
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
        "現状定義している仕様は以下の通りである。",
    ):
        if needle not in readme:
            fail("README missing landing requirement: " + needle)
    if "WARN_M" in readme or "DISPLAY_M" in readme:
        fail("README still copies decided constraint names")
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
    if "判定方法A" in spec:
        fail("profile still names judgment method A")
    if "一定距離" not in spec or "500 m" not in spec:
        fail("profile opening missing distance warning and 500 m")
    for note in PROGRESS_NOTES:
        if note in spec:
            fail("profile still has progress notes")
    public_docs = [
        ROOT / "README.md",
        ROOT / "spec/proximity-warning.md",
        ROOT / "spec/hazard-area-warning.md",
        ROOT / "spec/trace.md",
        ROOT / "spec/decisions.md",
        ROOT / "docs/experiments.md",
        ROOT / "docs/open-preferences.md",
        ROOT / "scripts/build_trace.py",
    ]
    for path in public_docs:
        text = path.read_text()
        for note in PROGRESS_NOTES:
            if note in text:
                fail(str(path.relative_to(ROOT)) + " still has progress notes")
    if (ROOT / "docs/out-of-conformance.md").is_file():
        fail("docs/out-of-conformance.md is still present")
    if "docs/out-of-conformance.md" in spec:
        fail("profile still points to deleted out-of-conformance doc")
    for marker in PROFILE_MARKERS:
        if marker not in spec:
            fail("profile missing marker: " + marker)
    for name in SCENARIOS:
        if name not in spec:
            fail("spec missing scenario: " + name)
    if "src/proximity_spec/" not in spec or "src/proximity_warn/" not in spec:
        fail("profile does not separate executable spec and reference implementation")

    hazard = (ROOT / "spec/hazard-area-warning.md").read_text()
    if "危険海域（浅瀬、岩礁、漁網、障害物がある海域）が少なくとも進行方向に見て５００ｍ以内に近づいた場合に警告を発すること。" in hazard:
        fail("hazard profile quotes guideline; keep quotes in citations/")
    for note in PROGRESS_NOTES:
        if note in hazard:
            fail("hazard profile still has progress notes")
    for marker in HAZARD_MARKERS:
        if marker not in hazard:
            fail("hazard profile missing marker: " + marker)
    for name in HAZARD_SCENARIOS:
        if name not in hazard:
            fail("hazard spec missing scenario: " + name)
    if "src/proximity_spec/hazard.py" not in hazard:
        fail("hazard profile does not name executable spec path")
    for profile_path, profile_text in (
        ("spec/proximity-warning.md", spec),
        ("spec/hazard-area-warning.md", hazard),
    ):
        for needle in (
            "](../citations/clauses.md)",
            "](../citations/guideline.md)",
            "](../citations/mlit-guideline.pdf)",
            "](trace.md)",
            "](decisions.md)",
        ):
            if needle not in profile_text:
                fail(profile_path + " missing navigation link: " + needle)
    trace = (ROOT / "spec/trace.md").read_text()
    if "](../citations/clauses.md)" not in trace:
        fail("trace.md missing clause index link")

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
    if "scripts/check_ledger.py" not in verify:
        fail("verify.sh does not run the ledger check")
    if "scripts/check_figures.py" not in verify:
        fail("verify.sh does not run the figure check")

    patterns = gitignore_patterns()
    for needed in ("artifacts/", "states/", "decisions.tsv"):
        if needed not in patterns:
            fail(".gitignore missing " + needed)

    public = public_files(patterns)
    leaked = [rel for rel in public if rel.startswith(PUBLIC_BLOCK) or rel in {"decisions.tsv"}]
    if leaked:
        fail("public candidate still has generated or judgment files: " + ", ".join(leaked))
    if "spec/proximity-warning.md" not in public:
        fail("public candidate missing proximity profile")
    if "spec/hazard-area-warning.md" not in public:
        fail("public candidate missing hazard profile")
    if "citations/clauses.json" not in public:
        fail("public candidate missing clause ledger")

    ledger = json.loads((ROOT / "citations/clauses.json").read_text())
    trace = json.loads((ROOT / "spec/trace.json").read_text())
    if ledger.get("sha256") != GUIDELINE_SHA256:
        fail("ledger hash does not match PDF")
    if trace.get("unspecified_count", 0) < 1:
        fail("living standard must keep unspecified clauses")
    if any(row.get("spec_status") == "unspecified" and row.get("profiles") for row in trace["reverse"]):
        fail("unspecified clause names a profile")

    sys.path.insert(0, str(ROOT / "src"))
    from proximity_warn.scenarios import SCENARIOS as runtime_scenarios
    from proximity_spec.hazard_scenarios import SCENARIOS as hazard_runtime

    if sorted(runtime_scenarios) != sorted(SCENARIOS):
        fail("proximity scenario names drifted from the spec list")
    if sorted(hazard_runtime) != sorted(HAZARD_SCENARIOS):
        fail("hazard scenario names drifted from the spec list")

    print("CHECK_REPO_OK")
    print("public_files", len(public))
    print("unspecified", trace["unspecified_count"])


if __name__ == "__main__":
    main()
