#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from proximity_spec.core import DISPLAY_M, FAIL_LIMIT, SEND_PERIOD_S, STALE_S, WARN_M
from proximity_spec.hazard import LOOK_M

OUT = ROOT / "spec" / "figures"
FONT = "Noto Sans CJK JP, sans-serif"

FIGURES = (
    "proximity-distance.svg",
    "proximity-outage.svg",
    "proximity-mute.svg",
    "proximity-admin.svg",
    "proximity-tick.svg",
    "proximity-wrap.svg",
    "hazard-approach.svg",
    "hazard-caution.svg",
    "hazard-mute.svg",
    "hazard-outage.svg",
)


def svg(width: int, height: int, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        f'<rect width="100%" height="100%" fill="#ffffff"/>\n'
        f"<style>text{{font-family:{FONT};font-size:14px;fill:#111111}}"
        f".small{{font-size:12px}}.id{{font-size:12px;fill:#222222}}</style>\n"
        f"{body}\n</svg>\n"
    )


def ship(x: float, y: float, heading: str = "east") -> str:
    if heading == "east":
        pts = f"{x + 16},{y} {x - 12},{y - 10} {x - 12},{y + 10}"
    elif heading == "west":
        pts = f"{x - 16},{y} {x + 12},{y - 10} {x + 12},{y + 10}"
    else:
        pts = f"{x},{y + 16} {x - 10},{y - 12} {x + 10},{y - 12}"
    return f'<polygon points="{pts}" fill="#1d4e89"/>'


def island(cx: float, cy: float, scale: float = 1.0) -> str:
    pts = [
        (cx - 38 * scale, cy + 8 * scale),
        (cx - 28 * scale, cy - 18 * scale),
        (cx - 6 * scale, cy - 28 * scale),
        (cx + 18 * scale, cy - 22 * scale),
        (cx + 36 * scale, cy - 4 * scale),
        (cx + 30 * scale, cy + 18 * scale),
        (cx + 4 * scale, cy + 26 * scale),
        (cx - 24 * scale, cy + 20 * scale),
    ]
    joined = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (
        f'<polygon data-shape="island" points="{joined}" fill="#c2b280" '
        f'stroke="#2f6b3a" stroke-width="6"/>'
    )


def text(x: float, y: float, value: str, cls: str = "small") -> str:
    return f'<text class="{cls}" x="{x}" y="{y}">{value}</text>'


def proximity_distance() -> str:
    warn = int(WARN_M)
    display = int(DISPLAY_M)
    body = "\n".join(
        [
            text(24, 32, "warn_at_500  no_warn_beyond_500  display_1000", "id"),
            f'<circle cx="250" cy="250" r="170" fill="none" stroke="#666666" stroke-dasharray="6 4"/>',
            f'<circle cx="250" cy="250" r="85" fill="none" stroke="#b00020" stroke-width="2"/>',
            ship(250, 250),
            text(232, 278, "own"),
            ship(335, 250, "west"),
            text(360, 246, f"{warn} m warn_at_500 warning_active=true"),
            ship(310, 330, "west"),
            text(360, 372, "800 m no_warn_beyond_500 warning_active=false display=true"),
            ship(250, 80, "west"),
            text(280, 70, f"{display} m display_1000 display=true heading shown"),
            text(24, 470, f"WARN_M={warn} DISPLAY_M={display}", "id"),
        ]
    )
    return svg(860, 500, body)


def proximity_outage() -> str:
    fail = int(FAIL_LIMIT)
    stale = int(STALE_S)
    body = "\n".join(
        [
            text(24, 32, "own_outage  peer_stale", "id"),
            text(24, 64, f"own_outage FAIL_LIMIT={fail} STALE_S={stale} link=lost"),
            ship(80, 120),
            ship(200, 120, "west"),
            text(230, 126, "display=false or trust=unreliable"),
            text(24, 180, f"peer_stale now-received_at>={stale} trust=unreliable"),
            ship(80, 230),
            ship(200, 230, "west"),
            text(230, 236, "trust=unreliable"),
            text(24, 280, f"FAIL_LIMIT={fail} STALE_S={stale}", "id"),
        ]
    )
    return svg(760, 310, body)


def proximity_mute() -> str:
    warn = int(WARN_M)
    body = "\n".join(
        [
            text(24, 32, "mute_keeps_display", "id"),
            text(24, 64, "distance=400 m"),
            ship(80, 130),
            ship(220, 130, "west"),
            text(250, 136, "warning_muted=true warning_active=true display=true"),
            text(24, 190, f"WARN_M={warn}", "id"),
        ]
    )
    return svg(760, 220, body)


def proximity_admin() -> str:
    body = "\n".join(
        [
            text(24, 32, "admin_cannot_read  payload_fields", "id"),
            '<rect x="24" y="52" width="390" height="150" fill="#f4f7fb" stroke="#1d4e89"/>',
            '<rect x="434" y="52" width="390" height="150" fill="#fbf4f4" stroke="#b00020"/>',
            text(40, 78, "public / admin_view"),
            text(40, 108, "cell pseudonym public_key"),
            text(40, 132, "ciphertext wrapped_keys updated_at"),
            text(40, 164, "admin_cannot_read"),
            text(450, 78, "absent from admin_view"),
            text(450, 108, "lat lon vessel_name acquired_at"),
            text(450, 140, "payload_fields stay in ciphertext"),
            text(450, 164, "pseudonym heading speed"),
            text(24, 228, "wrapped_keys voyage-own voyage-other", "id"),
        ]
    )
    return svg(860, 250, body)


def proximity_tick() -> str:
    period = int(SEND_PERIOD_S)
    body = "\n".join(
        [
            text(24, 32, "send_period", "id"),
            '<line x1="60" y1="120" x2="700" y2="120" stroke="#333333"/>',
            '<circle cx="120" cy="120" r="6" fill="#1d4e89"/>',
            '<circle cx="360" cy="120" r="6" fill="#1d4e89"/>',
            text(96, 100, "t=0 send"),
            text(336, 100, f"t={period} send"),
            text(500, 100, f"SEND_PERIOD_S={period}"),
            text(24, 170, f"send_period first_send_at=0 second_send_at={period}"),
            text(24, 200, "recv on the same tick after publish"),
        ]
    )
    return svg(760, 230, body)


def proximity_wrap() -> str:
    body = "\n".join(
        [
            text(24, 32, "payload_fields  admin_cannot_read", "id"),
            '<rect x="24" y="60" width="160" height="70" fill="#f4f7fb" stroke="#1d4e89"/>',
            '<rect x="250" y="60" width="200" height="70" fill="#f4f7fb" stroke="#1d4e89"/>',
            '<rect x="516" y="60" width="200" height="70" fill="#f4f7fb" stroke="#1d4e89"/>',
            text(40, 100, "sender wrap"),
            text(266, 100, "wrapped_keys slot"),
            text(532, 100, "recipient unwrap"),
            '<line x1="184" y1="95" x2="250" y2="95" stroke="#333333"/>',
            '<line x1="450" y1="95" x2="516" y2="95" stroke="#333333"/>',
            text(24, 170, "recipient unwraps own wrapped_keys slot only"),
            text(24, 198, "admin sees ciphertext not lat lon vessel_name"),
            text(24, 236, "payload_fields in ciphertext  HKDF info proximity-warn-wrap", "id"),
        ]
    )
    return svg(760, 260, body)


def hazard_approach() -> str:
    look = int(LOOK_M)
    panels = [
        (20, "warn_ahead_500", look, True, "ahead"),
        (230, "no_warn_abeam_400", 400, False, "abeam"),
        (440, "no_warn_astern_400", 400, False, "astern"),
        (650, "no_warn_ahead_501", look + 1, False, "ahead"),
    ]
    parts = [text(24, 32, "warn_ahead_500  no_warn_abeam_400  no_warn_astern_400  no_warn_ahead_501", "id")]
    for x, name, dist, warn, place in panels:
        parts.append(f'<rect x="{x}" y="50" width="200" height="290" fill="#f7f7f7" stroke="#cccccc"/>')
        parts.append(text(x + 10, 74, name, "id"))
        if place == "ahead":
            parts.append(ship(x + 42, 200, "east"))
            parts.append(island(x + 148, 200, 0.72))
            parts.append(
                f'<line data-heading="east" x1="{x + 60}" y1="200" x2="{x + 118}" y2="200" stroke="#b00020"/>'
            )
            parts.append(text(x + 68, 190, f"{dist} m"))
        elif place == "abeam":
            parts.append(ship(x + 100, 120, "east"))
            parts.append(island(x + 100, 240, 0.72))
            parts.append(
                f'<line data-heading="east" x1="{x + 100}" y1="138" x2="{x + 100}" y2="210" stroke="#b00020"/>'
            )
            parts.append(text(x + 108, 180, f"{dist} m"))
        else:
            parts.append(island(x + 52, 200, 0.72))
            parts.append(ship(x + 158, 200, "east"))
            parts.append(
                f'<line data-heading="east" x1="{x + 82}" y1="200" x2="{x + 140}" y2="200" stroke="#b00020"/>'
            )
            parts.append(text(x + 90, 190, f"{dist} m"))
        outcome = "warning_active=true" if warn else "warning_active=false"
        parts.append(text(x + 10, 318, outcome))
    parts.append(text(24, 368, f"LOOK_M={look} heading_deg boundary projection>0", "id"))
    return svg(870, 390, "\n".join(parts))


def hazard_caution() -> str:
    body = "\n".join(
        [
            text(24, 32, "caution_on_enter  no_caution_before_enter", "id"),
            '<rect data-shape="caution" x="280" y="90" width="90" height="90" fill="#efe3a1" stroke="#b8860b" stroke-width="3"/>',
            ship(250, 135, "east"),
            text(24, 100, "caution_on_enter west-1 m entered=false"),
            ship(280, 180, "east"),
            text(390, 186, "boundary entered=true caution_alert=true"),
            ship(200, 250, "east"),
            text(24, 280, "no_caution_before_enter west-5 m entered=false"),
            text(24, 320, "boundary inclusive no 50 m lookahead", "id"),
        ]
    )
    return svg(820, 350, body)


def hazard_mute() -> str:
    look = int(LOOK_M)
    body = "\n".join(
        [
            text(24, 32, "mute_keeps_hazard_display", "id"),
            ship(80, 120, "east"),
            island(200, 120, 0.85),
            text(250, 126, "warning_muted=true warning_active=true display_kept=true"),
            text(24, 180, f"LOOK_M={look}", "id"),
        ]
    )
    return svg(820, 210, body)


def hazard_outage() -> str:
    fail = int(FAIL_LIMIT)
    stale = int(STALE_S)
    look = int(LOOK_M)
    body = "\n".join(
        [
            text(24, 32, "outage_unless_preloaded", "id"),
            text(24, 68, f"FAIL_LIMIT={fail} STALE_S={stale}"),
            text(24, 100, f"preload covers own and {look} m lookahead link=ok"),
            text(24, 132, "no preload link=lost warning_active kept"),
            ship(80, 200, "east"),
            island(200, 200, 0.75),
            text(250, 206, "approach display continues"),
        ]
    )
    return svg(820, 250, body)


BUILDERS = {
    "proximity-distance.svg": proximity_distance,
    "proximity-outage.svg": proximity_outage,
    "proximity-mute.svg": proximity_mute,
    "proximity-admin.svg": proximity_admin,
    "proximity-tick.svg": proximity_tick,
    "proximity-wrap.svg": proximity_wrap,
    "hazard-approach.svg": hazard_approach,
    "hazard-caution.svg": hazard_caution,
    "hazard-mute.svg": hazard_mute,
    "hazard-outage.svg": hazard_outage,
}


def render_png(svg_path: Path) -> Path:
    png_path = svg_path.with_suffix(".png")
    proc = subprocess.run(
        ["rsvg-convert", "-o", str(png_path), str(svg_path)],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0 or not png_path.is_file() or png_path.stat().st_size < 1000:
        raise SystemExit("figure render failed: " + svg_path.name + " " + proc.stderr.strip())
    return png_path


def build(out_dir: Path | None = None) -> list[Path]:
    dest = out_dir or OUT
    dest.mkdir(parents=True, exist_ok=True)
    written = []
    for name, builder in BUILDERS.items():
        path = dest / name
        path.write_text(builder())
        written.append(path)
        written.append(render_png(path))
    return written


def main() -> None:
    written = build()
    print("FIGURES_OK", len(written))


if __name__ == "__main__":
    main()
