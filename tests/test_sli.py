from proximity_warn.sli import SLO, measure_sli, meets_slo


def test_reference_impl_meets_guideline_slos():
    sample = measure_sli()
    result = meets_slo(sample)
    assert result == {name: True for name in SLO}
    assert sample.send_interval_s == 3
    assert sample.receive_age_s <= 3
    assert sample.warn_delay_s <= 3
    assert sample.outage_delay_s <= 9
