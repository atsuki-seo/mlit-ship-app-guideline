from __future__ import annotations

import json
from dataclasses import dataclass, field

from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

from proximity_spec.clock import Clock
from proximity_spec.crypto import (
    decrypt_payload,
    encrypt_payload,
    generate_identity,
    new_content_key,
    unwrap_key,
    wrap_key,
)
from proximity_spec.geo import distance_m, encode_geohash, heading_deg, neighbors
from proximity_spec.ports import PositionSource, RelayPort
from proximity_spec.types import (
    BrokenFlags,
    Fix,
    OwnLink,
    OwnView,
    PeerView,
    PublicPresence,
    Trust,
    VaultRecord,
    VesselSecrets,
)

WARN_M = 500.0
DISPLAY_M = 1000.0
SEND_PERIOD_S = 3
STALE_S = 9
FAIL_LIMIT = 3
VAULT_KEEP_S = 183 * 24 * 3600
SLOW_KN = 1.0


@dataclass
class PeerState:
    pseudonym: str
    fix: Fix
    received_at: int
    heading_deg: float | None


@dataclass
class VesselCore:
    relay: RelayPort
    clock: Clock
    secrets: VesselSecrets
    voyage_id: str
    flags: BrokenFlags = field(default_factory=BrokenFlags)
    subscribe_neighbors: bool = True
    heading_from_payload: bool = True
    stale_clock: str = "received"
    private_key: X25519PrivateKey = field(init=False)
    public_key: bytes = field(init=False)
    last_fix: Fix | None = None
    last_success_at: int | None = None
    fail_count: int = 0
    last_send_at: int | None = None
    warning_muted: bool = False
    peers: dict[str, PeerState] = field(default_factory=dict)
    vault: list[VaultRecord] = field(default_factory=list)
    cell: str | None = None

    def __post_init__(self) -> None:
        self.private_key, self.public_key = generate_identity()

    def mute_warning(self) -> None:
        self.warning_muted = True

    def hold_voyage(self) -> None:
        for record in self.vault:
            if record.voyage_id == self.voyage_id:
                record.held = True

    def expire_vault(self) -> None:
        now = self.clock.now()
        self.vault = [
            record
            for record in self.vault
            if record.held or now - record.recorded_at < VAULT_KEEP_S
        ]

    def tick(
        self,
        fix: Fix | None,
        send_ok: bool = True,
        recv_ok: bool = True,
        source: PositionSource | None = None,
    ) -> OwnView:
        now = self.clock.now()
        if fix is None and source is not None:
            fix = source.latest()
        if fix is not None:
            self.last_fix = fix
        if self.flags.stop_send:
            send_ok = False
        due = self.last_send_at is None or now - self.last_send_at >= SEND_PERIOD_S
        comm_failed = False
        if due:
            if send_ok and self.last_fix is not None:
                self._publish(self.last_fix, now)
                self.last_send_at = now
                self.fail_count = 0
                self.last_success_at = now
            else:
                comm_failed = True
                self.last_send_at = now
        if recv_ok:
            self._receive(now)
        else:
            comm_failed = True
        if comm_failed:
            self.fail_count += 1
        return self.view()

    def view(self) -> OwnView:
        now = self.clock.now()
        lost = self.fail_count >= FAIL_LIMIT or (
            self.last_success_at is not None and now - self.last_success_at >= STALE_S
        ) or (self.last_success_at is None and self.fail_count > 0 and now >= STALE_S)
        peers = []
        warning_active = False
        if self.last_fix is not None:
            for peer in self.peers.values():
                dist = distance_m(self.last_fix.position, peer.fix.position)
                stamp = peer.fix.acquired_at if self.stale_clock == "acquired" else peer.received_at
                stale = now - stamp >= STALE_S
                trust = Trust.TRUSTED if self.flags.trust_stale or not stale else Trust.UNRELIABLE
                display = dist <= DISPLAY_M
                warn = display and dist <= WARN_M and trust == Trust.TRUSTED and not lost
                warning_active = warning_active or warn
                heading = peer.heading_deg
                shown = display and not lost
                peers.append(
                    PeerView(
                        pseudonym=peer.pseudonym,
                        position=peer.fix.position,
                        heading_deg=heading,
                        distance_m=dist,
                        trust=Trust.UNRELIABLE if lost else trust,
                        warning=warn,
                        display=shown,
                    )
                )
        return OwnView(
            link=OwnLink.LOST if lost else OwnLink.OK,
            warning_active=warning_active,
            warning_muted=self.warning_muted,
            peers=tuple(peers),
            fail_count=self.fail_count,
            last_success_at=self.last_success_at,
        )

    def _publish(self, fix: Fix, now: int) -> None:
        cell = encode_geohash(fix.position, 5)
        if self.cell and self.cell != cell:
            self.relay.remove(self.cell, self.voyage_id)
        self.cell = cell
        payload = {
            "lat": fix.position.lat,
            "lon": fix.position.lon,
            "acquired_at": fix.acquired_at,
            "speed_kn": fix.speed_kn,
            "heading_deg": fix.heading_deg,
            "vessel_name": self.secrets.vessel_name,
            "registration": self.secrets.registration,
        }
        content_key = new_content_key()
        ciphertext = encrypt_payload(content_key, json.dumps(payload).encode())
        members = self.relay.list_cells(neighbors(cell) if self.subscribe_neighbors else (cell,))
        wrapped = {self.voyage_id: wrap_key(self.public_key, content_key)}
        for member in members:
            if member.pseudonym != self.voyage_id:
                wrapped[member.pseudonym] = wrap_key(member.public_key, content_key)
        presence = PublicPresence(
            cell=cell,
            pseudonym=self.voyage_id,
            public_key=self.public_key,
            ciphertext=ciphertext,
            wrapped_keys=wrapped,
            updated_at=now,
            plaintext_lat=fix.position.lat if self.flags.plaintext_relay or self.flags.admin_sees_position else None,
            plaintext_lon=fix.position.lon if self.flags.plaintext_relay or self.flags.admin_sees_position else None,
            plaintext_name=self.secrets.vessel_name if self.flags.plaintext_relay or self.flags.admin_sees_position else None,
        )
        self.relay.publish(presence)
        self.vault.append(
            VaultRecord(
                voyage_id=self.voyage_id,
                recorded_at=now,
                ciphertext=encrypt_payload(content_key, json.dumps(payload).encode()),
            )
        )

    def _receive(self, now: int) -> None:
        if self.last_fix is None or self.cell is None:
            return
        cells = neighbors(self.cell) if self.subscribe_neighbors else (self.cell,)
        previous = {key: peer.fix for key, peer in self.peers.items()}
        for presence in self.relay.list_cells(cells):
            if presence.pseudonym == self.voyage_id:
                continue
            wrapped = presence.wrapped_keys.get(self.voyage_id)
            if wrapped is None:
                continue
            try:
                content_key = unwrap_key(self.private_key, wrapped)
                payload = json.loads(decrypt_payload(content_key, presence.ciphertext))
            except Exception:
                continue
            from proximity_spec.types import LatLon

            position = LatLon(payload["lat"], payload["lon"])
            heading = payload.get("heading_deg")
            if not self.heading_from_payload:
                prior = previous.get(presence.pseudonym)
                heading = heading_deg(prior.position, position) if prior else None
            speed = payload.get("speed_kn")
            if speed is not None and speed < SLOW_KN:
                heading = None
            acquired_at = int(payload["acquired_at"])
            prior_peer = self.peers.get(presence.pseudonym)
            received_at = now
            if prior_peer is not None and prior_peer.fix.acquired_at == acquired_at:
                received_at = prior_peer.received_at
            self.peers[presence.pseudonym] = PeerState(
                pseudonym=presence.pseudonym,
                fix=Fix(
                    position=position,
                    acquired_at=acquired_at,
                    speed_kn=speed,
                    heading_deg=heading,
                ),
                received_at=received_at,
                heading_deg=heading,
            )
