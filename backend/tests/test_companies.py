def test_create_and_get_company(client):
    payload = {
        "industry": "Technology",
        "company_size": "Mid (1k-9.9k)",
        "ai_investment_m": 5.5,
        "pilot_count": 4,
        "data_quality_score": 7.0,
        "change_mgmt_score": 6.0,
        "talent_score": 6.5,
        "process_redesign_score": 8.0,
        "exec_alignment_score": 7.5,
        "integration_depth_score": 6.0,
        "governance_score": 5.5,
        "culture_score": 6.0,
    }
    res = client.post("/api/v1/companies", json=payload)
    assert res.status_code == 201
    body = res.json()
    assert body["industry"] == "Technology"
    assert body["roi_pct"] is not None
    assert body["capability_tier"] in ["Lagging", "Experimenting", "Scaling", "High Performer"]

    company_id = body["id"]
    res2 = client.get(f"/api/v1/companies/{company_id}")
    assert res2.status_code == 200
    assert res2.json()["id"] == company_id


def test_list_companies_pagination(client):
    for i in range(3):
        client.post("/api/v1/companies", json={
            "industry": "Healthcare", "company_size": "Small (100-999)",
            "ai_investment_m": 2.0, "pilot_count": 2,
            "data_quality_score": 5, "change_mgmt_score": 5, "talent_score": 5,
            "process_redesign_score": 5, "exec_alignment_score": 5,
            "integration_depth_score": 5, "governance_score": 5, "culture_score": 5,
        })
    res = client.get("/api/v1/companies?page=1&page_size=2")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 3
    assert len(body["items"]) == 2


def test_get_company_404(client):
    res = client.get("/api/v1/companies/9999")
    assert res.status_code == 404


def test_update_company(client):
    res = client.post("/api/v1/companies", json={
        "industry": "Retail", "company_size": "Large (10k-49.9k)",
        "ai_investment_m": 3.0, "pilot_count": 5,
        "data_quality_score": 4, "change_mgmt_score": 4, "talent_score": 4,
        "process_redesign_score": 4, "exec_alignment_score": 4,
        "integration_depth_score": 4, "governance_score": 4, "culture_score": 4,
    })
    company_id = res.json()["id"]
    res2 = client.patch(f"/api/v1/companies/{company_id}", json={"process_redesign_score": 9.5})
    assert res2.status_code == 200
    assert res2.json()["process_redesign_score"] == 9.5


def test_delete_company(client):
    res = client.post("/api/v1/companies", json={
        "industry": "Energy", "company_size": "Small (100-999)",
        "ai_investment_m": 1.5, "pilot_count": 2,
        "data_quality_score": 3, "change_mgmt_score": 3, "talent_score": 3,
        "process_redesign_score": 3, "exec_alignment_score": 3,
        "integration_depth_score": 3, "governance_score": 3, "culture_score": 3,
    })
    company_id = res.json()["id"]
    res2 = client.delete(f"/api/v1/companies/{company_id}")
    assert res2.status_code == 204
    res3 = client.get(f"/api/v1/companies/{company_id}")
    assert res3.status_code == 404
