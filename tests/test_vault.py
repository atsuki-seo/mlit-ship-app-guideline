from proximity_spec.clock import FakeClock
from proximity_spec.core import VAULT_KEEP_S, VesselCore
from proximity_warn.adapters.memory import MemoryRelay
from proximity_warn.scenarios import TOKYO, fix_at
from proximity_spec.types import VesselSecrets


def test_vault_expires_unless_held():
    clock = FakeClock(0)
    core = VesselCore(
        relay=MemoryRelay(),
        clock=clock,
        secrets=VesselSecrets("own-boat", "REG"),
        voyage_id="voyage-own",
    )
    core.tick(fix_at(TOKYO, 0, 0, 0))
    assert len(core.vault) == 1
    clock.set(VAULT_KEEP_S)
    core.expire_vault()
    assert core.vault == []

    clock.set(0)
    core.last_send_at = None
    core.tick(fix_at(TOKYO, 0, 0, 0))
    core.hold_voyage()
    clock.set(VAULT_KEEP_S)
    core.expire_vault()
    assert len(core.vault) == 1
