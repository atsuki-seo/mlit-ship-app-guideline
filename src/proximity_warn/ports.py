from __future__ import annotations

from typing import Protocol

from proximity_warn.types import AdminObservation, PublicPresence


class RelayPort(Protocol):
    def publish(self, presence: PublicPresence) -> None: ...

    def list_cells(self, cells: tuple[str, ...]) -> tuple[PublicPresence, ...]: ...

    def remove(self, cell: str, pseudonym: str) -> None: ...

    def admin_view(self) -> tuple[AdminObservation, ...]: ...
