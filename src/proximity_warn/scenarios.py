from __future__ import annotations

from dataclasses import dataclass

from proximity_warn.adapters.memory import MemoryRelay
from proximity_warn.clock import FakeClock
from proximity_warn.core import VesselCore
from proximity_warn.geo import encode_geohash, offset_m
from proximity_warn.ports import RelayPort
from proximity_warn.types import BrokenFlags, Fix, LatLon, OwnLink, Trust, VesselSecrets

TOKYO = LatLon(35.45, 139.75)
# 東京付近の geohash 精度5セル xn73s の東端から 200m 手前と 200m 先。距離は約400m。
CELL_EDGE_OWN = offset_m(TOKYO, 0, 3430)
CELL_EDGE_OTHER = offset_m(TOKYO, 0, 3830)


@dataclass
class Pair:
    clock: FakeClock
    relay: RelayPort
    own: VesselCore
    other: VesselCore


def make_pair(relay: RelayPort | None = None, flags: BrokenFlags | None = None) -> Pair:
    clock = FakeClock(0)
    relay = relay or MemoryRelay()
    own = VesselCore(
        relay=relay,
        clock=clock,
        secrets=VesselSecrets("own-boat", "REG-OWN"),
        voyage_id="voyage-own",
        flags=flags or BrokenFlags(),
    )
    other = VesselCore(
        relay=relay,
        clock=clock,
        secrets=VesselSecrets("other-boat", "REG-OTHER"),
        voyage_id="voyage-other",
        flags=flags or BrokenFlags(),
    )
    return Pair(clock, relay, own, other)


def fix_at(origin: LatLon, north_m: float, east_m: float, t: int, heading: float = 90.0) -> Fix:
    return Fix(offset_m(origin, north_m, east_m), acquired_at=t, speed_kn=12.0, heading_deg=heading)


def run_warn_at_500(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 500, 0))
    pair.clock.advance(3)
    view = pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    pair.other.tick(fix_at(TOKYO, 0, 500, 3))
    view = pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    warned = any(p.warning and p.distance_m <= 500.0 + 1.0 for p in view.peers)
    return warned and view.warning_active


def run_no_warn_beyond_500(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 800, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 800, 3))
    view = pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    return (not view.warning_active) and any(p.display and p.distance_m > 500 for p in view.peers)


def run_display_1000(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 1000, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 1000, 3))
    view = pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    return any(p.display and p.heading_deg is not None for p in view.peers)


def run_display_across_cell(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    own_fix = Fix(CELL_EDGE_OWN, acquired_at=0, speed_kn=12.0, heading_deg=90.0)
    other_fix = Fix(CELL_EDGE_OTHER, acquired_at=0, speed_kn=12.0, heading_deg=90.0)
    if encode_geohash(CELL_EDGE_OWN, 5) == encode_geohash(CELL_EDGE_OTHER, 5):
        return False
    pair.own.tick(own_fix)
    pair.other.tick(other_fix)
    pair.clock.advance(3)
    pair.other.tick(Fix(CELL_EDGE_OTHER, acquired_at=3, speed_kn=12.0, heading_deg=90.0))
    view = pair.own.tick(Fix(CELL_EDGE_OWN, acquired_at=3, speed_kn=12.0, heading_deg=90.0))
    return any(p.display and p.distance_m <= 1000.0 for p in view.peers)


def run_mute_keeps_display(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 400, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 400, 3))
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    pair.own.mute_warning()
    view = pair.own.view()
    return (
        view.warning_muted
        and view.warning_active
        and any(p.display and p.warning for p in view.peers)
    )


def run_send_period(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    first = pair.own.last_send_at
    pair.clock.advance(3)
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    second = pair.own.last_send_at
    return first == 0 and second == 3


def run_own_outage(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 400, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 400, 3))
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    view = pair.own.view()
    for _ in range(3):
        pair.clock.advance(3)
        view = pair.own.tick(fix_at(TOKYO, 0, 0, pair.clock.now()), send_ok=False, recv_ok=False)
    hidden_or_marked = all((not p.display) or p.trust == Trust.UNRELIABLE for p in view.peers)
    return view.link == OwnLink.LOST and hidden_or_marked


def run_peer_stale(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 400, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 400, 3))
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    pair.clock.advance(9)
    view = pair.own.tick(fix_at(TOKYO, 0, 0, pair.clock.now()))
    return any(p.trust == Trust.UNRELIABLE for p in view.peers)


def run_payload_fields(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 400, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 400, 3))
    view = pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    pair.other.tick(fix_at(TOKYO, 0, 400, 3))
    if not view.peers or "voyage-own" not in pair.other.peers:
        return False
    peer = view.peers[0]
    return (
        peer.pseudonym == "voyage-other"
        and peer.position.lat != 0
        and peer.heading_deg is not None
        and pair.other.peers["voyage-own"].fix.acquired_at == 3
    )


def run_admin_cannot_read(relay: RelayPort | None = None) -> bool:
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    observations = pair.relay.admin_view()
    if not observations:
        return False
    for obs in observations:
        if obs.leaked_lat is not None or obs.leaked_lon is not None or obs.leaked_name is not None:
            return False
        blob = obs.ciphertext
        if b"own-boat" in blob or b"35.45" in blob:
            return False
        if not obs.cell or obs.updated_at is None:
            return False
        if hasattr(obs, "acquired_at"):
            return False
    return True


SCENARIOS = {
    "warn_at_500": run_warn_at_500,
    "no_warn_beyond_500": run_no_warn_beyond_500,
    "display_1000": run_display_1000,
    "display_across_cell": run_display_across_cell,
    "mute_keeps_display": run_mute_keeps_display,
    "send_period": run_send_period,
    "own_outage": run_own_outage,
    "peer_stale": run_peer_stale,
    "payload_fields": run_payload_fields,
    "admin_cannot_read": run_admin_cannot_read,
}
