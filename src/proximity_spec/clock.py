from __future__ import annotations

from typing import Protocol


class Clock(Protocol):
    def now(self) -> int: ...


class FakeClock:
    def __init__(self, start: int = 0) -> None:
        self._now = start

    def now(self) -> int:
        return self._now

    def advance(self, seconds: int) -> None:
        self._now += seconds

    def set(self, value: int) -> None:
        self._now = value
