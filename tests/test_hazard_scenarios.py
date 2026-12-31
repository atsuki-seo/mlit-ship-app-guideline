from proximity_spec.hazard_scenarios import BROKEN_SCENARIOS, SCENARIOS


def test_hazard_good_scenarios():
    failed = [name for name, fn in SCENARIOS.items() if not fn()]
    assert failed == []


def test_hazard_broken_variants_fail_matching_good():
    assert SCENARIOS["no_warn_abeam_400"]()
    assert BROKEN_SCENARIOS["radius_only_warns_abeam"]()

    assert SCENARIOS["no_caution_before_enter"]()
    assert BROKEN_SCENARIOS["caution_lookahead_50_before_enter"]()

    assert SCENARIOS["mute_keeps_hazard_display"]()
    assert BROKEN_SCENARIOS["mute_clears_display_while_approaching"]()