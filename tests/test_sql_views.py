import pytest
from sqlalchemy import text
from backend.models.database import engine

def test_view_customer_risk_summary_exists():
    with engine.connect() as conn:
        res = conn.execute(text("SELECT COUNT(*) FROM v_customer_risk_summary")).scalar()
        assert res > 0

def test_view_loan_portfolio_risk_exists():
    with engine.connect() as conn:
        res = conn.execute(text("SELECT * FROM v_loan_portfolio_risk")).mappings().all()
        assert len(res) > 0
        for r in res:
            assert "loan_type" in r
            assert "delinquency_rate_pct" in r
            assert "default_rate_pct" in r

def test_view_delinquency_trends_exists():
    with engine.connect() as conn:
        res = conn.execute(text("SELECT * FROM v_delinquency_trends")).mappings().all()
        assert len(res) > 0
        buckets = [r["aging_bucket"] for r in res]
        assert any("Current" in b for b in buckets)

def test_view_credit_utilization_stress_exists():
    with engine.connect() as conn:
        res = conn.execute(text("SELECT * FROM v_credit_utilization_stress")).mappings().all()
        assert len(res) > 0

def test_view_executive_kpis_exists():
    with engine.connect() as conn:
        row = conn.execute(text("SELECT * FROM v_executive_kpi_summary")).mappings().first()
        assert row is not None
        assert row["total_customers"] > 0
        assert row["total_loan_exposure"] > 0
