SIM_PAYLOAD = {
    "process_redesign_score": 8.5,
    "exec_alignment_score": 8.0,
    "change_mgmt_score": 7.0,
    "data_quality_score": 7.5,
    "talent_score": 7.0,
    "governance_score": 6.0,
    "culture_score": 6.5,
    "integration_depth_score": 6.0,
    "ai_investment_m": 5.0,
    "pilot_count": 6,
}


def test_predict_returns_required_fields(client):
    res = client.post("/api/v1/simulator/predict", json=SIM_PAYLOAD)
    assert res.status_code == 200
    body = res.json()
    assert "predicted_roi" in body
    assert "predicted_tier" in body
    assert "roi_lower_80" in body
    assert "roi_upper_80" in body
    assert "gap_analysis" in body
    assert "recommendation" in body
    assert "peer_comparison" in body
    assert "benchmark" in body


def test_confidence_intervals_ordered(client):
    res = client.post("/api/v1/simulator/predict", json=SIM_PAYLOAD)
    body = res.json()
    assert body["roi_lower_95"] <= body["roi_lower_80"]
    assert body["roi_lower_80"] <= body["predicted_roi"]
    assert body["predicted_roi"] <= body["roi_upper_80"]
    assert body["roi_upper_80"] <= body["roi_upper_95"]


def test_high_scores_better_roi(client):
    low = {**SIM_PAYLOAD, "process_redesign_score": 1.0, "exec_alignment_score": 1.0}
    high = {**SIM_PAYLOAD, "process_redesign_score": 9.5, "exec_alignment_score": 9.5}
    r_low = client.post("/api/v1/simulator/predict", json=low).json()["predicted_roi"]
    r_high = client.post("/api/v1/simulator/predict", json=high).json()["predicted_roi"]
    assert r_high > r_low, f"Expected high scores to give higher ROI: {r_high} vs {r_low}"


def test_validation_rejects_out_of_range(client):
    bad = {**SIM_PAYLOAD, "process_redesign_score": 15.0}
    res = client.post("/api/v1/simulator/predict", json=bad)
    assert res.status_code == 422


def test_tier_assignment(client):
    # High scores → High Performer or Scaling
    high = {**SIM_PAYLOAD, "process_redesign_score": 9, "exec_alignment_score": 9,
            "change_mgmt_score": 9, "data_quality_score": 9, "talent_score": 9}
    res = client.post("/api/v1/simulator/predict", json=high)
    assert res.json()["predicted_tier"] in ["High Performer", "Scaling"]

    # Low scores → Lagging or Experimenting
    low = {**SIM_PAYLOAD, "process_redesign_score": 1, "exec_alignment_score": 1,
           "change_mgmt_score": 1, "data_quality_score": 1, "talent_score": 1}
    res2 = client.post("/api/v1/simulator/predict", json=low)
    assert res2.json()["predicted_tier"] in ["Lagging", "Experimenting"]
