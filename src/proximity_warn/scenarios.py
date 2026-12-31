from __future__ import annotations

from proximity_spec.scenarios import (
    CELL_EDGE_OTHER,
    CELL_EDGE_OWN,
    TOKYO,
    Pair,
    fix_at,
    make_pair as spec_make_pair,
)
from proximity_spec.scenarios import SCENARIOS as SPEC_SCENARIOS
from proximity_spec.ports import RelayPort
from proximity_spec.types import BrokenFlags
from proximity_warn.adapters.memory import MemoryRelay

__all__ = [
    "CELL_EDGE_OTHER",
    "CELL_EDGE_OWN",
    "TOKYO",
    "Pair",
    "SCENARIOS",
    "fix_at",
    "make_pair",
]


def make_pair(relay: RelayPort | None = None, flags: BrokenFlags | None = None) -> Pair:
    return spec_make_pair(relay or MemoryRelay(), flags)


def _bind(fn):
    def run(relay: RelayPort | None = None) -> bool:
        return fn(relay or MemoryRelay())

    run.__name__ = fn.__name__
    return run


SCENARIOS = {name: _bind(fn) for name, fn in SPEC_SCENARIOS.items()}
