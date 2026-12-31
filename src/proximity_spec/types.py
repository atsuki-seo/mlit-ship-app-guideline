from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping


class Trust(Enum):
    TRUSTED = "trusted"
    UNRELIABLE = "unreliable"


class OwnLink(Enum):
    OK = "ok"
    LOST = "lost"


@dataclass(frozen=True)
class LatLon:
    lat: float
    lon: float


@dataclass(frozen=True)
class Fix:
    position: LatLon
    acquired_at: int
    speed_kn: float | None = None
    heading_deg: float | None = None


@dataclass(frozen=True)
class VesselSecrets:
    vessel_name: str
    registration: str


@dataclass(frozen=True)
class PublicPresence:
    cell: str
    pseudonym: str
    public_key: bytes
    ciphertext: bytes
    wrapped_keys: Mapping[str, bytes]
    updated_at: int
    plaintext_lat: float | None = None
    plaintext_lon: float | None = None
    plaintext_name: str | None = None


@dataclass(frozen=True)
class AdminObservation:
    cell: str
    pseudonym: str
    public_key: bytes
    ciphertext: bytes
    updated_at: int
    leaked_lat: float | None = None
    leaked_lon: float | None = None
    leaked_name: str | None = None


@dataclass(frozen=True)
class PeerView:
    pseudonym: str
    position: LatLon
    heading_deg: float | None
    distance_m: float
    trust: Trust
    warning: bool
    display: bool


@dataclass(frozen=True)
class OwnView:
    link: OwnLink
    warning_active: bool
    warning_muted: bool
    peers: tuple[PeerView, ...]
    fail_count: int
    last_success_at: int | None


@dataclass
class VaultRecord:
    voyage_id: str
    recorded_at: int
    ciphertext: bytes
    held: bool = False


@dataclass
class BrokenFlags:
    plaintext_relay: bool = False
    stop_send: bool = False
    trust_stale: bool = False
    admin_sees_position: bool = False
