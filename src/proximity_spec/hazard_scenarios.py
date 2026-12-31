from __future__ import annotations

from proximity_spec.clock import FakeClock
from proximity_spec.hazard import (
    HIGHLIGHT_CAUTION,
    HIGHLIGHT_HAZARD,
    Area,
    AreaKind,
    HazardBrokenFlags,
    HazardCore,
    OwnLink,
)
from proximity_spec.geo import offset_m
from proximity_spec.types import Fix, LatLon

TOKYO = LatLon(35.45, 139.75)
HAZARD_HALF_N = 40.0
HAZARD_WIDTH_E = 60.0


def hazard_ring(ref: LatLon, west_edge_east_m: float) -> tuple[LatLon, ...]:
    nw = offset_m(ref, -HAZARD_HALF_N, west_edge_east_m)
    ne = offset_m(ref, -HAZARD_HALF_N, west_edge_east_m + HAZARD_WIDTH_E)
    se = offset_m(ref, HAZARD_HALF_N, west_edge_east_m + HAZARD_WIDTH_E)
    sw = offset_m(ref, HAZARD_HALF_N, west_edge_east_m)
    return (nw, ne, se, sw, nw)


def caution_ring(ref: LatLon, west_edge_east_m: float, half_n: float, width_e: float) -> tuple[LatLon, ...]:
    nw = offset_m(ref, -half_n, west_edge_east_m)
    ne = offset_m(ref, -half_n, west_edge_east_m + width_e)
    se = offset_m(ref, half_n, west_edge_east_m + width_e)
    sw = offset_m(ref, half_n, west_edge_east_m)
    return (nw, ne, se, sw, nw)


def coverage_disk(ref: LatLon, radius_m: float) -> tuple[LatLon, ...]:
    return (
        offset_m(ref, -radius_m, -radius_m),
        offset_m(ref, -radius_m, radius_m),
        offset_m(ref, radius_m, radius_m),
        offset_m(ref, radius_m, -radius_m),
        offset_m(ref, -radius_m, -radius_m),
    )


def _hazard_area(ref: LatLon, west_edge_east_m: float) -> Area:
    return Area(
        area_id="haz-demo",
        kind=AreaKind.HAZARD,
        ring=hazard_ring(ref, west_edge_east_m),
        type_label="岩礁",
    )


def _caution_area(ref: LatLon, west_edge_east_m: float) -> Area:
    return Area(
        area_id="cau-demo",
        kind=AreaKind.CAUTION,
        ring=caution_ring(ref, west_edge_east_m, 30.0, 40.0),
        type_label="交通量が多い海域",
    )


def _fix(ref: LatLon, north_m: float, east_m: float, heading: float = 90.0) -> Fix:
    return Fix(
        offset_m(ref, north_m, east_m),
        acquired_at=0,
        speed_kn=12.0,
        heading_deg=heading,
    )


def _core(
    ref: LatLon,
    west_edge: float = 500.0,
    flags: HazardBrokenFlags | None = None,
    *,
    caution: bool = False,
) -> HazardCore:
    catalog = [_hazard_area(ref, west_edge)]
    if caution:
        catalog.append(_caution_area(ref, west_edge))
    return HazardCore(
        catalog=tuple(catalog),
        clock=FakeClock(0),
        flags=flags or HazardBrokenFlags(),
    )


def run_warn_ahead_500() -> bool:
    ref = TOKYO
    view = _core(ref).tick(_fix(ref, 0.0, 0.0))
    return view.warning_active and any(h.warning for h in view.hazards)


def run_no_warn_abeam_400() -> bool:
    ref = TOKYO
    mid_e = 500.0 + HAZARD_WIDTH_E / 2.0
    view = _core(ref).tick(_fix(ref, HAZARD_HALF_N + 400.0, mid_e))
    return (not view.warning_active) and not any(h.warning for h in view.hazards)


def run_no_warn_astern_400() -> bool:
    ref = TOKYO
    east_edge = 500.0 + HAZARD_WIDTH_E
    view = _core(ref).tick(_fix(ref, 0.0, east_edge + 400.0))
    return (not view.warning_active) and not any(h.warning for h in view.hazards)


def run_no_warn_ahead_501() -> bool:
    ref = TOKYO
    view = _core(ref, west_edge=501.0).tick(_fix(ref, 0.0, 0.0))
    return (not view.warning_active) and not any(h.warning for h in view.hazards)


def run_caution_on_enter() -> bool:
    ref = TOKYO
    west = 200.0
    core = _core(ref, west_edge=west, caution=True)
    outside = _fix(ref, 0.0, west - 1.0)
    on_edge = _fix(ref, 0.0, west)
    v0 = core.tick(outside)
    v1 = core.tick(on_edge)
    entered = any(c.entered for c in v1.cautions)
    return (not any(c.entered for c in v0.cautions)) and entered and v1.caution_alert


def run_no_caution_before_enter() -> bool:
    ref = TOKYO
    west = 200.0
    view = _core(ref, west_edge=west, caution=True).tick(_fix(ref, 0.0, west - 5.0))
    return not any(c.entered for c in view.cautions) and not view.caution_alert


def run_mute_keeps_hazard_display() -> bool:
    ref = TOKYO
    core = _core(ref)
    core.tick(_fix(ref, 0.0, 0.0))
    core.mute_warning()
    view = core.view()
    return (
        view.warning_muted
        and view.warning_active
        and view.display_kept
        and any(h.warning for h in view.hazards)
    )


def run_hazard_shows_type_red() -> bool:
    ref = TOKYO
    view = _core(ref).tick(_fix(ref, 0.0, 0.0))
    return any(
        h.warning and h.type_label == "岩礁" and h.highlight == HIGHLIGHT_HAZARD for h in view.hazards
    )


def run_caution_shows_type_warm() -> bool:
    ref = TOKYO
    west = 200.0
    view = _core(ref, west_edge=west, caution=True).tick(_fix(ref, 0.0, west))
    return any(
        c.entered and c.type_label == "交通量が多い海域" and c.highlight == HIGHLIGHT_CAUTION
        for c in view.cautions
    )


def run_outage_unless_preloaded() -> bool:
    ref = TOKYO
    core = HazardCore(
        catalog=(_hazard_area(ref, 500.0),),
        clock=FakeClock(0),
        coverage=coverage_disk(ref, 3000.0),
        preloaded=True,
    )
    fix = _fix(ref, 0.0, 0.0)
    core.tick(fix)
    lost_view = core.tick(fix, comm_ok=False)
    lost_view = core.tick(fix, comm_ok=False)
    lost_view = core.tick(fix, comm_ok=False)
    if lost_view.link != OwnLink.OK or lost_view.warning_active is not True:
        return False
    small = HazardCore(
        catalog=(_hazard_area(ref, 500.0),),
        clock=FakeClock(0),
        coverage=coverage_disk(ref, 100.0),
        preloaded=True,
    )
    if small.tick(fix).preload_covers:
        return False
    bare = HazardCore(
        catalog=(_hazard_area(ref, 500.0),),
        clock=FakeClock(0),
        preloaded=False,
    )
    bare.tick(fix)
    bare.tick(fix, comm_ok=False)
    bare.tick(fix, comm_ok=False)
    out = bare.tick(fix, comm_ok=False)
    kept = out.warning_active and any(h.warning for h in out.hazards)
    return out.link == OwnLink.LOST and not out.preload_covers and kept


def run_radius_only_warns_abeam() -> bool:
    ref = TOKYO
    mid_e = 500.0 + HAZARD_WIDTH_E / 2.0
    flags = HazardBrokenFlags(radius_only=True)
    view = _core(ref, flags=flags).tick(_fix(ref, HAZARD_HALF_N + 400.0, mid_e))
    return view.warning_active


def run_caution_lookahead_50_before_enter() -> bool:
    ref = TOKYO
    west = 200.0
    flags = HazardBrokenFlags(caution_lookahead_50=True)
    view = _core(ref, west_edge=west, caution=True, flags=flags).tick(_fix(ref, 0.0, west - 30.0))
    return view.caution_alert or any(c.entered for c in view.cautions)


def run_mute_clears_display_while_approaching() -> bool:
    ref = TOKYO
    core = _core(ref, flags=HazardBrokenFlags(mute_clears_display=True))
    core.tick(_fix(ref, 0.0, 0.0))
    core.mute_warning()
    view = core.view()
    return view.warning_active and not view.display_kept


SCENARIOS = {
    "warn_ahead_500": run_warn_ahead_500,
    "no_warn_abeam_400": run_no_warn_abeam_400,
    "no_warn_astern_400": run_no_warn_astern_400,
    "no_warn_ahead_501": run_no_warn_ahead_501,
    "caution_on_enter": run_caution_on_enter,
    "no_caution_before_enter": run_no_caution_before_enter,
    "mute_keeps_hazard_display": run_mute_keeps_hazard_display,
    "hazard_shows_type_red": run_hazard_shows_type_red,
    "caution_shows_type_warm": run_caution_shows_type_warm,
    "outage_unless_preloaded": run_outage_unless_preloaded,
}

BROKEN_SCENARIOS = {
    "radius_only_warns_abeam": run_radius_only_warns_abeam,
    "caution_lookahead_50_before_enter": run_caution_lookahead_50_before_enter,
    "mute_clears_display_while_approaching": run_mute_clears_display_while_approaching,
}