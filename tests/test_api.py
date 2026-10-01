import pytest
from fastapi.testclient import TestClient
from backend.main import app

@pytest.fixture
def client():
    return TestClient(app)

def test_health_check(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_get_executive_kpis(client):
    res = client.get("/api/analytics/kpis")
    assert res.status_code == 200
    data = res.json()
    assert "total_customers" in data
    assert "total_loan_exposure" in data
    assert "risk_distribution" in data
    assert "loan_type_distribution" in data

def test_get_automated_insights(client):
    res = client.get("/api/analytics/insights")
    assert res.status_code == 200
    insights = res.json()
    assert isinstance(insights, list)
    assert len(insights) > 0
    assert "title" in insights[0]

def test_get_customers_pagination(client):
    res = client.get("/api/customers?page=1&limit=10")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] > 0
    assert len(data["items"]) == 10

def test_manual_customer_creation(client):
    payload = {
        "customer_code": "BNK-TEST-999",
        "age": 35,
        "gender": "Female",
        "occupation": "Financial Analyst",
        "marital_status": "Married",
        "education": "Master's",
        "city": "Boston",
        "state": "MA",
        "branch_id": "BR_003",
        "annual_income": 95000.0,
        "employment_type": "Full-Time",
        "account_tenure": 5,
        "customer_since": "2021-06-01",
        "status": "Active"
    }
    res = client.post("/api/records/customer", json=payload)
    assert res.status_code in [200, 400] # 400 if already created in previous run
