import os

import pytest

from proximity_warn.adapters.firestore import FirestoreRelay
from proximity_warn.adapters.memory import MemoryRelay
from proximity_warn.scenarios import SCENARIOS, TOKYO, fix_at, make_pair


def _firestore_or_skip():
    if not os.environ.get("FIRESTORE_EMULATOR_HOST"):
        pytest.skip("FIRESTORE_EMULATOR_HOST is unset")
    relay = FirestoreRelay()
    relay.wipe()
    return relay


@pytest.mark.parametrize("name", sorted(SCENARIOS))
def test_memory_and_firestore_agree(name):
    memory_ok = SCENARIOS[name](MemoryRelay())
    firestore = _firestore_or_skip()
    firestore_ok = SCENARIOS[name](firestore)
    firestore.wipe()
    assert memory_ok is True
    assert firestore_ok is True
    assert memory_ok == firestore_ok


def test_firestore_document_hides_acquired_time_and_details():
    relay = _firestore_or_skip()
    pair = make_pair(relay)
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    docs = []
    for cell in relay._client.collection("cells").stream():
        for snap in relay._col(cell.id).stream():
            docs.append(snap.to_dict() or {})
    relay.wipe()
    assert docs
    allowed = {"cell", "pseudonym", "public_key", "ciphertext", "wrapped_keys", "updated_at"}
    for doc in docs:
        assert set(doc) <= allowed
        assert "acquired_at" not in doc
        assert "plaintext_lat" not in doc
        blob = bytes(doc["ciphertext"])
        assert b"own-boat" not in blob
        assert b"35.45" not in blob
