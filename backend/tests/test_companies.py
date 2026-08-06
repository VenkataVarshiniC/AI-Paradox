COMPANY_PAYLOAD = {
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


def test_create_and_get(client):
    res = client.post("/api/v1/companies", json=COMPANY_PAYLOAD)
    assert res.status_code == 201
    body = res.json()
    assert body["industry"] == "Technology"
    assert body["capability_tier"] in ["Lagging", "Experimenting", "Scaling", "High Performer"]

    cid = body["id"]
    res2 = client.get(f"/api/v1/companies/{cid}")
    assert res2.status_code == 200
    assert res2.json()["id"] == cid


def test_list_pagination(client):
    for _ in range(5):
        client.post("/api/v1/companies", json=COMPANY_PAYLOAD)

    res = client.get("/api/v1/companies?page=1&page_size=3")
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 5
    assert len(body["items"]) == 3


def test_filter_by_tier(client):
    client.post("/api/v1/companies", json=COMPANY_PAYLOAD)
    res = client.get("/api/v1/companies?tier=Experimenting")
    assert res.status_code == 200


def test_update(client):
    res = client.post("/api/v1/companies", json=COMPANY_PAYLOAD)
    cid = res.json()["id"]
    res2 = client.patch(f"/api/v1/companies/{cid}", json={"process_redesign_score": 9.5})
    assert res2.status_code == 200
    assert res2.json()["process_redesign_score"] == 9.5


def test_delete(client):
    res = client.post("/api/v1/companies", json=COMPANY_PAYLOAD)
    cid = res.json()["id"]
    assert client.delete(f"/api/v1/companies/{cid}").status_code == 204
    assert client.get(f"/api/v1/companies/{cid}").status_code == 404


def test_404(client):
    assert client.get("/api/v1/companies/99999").status_code == 404
