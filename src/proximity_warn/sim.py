from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SimInput:
    vessels: int
    neighbors_avg: int
    cells: int
    seconds: int
    tick_s: int = 1
    send_period_s: int = 3
    subscribe_cells: int = 9


@dataclass(frozen=True)
class SimResult:
    messages: int
    subscribe_cells: int
    read_amplification: int
    wraps: int
    ticks: int


def simulate(inp: SimInput) -> SimResult:
    if inp.tick_s <= 0 or inp.send_period_s <= 0:
        raise ValueError("tick and send period must be positive")
    ticks = inp.seconds // inp.tick_s
    sends_per_vessel = 0
    t = 0
    last_send = -inp.send_period_s
    while t <= inp.seconds:
        if t - last_send >= inp.send_period_s:
            sends_per_vessel += 1
            last_send = t
        t += inp.tick_s
    messages = inp.vessels * sends_per_vessel
    subscribe_cells = inp.vessels * inp.subscribe_cells
    # each send is read by average neighbors
    reads = messages * inp.neighbors_avg
    wraps = messages * max(1, inp.neighbors_avg)
    return SimResult(
        messages=messages,
        subscribe_cells=subscribe_cells,
        read_amplification=reads,
        wraps=wraps,
        ticks=ticks,
    )
