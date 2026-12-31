from __future__ import annotations

import os

from google.cloud import firestore

from proximity_warn.types import AdminObservation, PublicPresence


def _to_doc(presence: PublicPresence) -> dict:
    payload = {
        "cell": presence.cell,
        "pseudonym": presence.pseudonym,
        "public_key": presence.public_key,
        "ciphertext": presence.ciphertext,
        "wrapped_keys": dict(presence.wrapped_keys),
        "updated_at": presence.updated_at,
    }
    if presence.plaintext_lat is not None:
        payload["plaintext_lat"] = presence.plaintext_lat
        payload["plaintext_lon"] = presence.plaintext_lon
        payload["plaintext_name"] = presence.plaintext_name
    return payload


def _from_doc(data: dict) -> PublicPresence:
    return PublicPresence(
        cell=data["cell"],
        pseudonym=data["pseudonym"],
        public_key=bytes(data["public_key"]),
        ciphertext=bytes(data["ciphertext"]),
        wrapped_keys={k: bytes(v) for k, v in data.get("wrapped_keys", {}).items()},
        updated_at=int(data["updated_at"]),
        plaintext_lat=data.get("plaintext_lat"),
        plaintext_lon=data.get("plaintext_lon"),
        plaintext_name=data.get("plaintext_name"),
    )


class FirestoreRelay:
    def __init__(self, project: str = "proximity-warning-spec") -> None:
        if not os.environ.get("FIRESTORE_EMULATOR_HOST"):
            raise RuntimeError("FIRESTORE_EMULATOR_HOST is required for this adapter run")
        self._client = firestore.Client(project=project)

    def _col(self, cell: str):
        return self._client.collection("cells").document(cell).collection("vessels")

    def publish(self, presence: PublicPresence) -> None:
        self._client.collection("cells").document(presence.cell).set({"id": presence.cell})
        self._col(presence.cell).document(presence.pseudonym).set(_to_doc(presence))

    def list_cells(self, cells: tuple[str, ...]) -> tuple[PublicPresence, ...]:
        found: list[PublicPresence] = []
        for cell in cells:
            for snap in self._col(cell).stream():
                found.append(_from_doc(snap.to_dict() or {}))
        return tuple(found)

    def remove(self, cell: str, pseudonym: str) -> None:
        self._col(cell).document(pseudonym).delete()

    def admin_view(self) -> tuple[AdminObservation, ...]:
        views: list[AdminObservation] = []
        for cell_doc in self._client.collection("cells").stream():
            for snap in self._col(cell_doc.id).stream():
                doc = _from_doc(snap.to_dict() or {})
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

    def wipe(self) -> None:
        for cell_doc in self._client.collection("cells").stream():
            for snap in self._col(cell_doc.id).stream():
                snap.reference.delete()
            cell_doc.reference.delete()
