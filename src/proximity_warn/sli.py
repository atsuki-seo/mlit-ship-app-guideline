from __future__ import annotations

from dataclasses import dataclass

from proximity_warn.adapters.memory import MemoryRelay
from proximity_warn.scenarios import TOKYO, fix_at, make_pair
from proximity_warn.types import OwnLink


@dataclass(frozen=True)
class SliSample:
    send_interval_s: float
    receive_age_s: float
    warn_delay_s: float
    outage_delay_s: float


SLO = {
    "send_interval_s": 3.0,
    "receive_age_s": 3.0,
    "warn_delay_s": 3.0,
    "outage_delay_s": 9.0,
}


def meets_slo(sample: SliSample) -> dict[str, bool]:
    return {
        "send_interval_s": sample.send_interval_s <= SLO["send_interval_s"],
        "receive_age_s": sample.receive_age_s <= SLO["receive_age_s"],
        "warn_delay_s": sample.warn_delay_s <= SLO["warn_delay_s"],
        "outage_delay_s": sample.outage_delay_s <= SLO["outage_delay_s"],
    }


def measure_sli() -> SliSample:
    pair = make_pair(MemoryRelay())
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    first = pair.own.last_send_at
    pair.clock.advance(3)
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    second = pair.own.last_send_at
    send_interval = float((second or 0) - (first or 0))

    pair = make_pair(MemoryRelay())
    pair.own.tick(fix_at(TOKYO, 0, 800, 0))
    pair.other.tick(fix_at(TOKYO, 0, 0, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 400, 3))
    view = pair.own.tick(fix_at(TOKYO, 0, 800, 3))
    receive_age = 0.0
    if pair.own.peers:
        peer = next(iter(pair.own.peers.values()))
        receive_age = float(pair.clock.now() - peer.received_at)
    warn_delay = 0.0 if view.warning_active else 99.0
    if not view.warning_active:
        pair.clock.advance(3)
        pair.other.tick(fix_at(TOKYO, 0, 400, 6))
        view = pair.own.tick(fix_at(TOKYO, 0, 800, 6))
        warn_delay = 3.0 if view.warning_active else 99.0

    pair = make_pair(MemoryRelay())
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    lost_at = None
    for step in range(1, 5):
        pair.clock.advance(3)
        view = pair.own.tick(fix_at(TOKYO, 0, 0, pair.clock.now()), send_ok=False, recv_ok=False)
        if view.link == OwnLink.LOST:
            lost_at = pair.clock.now()
            break
    outage_delay = float(lost_at if lost_at is not None else 99)
    return SliSample(
        send_interval_s=send_interval,
        receive_age_s=receive_age,
        warn_delay_s=warn_delay,
        outage_delay_s=outage_delay,
    )
