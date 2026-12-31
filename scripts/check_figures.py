#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from build_figures import BUILDERS, FIGURES, OUT
from proximity_spec.core import DISPLAY_M, FAIL_LIMIT, SEND_PERIOD_S, STALE_S, WARN_M
from proximity_spec.hazard import LOOK_M

REQUIRED_TOKENS = {
    "proximity-distance.svg": (
        "warn_at_500",
        "no_warn_beyond_500",
        "display_1000",
        f"{int(WARN_M)} m",
        "800 m",
        f"{int(DISPLAY_M)} m",
        "warning_active=true",
        "warning_active=false",
        "display=true",
        f"WARN_M={int(WARN_M)}",
        f"DISPLAY_M={int(DISPLAY_M)}",
    ),
    "proximity-outage.svg": (
        "own_outage",
        "peer_stale",
        f"FAIL_LIMIT={int(FAIL_LIMIT)}",
        f"STALE_S={int(STALE_S)}",
        "link=lost",
        "trust=unreliable",
    ),
    "proximity-mute.svg": (
        "mute_keeps_display",
        "warning_muted=true",
        "warning_active=true",
        "display=true",
        "400 m",
    ),
    "proximity-admin.svg": (
        "admin_cannot_read",
        "payload_fields",
        "ciphertext",
        "wrapped_keys",
        "lat lon vessel_name acquired_at",
    ),
    "proximity-tick.svg": (
        "send_period",
        "t=0 send",
        f"t={int(SEND_PERIOD_S)} send",
        f"SEND_PERIOD_S={int(SEND_PERIOD_S)}",
        "first_send_at=0",
        f"second_send_at={int(SEND_PERIOD_S)}",
    ),
    "proximity-wrap.svg": (
        "payload_fields",
        "admin_cannot_read",
        "wrapped_keys",
        "proximity-warn-wrap",
        "ciphertext",
        "recipient unwrap",
    ),
    "hazard-approach.svg": (
        "warn_ahead_500",
        "no_warn_abeam_400",
        "no_warn_astern_400",
        "no_warn_ahead_501",
        f"{int(LOOK_M)} m",
        "400 m",
        f"{int(LOOK_M) + 1} m",
        "warning_active=true",
        "warning_active=false",
        f"LOOK_M={int(LOOK_M)}",
        'data-shape="island"',
        'data-heading="east"',
    ),
    "hazard-caution.svg": (
        "caution_on_enter",
        "no_caution_before_enter",
        "boundary entered=true",
        "west-1 m entered=false",
        "west-5 m",
        "no 50 m lookahead",
    ),
    "hazard-mute.svg": (
        "mute_keeps_hazard_display",
        "display_kept=true",
        "warning_active=true",
        'data-shape="island"',
    ),
    "hazard-outage.svg": (
        "outage_unless_preloaded",
        f"FAIL_LIMIT={int(FAIL_LIMIT)}",
        f"STALE_S={int(STALE_S)}",
        f"{int(LOOK_M)} m lookahead",
        "link=ok",
        "link=lost",
        "warning_active kept",
    ),
}

PROFILE_LINKS = {
    ROOT / "spec" / "proximity-warning.md": (
        "figures/proximity-distance.png",
        "figures/proximity-outage.png",
        "figures/proximity-mute.png",
        "figures/proximity-admin.png",
        "figures/proximity-tick.png",
        "figures/proximity-wrap.png",
    ),
    ROOT / "spec" / "hazard-area-warning.md": (
        "figures/hazard-approach.png",
        "figures/hazard-caution.png",
        "figures/hazard-mute.png",
        "figures/hazard-outage.png",
    ),
}

FORBIDDEN = (
    "nav-1-refer-sources",
    "pre-1-refer",
    "oth-1-local-overlay",
    "emg-1-118",
    "haz-4-collect-hazard",
    "prox-1b-warn-collision",
    "radius_only",
    "invented corridor",
)


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    raise SystemExit(1)


def render(path: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / (path.stem + ".png")
        proc = subprocess.run(
            ["rsvg-convert", "-o", str(out), str(path)],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0 or not out.is_file() or out.stat().st_size < 1000:
            fail("figure render failed: " + path.name + " " + proc.stderr.strip())


def check_tokens(path: Path, text: str) -> None:
    missing = [token for token in REQUIRED_TOKENS[path.name] if token not in text]
    if missing:
        fail(path.name + " missing tokens: " + ", ".join(missing))
    for bad in FORBIDDEN:
        if bad in text:
            fail(path.name + " contains forbidden token: " + bad)
    if path.name == "hazard-approach.svg":
        if "<circle" in text:
            fail("hazard-approach.svg looks like a radius circle")
        if "corridor" in text or "band" in text:
            fail("hazard-approach.svg looks like a width band")
        if text.count('data-shape="island"') < 4:
            fail("hazard-approach.svg missing island outline on each case")


def check_generated_match() -> None:
    for name, builder in BUILDERS.items():
        path = OUT / name
        if not path.is_file():
            fail("missing figure: " + name)
        expected = builder()
        actual = path.read_text()
        if actual != expected:
            fail("figure drifted from builder: " + name)
        png = path.with_suffix(".png")
        if not png.is_file() or png.stat().st_size < 1000:
            fail("missing rendered figure: " + png.name)


def check_profiles() -> None:
    for path, links in PROFILE_LINKS.items():
        text = path.read_text()
        for link in links:
            if f"]({link})" not in text:
                fail(str(path.relative_to(ROOT)) + " missing figure link: " + link)
    citations = ROOT / "citations" / "figures"
    extra = [p.name for p in citations.glob("*.svg")]
    if extra:
        fail("spec figures mixed into citations/figures: " + ", ".join(extra))


def check_shift_fails() -> None:
    path = OUT / "hazard-approach.svg"
    original = path.read_text()
    shifted = original.replace(f"{int(LOOK_M)} m", f"{int(LOOK_M) + 1} m", 1)
    if shifted == original:
        fail("could not shift hazard approach threshold")
    missing = [token for token in REQUIRED_TOKENS[path.name] if token not in shifted]
    if not missing:
        fail("threshold shift did not fail the figure check")
    prox = (OUT / "proximity-distance.svg").read_text()
    shifted_prox = prox.replace(f"WARN_M={int(WARN_M)}", f"WARN_M={int(WARN_M) + 1}", 1)
    missing_prox = [
        token for token in REQUIRED_TOKENS["proximity-distance.svg"] if token not in shifted_prox
    ]
    if not missing_prox:
        fail("proximity threshold shift did not fail the figure check")


def main() -> None:
    if subprocess.run(["rsvg-convert", "--version"], capture_output=True).returncode != 0:
        fail("missing on PATH: rsvg-convert")
    check_generated_match()
    for name in FIGURES:
        path = OUT / name
        text = path.read_text()
        check_tokens(path, text)
        render(path)
    check_profiles()
    check_shift_fails()
    print("CHECK_FIGURES_OK")
    print("figures", len(FIGURES))


if __name__ == "__main__":
    main()
