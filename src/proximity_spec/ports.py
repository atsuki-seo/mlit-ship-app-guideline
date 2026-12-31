from __future__ import annotations

from typing import Protocol

from proximity_spec.types import AdminObservation, Fix, PublicPresence


class RelayPort(Protocol):
    def publish(self, presence: PublicPresence) -> None: ...

    def list_cells(self, cells: tuple[str, ...]) -> tuple[PublicPresence, ...]: ...

    def remove(self, cell: str, pseudonym: str) -> None: ...

    def admin_view(self) -> tuple[AdminObservation, ...]: ...


class PositionSource(Protocol):
    def latest(self) -> Fix | None: ...
