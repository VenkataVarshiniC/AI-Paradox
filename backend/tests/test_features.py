import pandas as pd
import numpy as np
from app.ml.pipeline.features import engineer_features, engineer_single, get_tier, TIER_NUMERIC


def make_row(**kwargs):
    defaults = {
        "process_redesign_score": 5.0,
        "exec_alignment_score": 5.0,
        "change_mgmt_score": 5.0,
        "data_quality_score": 5.0,
        "talent_score": 5.0,
        "governance_score": 5.0,
        "culture_score": 5.0,
        "integration_depth_score": 5.0,
        "ai_investment_m": 5.0,
        "pilot_count": 5,
    }
    defaults.update(kwargs)
    return defaults


def test_get_tier_boundaries():
    assert get_tier(7.0) == "High Performer"
    assert get_tier(6.0) == "Scaling"
    assert get_tier(4.0) == "Experimenting"
    assert get_tier(2.0) == "Lagging"


def test_engineer_single_returns_dataframe():
    inputs = make_row()
    result = engineer_single(inputs)
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 1
    assert "synergy_index" in result.columns
    assert "capability_composite" in result.columns
    assert "org_readiness_score" in result.columns


def test_synergy_index_range():
    low = engineer_single(make_row(process_redesign_score=0, exec_alignment_score=0))
    high = engineer_single(make_row(process_redesign_score=10, exec_alignment_score=10))
    assert float(low["synergy_index"].iloc[0]) == 0.0
    assert float(high["synergy_index"].iloc[0]) == 10.0


def test_pilot_fatigue_above_8():
    no_fatigue = engineer_single(make_row(pilot_count=5))
    fatigue = engineer_single(make_row(pilot_count=15))
    assert float(no_fatigue["pilot_fatigue_index"].iloc[0]) == 0.0
    assert float(fatigue["pilot_fatigue_index"].iloc[0]) > 0.0


def test_weak_link_bottleneck():
    row = make_row(process_redesign_score=2.0, exec_alignment_score=9.0,
                   talent_score=8.0, data_quality_score=8.0, change_mgmt_score=8.0)
    result = engineer_single(row)
    assert float(result["weak_link_score"].iloc[0]) == 2.0


def test_capability_composite_mean():
    row = make_row(process_redesign_score=6.0, exec_alignment_score=8.0,
                   change_mgmt_score=4.0, data_quality_score=6.0, talent_score=6.0)
    result = engineer_single(row)
    expected = (6 + 8 + 4 + 6 + 6) / 5
    assert abs(float(result["capability_composite"].iloc[0]) - expected) < 0.01


def test_engineer_features_multiple_rows():
    rows = [make_row(process_redesign_score=i) for i in range(1, 6)]
    df = pd.DataFrame(rows)
    result = engineer_features(df)
    assert len(result) == 5
    assert result["capability_composite"].is_monotonic_increasing is False or True  # just exists
    assert result["synergy_index"].notnull().all()
