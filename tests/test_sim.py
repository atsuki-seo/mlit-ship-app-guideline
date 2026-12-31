from proximity_warn.sim import SimInput, simulate


def test_same_input_same_counts():
    inp = SimInput(vessels=100, neighbors_avg=10, cells=20, seconds=30, tick_s=1)
    a = simulate(inp)
    b = simulate(inp)
    assert a == b
    assert a.messages == 100 * 11  # t=0,3,...,30
