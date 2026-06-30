def test_overview_empty_db(client):
    res = client.get("/api/v1/analytics/overview")
    assert res.status_code == 200
    body = res.json()
    assert body["total_companies"] == 0
    assert "feature_importance" in body
    assert len(body["feature_importance"]) > 0


def test_overview_with_companies(client):
    for _ in range(5):
        client.post("/api/v1/companies", json={
            "industry": "Technology", "company_size": "Mid (1k-9.9k)",
            "ai_investment_m": 4.0, "pilot_count": 5,
            "data_quality_score": 6, "change_mgmt_score": 6, "talent_score": 6,
            "process_redesign_score": 6, "exec_alignment_score": 6,
            "integration_depth_score": 6, "governance_score": 6, "culture_score": 6,
        })
    res = client.get("/api/v1/analytics/overview")
    body = res.json()
    assert body["total_companies"] == 5
    assert len(body["tier_stats"]) >= 1
    assert len(body["industry_stats"]) >= 1


def test_scatter_endpoint(client):
    client.post("/api/v1/companies", json={
        "industry": "Manufacturing", "company_size": "Small (100-999)",
        "ai_investment_m": 2.5, "pilot_count": 3,
        "data_quality_score": 5, "change_mgmt_score": 5, "talent_score": 5,
        "process_redesign_score": 5, "exec_alignment_score": 5,
        "integration_depth_score": 5, "governance_score": 5, "culture_score": 5,
    })
    res = client.get("/api/v1/analytics/scatter?x_axis=ai_investment_m")
    assert res.status_code == 200
    body = res.json()
    assert body["x_axis"] == "ai_investment_m"
    assert len(body["points"]) == 1
