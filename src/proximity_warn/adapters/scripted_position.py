from __future__ import annotations

from proximity_spec.types import Fix


class ScriptedPositionSource:
    def __init__(self) -> None:
        self._fix: Fix | None = None

    def push(self, fix: Fix | None) -> None:
        self._fix = fix

    def latest(self) -> Fix | None:
        return self._fix
