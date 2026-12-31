from proximity_warn.scenarios import SCENARIOS
from proximity_warn.types import BrokenFlags
from proximity_warn.scenarios import make_pair, fix_at, TOKYO
from proximity_warn.types import Trust


def test_guideline_scenarios_pass_on_memory_relay():
    failed = [name for name, fn in SCENARIOS.items() if not fn()]
    assert failed == []


def test_plaintext_relay_lets_admin_read_position():
    pair = make_pair(flags=BrokenFlags(plaintext_relay=True, admin_sees_position=True))
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    leaked = [obs for obs in pair.relay.admin_view() if obs.leaked_lat is not None]
    assert leaked


def test_stop_send_breaks_period():
    pair = make_pair(flags=BrokenFlags(stop_send=True))
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.clock.advance(3)
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    assert pair.relay.admin_view() == ()


def test_trust_stale_keeps_old_peer_trusted():
    pair = make_pair(flags=BrokenFlags(trust_stale=True))
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 400, 0))
    pair.clock.advance(3)
    pair.other.tick(fix_at(TOKYO, 0, 400, 3))
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    pair.clock.advance(9)
    view = pair.own.tick(fix_at(TOKYO, 0, 0, pair.clock.now()))
    assert any(p.trust == Trust.TRUSTED for p in view.peers)


def test_admin_sees_position_when_flag_set():
    pair = make_pair(flags=BrokenFlags(admin_sees_position=True))
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    assert any(obs.leaked_lat is not None for obs in pair.relay.admin_view())
