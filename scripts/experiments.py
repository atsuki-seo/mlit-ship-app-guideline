#!/usr/bin/env python3
from __future__ import annotations

import math
import random

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from proximity_spec.geo import distance_m, encode_geohash, heading_deg, neighbors, offset_m
from proximity_spec.hazard import (
    Area,
    AreaKind,
    HazardBrokenFlags,
    caution_entered,
    hazard_warning,
    preload_covers_fix,
)
from proximity_spec.hazard_scenarios import (
    HAZARD_HALF_N,
    HAZARD_WIDTH_E,
    caution_ring,
    coverage_disk,
    hazard_ring,
)
from proximity_spec.sim import SimInput, simulate
from proximity_spec.types import Fix, LatLon

TOKYO = LatLon(35.45, 139.75)


def experiment_neighbors() -> dict:
    own_only_miss = 0
    neighbor_miss = 0
    samples = 0
    cell = encode_geohash(TOKYO, 5)
    neigh = set(neighbors(cell))
    rng = random.Random(1)
    for _ in range(400):
        own = offset_m(TOKYO, rng.uniform(-2000, 2000), rng.uniform(-2000, 2000))
        bearing = rng.uniform(0, 2 * math.pi)
        other = offset_m(own, 1000 * math.cos(bearing), 1000 * math.sin(bearing))
        samples += 1
        own_cell = encode_geohash(own, 5)
        other_cell = encode_geohash(other, 5)
        if other_cell != own_cell:
            own_only_miss += 1
        if other_cell not in set(neighbors(own_cell)):
            neighbor_miss += 1
    return {
        "samples": samples,
        "own_cell_only_misses": own_only_miss,
        "nine_cell_misses": neighbor_miss,
        "tokyo_cell": cell,
        "tokyo_neighbors": len(neigh),
    }


def experiment_heading() -> dict:
    rng = random.Random(2)
    gps_err = []
    two_pt_err = []
    true_heading = 90.0
    for speed_kn in (2.0, 8.0, 20.0):
        step_m = speed_kn * 0.514 * 3
        for _ in range(200):
            p0 = TOKYO
            p1 = offset_m(TOKYO, 0, step_m)
            n0 = offset_m(p0, rng.uniform(-20, 20), rng.uniform(-20, 20))
            n1 = offset_m(p1, rng.uniform(-20, 20), rng.uniform(-20, 20))
            computed = heading_deg(n0, n1)
            gps = (true_heading + rng.uniform(-8, 8)) % 360
            def err(h):
                d = abs(h - true_heading) % 360
                return min(d, 360 - d)
            gps_err.append((speed_kn, err(gps)))
            two_pt_err.append((speed_kn, err(computed)))
    def mean_for(rows, speed):
        vals = [e for s, e in rows if s == speed]
        return sum(vals) / len(vals)
    return {
        "gps_mean_deg": {s: mean_for(gps_err, s) for s in (2.0, 8.0, 20.0)},
        "two_point_mean_deg": {s: mean_for(two_pt_err, s) for s in (2.0, 8.0, 20.0)},
    }


def experiment_stale_clock() -> dict:
    acquired = 0
    received = 10
    now = 18
    delay = received - acquired
    return {
        "delay_s": delay,
        "acquired_age_at_18": now - acquired,
        "received_age_at_18": now - received,
        "acquired_marks_stale_at_9": (now - acquired) >= 9,
        "received_marks_stale_at_9": (now - received) >= 9,
        "guideline_text": "他船の位置情報が９秒以上更新されなかった場合",
    }


def _hazard_area(ref: LatLon, west: float) -> Area:
    return Area("exp", AreaKind.HAZARD, hazard_ring(ref, west), "岩礁")


def _warn(fix: Fix, ref: LatLon, west: float, flags: HazardBrokenFlags | None = None) -> bool:
    return hazard_warning(fix, _hazard_area(ref, west), flags or HazardBrokenFlags())


def experiment_hazard() -> dict:
    ref = TOKYO
    west = 500.0
    mid_e = west + HAZARD_WIDTH_E / 2.0
    east_edge = west + HAZARD_WIDTH_E
    samples = {
        "ahead_400": _warn(Fix(offset_m(ref, 0, 100), 0, 12.0, 90.0), ref, west),
        "ahead_500": _warn(Fix(ref, 0, 12.0, 90.0), ref, west),
        "ahead_501": _warn(Fix(offset_m(ref, 0, -1), 0, 12.0, 90.0), ref, west + 1),
        "abeam_400": _warn(Fix(offset_m(ref, HAZARD_HALF_N + 400, mid_e), 0, 12.0, 90.0), ref, west),
        "astern_400": _warn(Fix(offset_m(ref, 0, east_edge + 400), 0, 12.0, 90.0), ref, west),
        "ahead_off_80": _warn(Fix(offset_m(ref, 80, 100), 0, 12.0, 90.0), ref, west),
        "ahead_off_150": _warn(Fix(offset_m(ref, 150, 100), 0, 12.0, 90.0), ref, west),
        "inside": _warn(Fix(offset_m(ref, 0, west + 30), 0, 12.0, 90.0), ref, west),
        "boundary_edge": _warn(Fix(offset_m(ref, 0, west), 0, 12.0, 90.0), ref, west),
    }
    good_count = sum(
        1 for k, v in samples.items() if v and k not in {"abeam_400", "astern_400", "ahead_501"}
    )
    radius_flags = HazardBrokenFlags(radius_only=True)
    return {
        "heading_lookahead_warn_hits": samples,
        "heading_lookahead_warn_count": sum(1 for v in samples.values() if v),
        "good_pattern_count": good_count,
        "radius_only_abeam_400": _warn(
            Fix(offset_m(ref, HAZARD_HALF_N + 400, mid_e), 0, 12.0, 90.0),
            ref,
            west,
            radius_flags,
        ),
        "slow_fallback_ahead_400": _warn(Fix(offset_m(ref, 0, 100), 0, 0.5, None), ref, west),
        "gps_heading_miss_of_200": _gps_heading_misses(ref, west),
        "prefetch_disk_3000_misses": _prefetch_misses(ref, 3000.0),
        "prefetch_disk_500_misses": _prefetch_misses(ref, 500.0),
        "caution_enter_outside_1m": caution_entered(
            Fix(offset_m(ref, 0, 199), 0, 12.0, 90.0),
            Area("cau", AreaKind.CAUTION, caution_ring(ref, 200.0, 30.0, 40.0), "交通量が多い海域"),
            HazardBrokenFlags(),
        ),
        "caution_enter_on_boundary": caution_entered(
            Fix(offset_m(ref, 0, 200), 0, 12.0, 90.0),
            Area("cau", AreaKind.CAUTION, caution_ring(ref, 200.0, 30.0, 40.0), "交通量が多い海域"),
            HazardBrokenFlags(),
        ),
        "caution_lookahead_50_before_enter": caution_entered(
            Fix(offset_m(ref, 0, 170), 0, 12.0, 90.0),
            Area("cau", AreaKind.CAUTION, caution_ring(ref, 200.0, 30.0, 40.0), "交通量が多い海域"),
            HazardBrokenFlags(caution_lookahead_50=True),
        ),
    }


def _gps_heading_misses(ref: LatLon, west: float) -> int:
    rng = random.Random(2)
    area = _hazard_area(ref, west)
    miss = 0
    for _ in range(200):
        heading = (90.0 + rng.uniform(-8, 8)) % 360
        if not hazard_warning(Fix(offset_m(ref, 0, 100), 0, 12.0, heading), area, HazardBrokenFlags()):
            miss += 1
    return miss


def _prefetch_misses(ref: LatLon, radius_m: float) -> int:
    coverage = coverage_disk(ref, radius_m)
    misses = 0
    east = 0.0
    while east <= 2500.0:
        fix = Fix(offset_m(ref, 0, east), 0, 12.0, 90.0)
        if not preload_covers_fix(fix, coverage, True):
            misses += 1
        east += 50.0
    return misses


def experiment_tick() -> dict:
    results = {}
    for tick in (3, 1, 0.5):
        if tick == 0.5:
            inp = SimInput(vessels=10, neighbors_avg=4, cells=3, seconds=60, tick_s=1, send_period_s=6)
            raw = simulate(inp)
            results[str(tick)] = {"messages": raw.messages, "note": "half-second modeled as 1-unit=0.5s with period 6"}
        else:
            inp = SimInput(vessels=10, neighbors_avg=4, cells=3, seconds=30, tick_s=int(tick), send_period_s=3)
            raw = simulate(inp)
            results[str(tick)] = {"messages": raw.messages, "ticks": raw.ticks}
    a = simulate(SimInput(vessels=10, neighbors_avg=4, cells=3, seconds=30, tick_s=1))
    b = simulate(SimInput(vessels=10, neighbors_avg=4, cells=3, seconds=30, tick_s=1))
    results["repeatable"] = a == b
    return results


def main() -> None:
    print("neighbors", experiment_neighbors())
    print("heading", experiment_heading())
    print("stale_clock", experiment_stale_clock())
    print("tick", experiment_tick())
    print("hazard", experiment_hazard())
    load = simulate(SimInput(vessels=10000, neighbors_avg=10, cells=200, seconds=30, tick_s=1))
    print("load_10k", load)


if __name__ == "__main__":
    main()
