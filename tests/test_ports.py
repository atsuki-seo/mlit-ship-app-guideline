from proximity_spec.scenarios import TOKYO, fix_at, make_pair
from proximity_warn.adapters.memory import MemoryRelay
from proximity_warn.adapters.scripted_position import ScriptedPositionSource


def test_scripted_position_source_can_drive_warn_at_500():
    relay = MemoryRelay()
    pair = make_pair(relay)
    own_source = ScriptedPositionSource()
    other_source = ScriptedPositionSource()
    own_source.push(fix_at(TOKYO, 0, 0, 0))
    other_source.push(fix_at(TOKYO, 0, 500, 0))
    pair.own.tick(None, source=own_source)
    pair.other.tick(None, source=other_source)
    pair.clock.advance(3)
    own_source.push(fix_at(TOKYO, 0, 0, 3))
    other_source.push(fix_at(TOKYO, 0, 500, 3))
    pair.own.tick(None, source=own_source)
    pair.other.tick(None, source=other_source)
    view = pair.own.tick(None, source=own_source)
    assert view.warning_active
    assert any(peer.warning and peer.distance_m <= 500.0 + 1.0 for peer in view.peers)


def test_memory_relay_still_warns_when_fix_is_passed_directly():
    pair = make_pair(MemoryRelay())
    pair.own.tick(fix_at(TOKYO, 0, 0, 0))
    pair.other.tick(fix_at(TOKYO, 0, 500, 0))
    pair.clock.advance(3)
    pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    pair.other.tick(fix_at(TOKYO, 0, 500, 3))
    view = pair.own.tick(fix_at(TOKYO, 0, 0, 3))
    assert view.warning_active
