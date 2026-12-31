from __future__ import annotations

import math
from dataclasses import dataclass, field
from enum import Enum

from proximity_spec.clock import Clock
from proximity_spec.geo import offset_m
from proximity_spec.types import Fix, LatLon

LOOK_M = 500.0
CAUTION_LOOKAHEAD_M = 50.0
SLOW_KN = 1.0
FAIL_LIMIT = 3
STALE_S = 9

HIGHLIGHT_HAZARD = "red"
HIGHLIGHT_CAUTION = "orange_yellow"


class AreaKind(Enum):
    HAZARD = "hazard"
    CAUTION = "caution"


class OwnLink(Enum):
    OK = "ok"
    LOST = "lost"


@dataclass(frozen=True)
class Area:
    area_id: str
    kind: AreaKind
    ring: tuple[LatLon, ...]
    type_label: str


@dataclass
class HazardBrokenFlags:
    radius_only: bool = False
    caution_lookahead_50: bool = False
    mute_clears_display: bool = False


@dataclass(frozen=True)
class HazardItemView:
    area_id: str
    type_label: str
    highlight: str
    warning: bool = False
    entered: bool = False


@dataclass(frozen=True)
class HazardView:
    warning_active: bool
    warning_muted: bool
    display_kept: bool
    hazards: tuple[HazardItemView, ...]
    cautions: tuple[HazardItemView, ...]
    caution_alert: bool
    link: OwnLink
    preload_covers: bool
    catalog_incomplete: bool = True
    fail_count: int = 0


def _to_en(origin: LatLon, point: LatLon) -> tuple[float, float]:
    north = (point.lat - origin.lat) * 111_320.0
    dl = 111_320.0 * math.cos(math.radians(origin.lat))
    east = (point.lon - origin.lon) * dl if dl else 0.0
    return north, east


def _ring_en(origin: LatLon, ring: tuple[LatLon, ...]) -> tuple[tuple[float, float], ...]:
    return tuple(_to_en(origin, p) for p in ring)


def _point_in_ring(n: float, e: float, ring: tuple[tuple[float, float], ...]) -> bool:
    inside = False
    j = len(ring) - 1
    for i in range(len(ring)):
        ni, ei = ring[i]
        nj, ej = ring[j]
        intersect = ((ei > e) != (ej > e)) and (
            n < (nj - ni) * (e - ei) / (ej - ei + 1e-30) + ni
        )
        if intersect:
            inside = not inside
        j = i
    return inside


def _on_segment(
    pn: float, pe: float, an: float, ae: float, bn: float, be: float, eps: float = 1e-6
) -> bool:
    cross = (pe - ae) * (bn - an) - (pn - an) * (be - ae)
    if abs(cross) > eps:
        return False
    dot = (pn - an) * (pn - bn) + (pe - ae) * (pe - be)
    return dot <= eps


def _inside_or_on_ring(n: float, e: float, ring: tuple[tuple[float, float], ...]) -> bool:
    if _point_in_ring(n, e, ring):
        return True
    for i in range(len(ring) - 1):
        an, ae = ring[i]
        bn, be = ring[i + 1]
        if _on_segment(n, e, an, ae, bn, be):
            return True
    return False


def _segment_distance(
    pn: float, pe: float, an: float, ae: float, bn: float, be: float
) -> tuple[float, float, float]:
    abn = bn - an
    abe = be - ae
    denom = abn * abn + abe * abe
    if denom == 0.0:
        cn, ce = an, ae
    else:
        t = max(0.0, min(1.0, ((pn - an) * abn + (pe - ae) * abe) / denom))
        cn = an + t * abn
        ce = ae + t * abe
    dn = pn - cn
    de = pe - ce
    return math.hypot(dn, de), cn, ce


def polygon_boundary_distance(origin: LatLon, ring: tuple[LatLon, ...]) -> tuple[float, float, float]:
    en = _ring_en(origin, ring)
    n0, e0 = 0.0, 0.0
    if _inside_or_on_ring(n0, e0, en):
        return 0.0, 0.0, 0.0
    best = float("inf")
    close_n, close_e = 0.0, 0.0
    for i in range(len(en) - 1):
        dist, cn, ce = _segment_distance(n0, e0, en[i][0], en[i][1], en[i + 1][0], en[i + 1][1])
        if dist < best:
            best = dist
            close_n, close_e = cn, ce
    return best, close_n, close_e


def _heading_unit(heading_deg: float) -> tuple[float, float]:
    rad = math.radians(heading_deg)
    return math.cos(rad), math.sin(rad)


def hazard_warning(
    fix: Fix,
    area: Area,
    flags: HazardBrokenFlags,
) -> bool:
    dist, close_n, close_e = polygon_boundary_distance(fix.position, area.ring)
    if dist <= 0.0:
        return True
    if flags.radius_only:
        return dist <= LOOK_M
    speed = fix.speed_kn
    if speed is not None and speed < SLOW_KN:
        return dist <= LOOK_M
    heading = fix.heading_deg
    if heading is None:
        return False
    if dist > LOOK_M:
        return False
    un, ue = _heading_unit(heading)
    along = close_n * un + close_e * ue
    return along > 0.0


def caution_entered(
    fix: Fix,
    area: Area,
    flags: HazardBrokenFlags,
) -> bool:
    en = _ring_en(fix.position, area.ring)
    if flags.caution_lookahead_50:
        dist, close_n, close_e = polygon_boundary_distance(fix.position, area.ring)
        if dist <= 0.0:
            return True
        heading = fix.heading_deg
        if heading is None:
            return dist <= CAUTION_LOOKAHEAD_M
        if dist > CAUTION_LOOKAHEAD_M:
            return False
        un, ue = _heading_unit(heading)
        along = close_n * un + close_e * ue
        return along > 0.0
    return _inside_or_on_ring(0.0, 0.0, en)


def _lookahead_point(origin: LatLon, heading_deg: float | None, speed_kn: float | None) -> LatLon:
    if speed_kn is not None and speed_kn < SLOW_KN:
        return origin
    if heading_deg is None:
        return origin
    un, ue = _heading_unit(heading_deg)
    return offset_m(origin, un * LOOK_M, ue * LOOK_M)


def _coverage_contains(origin: LatLon, ring: tuple[LatLon, ...]) -> bool:
    return _inside_or_on_ring(0.0, 0.0, _ring_en(origin, ring))


def preload_covers_fix(
    fix: Fix,
    coverage: tuple[LatLon, ...] | None,
    preloaded: bool,
) -> bool:
    if not preloaded or not coverage:
        return False
    ring = coverage
    if not _coverage_contains(fix.position, ring):
        return False
    heading_ok = (
        fix.heading_deg is not None
        and (fix.speed_kn is None or fix.speed_kn >= SLOW_KN)
    )
    if heading_ok:
        ahead = _lookahead_point(fix.position, fix.heading_deg, fix.speed_kn)
        return _coverage_contains(ahead, ring)
    for north, east in (
        (LOOK_M, 0.0),
        (-LOOK_M, 0.0),
        (0.0, LOOK_M),
        (0.0, -LOOK_M),
    ):
        if not _coverage_contains(offset_m(fix.position, north, east), ring):
            return False
    return True


def judge_hazard_view(
    fix: Fix | None,
    catalog: tuple[Area, ...],
    *,
    warning_muted: bool,
    fail_count: int,
    last_success_at: int | None,
    now: int,
    flags: HazardBrokenFlags,
    coverage: tuple[LatLon, ...] | None,
    preloaded: bool,
    catalog_incomplete: bool = True,
) -> HazardView:
    lost = fail_count >= FAIL_LIMIT or (
        last_success_at is not None and now - last_success_at >= STALE_S
    ) or (last_success_at is None and fail_count > 0 and now >= STALE_S)
    preload_ok = False
    if fix is not None:
        preload_ok = preload_covers_fix(fix, coverage, preloaded)
    show_outage = lost and not preload_ok

    hazard_items: list[HazardItemView] = []
    caution_items: list[HazardItemView] = []
    warning_active = False
    caution_alert = False

    if fix is not None:
        for area in catalog:
            if area.kind == AreaKind.HAZARD:
                warn = hazard_warning(fix, area, flags)
                warning_active = warning_active or warn
                hazard_items.append(
                    HazardItemView(
                        area_id=area.area_id,
                        type_label=area.type_label,
                        highlight=HIGHLIGHT_HAZARD,
                        warning=warn,
                    )
                )
            else:
                entered = caution_entered(fix, area, flags)
                caution_items.append(
                    HazardItemView(
                        area_id=area.area_id,
                        type_label=area.type_label,
                        highlight=HIGHLIGHT_CAUTION,
                        entered=entered,
                    )
                )
                if entered:
                    caution_alert = True

    display_kept = warning_active
    if warning_muted and flags.mute_clears_display:
        display_kept = False
    elif warning_muted and warning_active:
        display_kept = True

    return HazardView(
        warning_active=warning_active,
        warning_muted=warning_muted,
        display_kept=display_kept,
        hazards=tuple(hazard_items),
        cautions=tuple(caution_items),
        caution_alert=caution_alert,
        link=OwnLink.LOST if show_outage else OwnLink.OK,
        preload_covers=preload_ok,
        catalog_incomplete=catalog_incomplete,
        fail_count=fail_count,
    )


@dataclass
class HazardCore:
    catalog: tuple[Area, ...]
    clock: Clock
    flags: HazardBrokenFlags = field(default_factory=HazardBrokenFlags)
    coverage: tuple[LatLon, ...] | None = None
    preloaded: bool = False
    catalog_incomplete: bool = True
    last_fix: Fix | None = None
    fail_count: int = 0
    last_success_at: int | None = None
    warning_muted: bool = False

    def mute_warning(self) -> None:
        self.warning_muted = True

    def tick(self, fix: Fix | None, comm_ok: bool = True) -> HazardView:
        now = self.clock.now()
        if fix is not None:
            self.last_fix = fix
        if comm_ok:
            self.fail_count = 0
            self.last_success_at = now
        else:
            self.fail_count += 1
        view = judge_hazard_view(
            self.last_fix,
            self.catalog,
            warning_muted=self.warning_muted,
            fail_count=self.fail_count,
            last_success_at=self.last_success_at,
            now=now,
            flags=self.flags,
            coverage=self.coverage,
            preloaded=self.preloaded,
            catalog_incomplete=self.catalog_incomplete,
        )
        return view

    def view(self) -> HazardView:
        return judge_hazard_view(
            self.last_fix,
            self.catalog,
            warning_muted=self.warning_muted,
            fail_count=self.fail_count,
            last_success_at=self.last_success_at,
            now=self.clock.now(),
            flags=self.flags,
            coverage=self.coverage,
            preloaded=self.preloaded,
            catalog_incomplete=self.catalog_incomplete,
        )