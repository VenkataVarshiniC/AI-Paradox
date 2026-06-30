def test_predict_roi(client):
    payload = {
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
    res = client.post("/api/v1/simulator/predict", json=payload)
    assert res.status_code == 200
    body = res.json()
    assert "predicted_roi" in body
    assert "predicted_tier" in body
    assert "gap_analysis" in body
    assert "recommendation" in body


def test_predict_low_scores_gives_lower_roi(client):
    low_payload = {
        "process_redesign_score": 1.0, "exec_alignment_score": 1.0,
        "change_mgmt_score": 1.0, "data_quality_score": 1.0, "talent_score": 1.0,
        "governance_score": 1.0, "culture_score": 1.0, "integration_depth_score": 1.0,
        "ai_investment_m": 5.0, "pilot_count": 6,
    }
    high_payload = {**low_payload,
        "process_redesign_score": 9.0, "exec_alignment_score": 9.0,
        "change_mgmt_score": 9.0, "data_quality_score": 9.0, "talent_score": 9.0,
    }
    res_low = client.post("/api/v1/simulator/predict", json=low_payload)
    res_high = client.post("/api/v1/simulator/predict", json=high_payload)
    assert res_low.json()["predicted_roi"] < res_high.json()["predicted_roi"]


def test_predict_invalid_score_out_of_range(client):
    payload = {
        "process_redesign_score": 15.0,  # invalid, > 10
        "exec_alignment_score": 5, "change_mgmt_score": 5, "data_quality_score": 5,
        "talent_score": 5, "ai_investment_m": 5, "pilot_count": 5,
    }
    res = client.post("/api/v1/simulator/predict", json=payload)
    assert res.status_code == 422
