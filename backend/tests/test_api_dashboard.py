def test_dashboard_returns_expected_shape(client):
    response = client.get("/api/dashboard")
    assert response.status_code == 200
    body = response.json()
    assert set(body.keys()) == {"kpis", "workflow_comparison", "exception_queue", "pipeline_steps"}
    assert len(body["kpis"]) == 5
    assert len(body["pipeline_steps"]) == 7


def test_health_check(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_merchants_endpoint(client, db_session):
    from app import models

    db_session.add(
        models.Merchant(name="Zuri Traders", business_type="Retail", country="Kenya", currency="KES")
    )
    db_session.commit()

    response = client.get("/api/merchants")
    assert response.status_code == 200
    assert response.json()[0]["name"] == "Zuri Traders"
