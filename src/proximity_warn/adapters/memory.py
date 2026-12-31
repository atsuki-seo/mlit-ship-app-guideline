from __future__ import annotations

from proximity_warn.types import AdminObservation, PublicPresence


class MemoryRelay:
    def __init__(self) -> None:
        self._docs: dict[tuple[str, str], PublicPresence] = {}

    def publish(self, presence: PublicPresence) -> None:
        self._docs[(presence.cell, presence.pseudonym)] = presence

    def list_cells(self, cells: tuple[str, ...]) -> tuple[PublicPresence, ...]:
        wanted = set(cells)
        return tuple(doc for (cell, _), doc in self._docs.items() if cell in wanted)

    def remove(self, cell: str, pseudonym: str) -> None:
        self._docs.pop((cell, pseudonym), None)

    def admin_view(self) -> tuple[AdminObservation, ...]:
        views = []
        for doc in self._docs.values():
            views.append(
                AdminObservation(
                    cell=doc.cell,
                    pseudonym=doc.pseudonym,
                    public_key=doc.public_key,
                    ciphertext=doc.ciphertext,
                    updated_at=doc.updated_at,
                    leaked_lat=doc.plaintext_lat,
                    leaked_lon=doc.plaintext_lon,
                    leaked_name=doc.plaintext_name,
                )
            )
        return tuple(views)
