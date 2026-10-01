import uuid
from typing import List, Dict, Any
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.models.database import get_db
from backend.schemas.schemas import ExecutiveKPIResponse, RiskAlert, AutomatedInsight
from pipeline.reporting.automation import calculate_time_reduction_metrics

router = APIRouter(prefix="/analytics", tags=["Risk Analytics & Intelligence"])

@router.get("/kpis")
def get_executive_kpis(db: Session = Depends(get_db)):
    """Executive Risk Overview KPIs & high-level portfolio health."""
    kpi_row = db.execute(text("SELECT * FROM v_executive_kpi_summary")).mappings().first()
    
    # Risk category distribution
    risk_dist_sql = """
        SELECT risk_category, COUNT(*) as count 
        FROM customer_risk_summary 
        GROUP BY risk_category
    """
    risk_dist_rows = db.execute(text(risk_dist_sql)).mappings().all()
    risk_dist = {r["risk_category"]: r["count"] for r in risk_dist_rows}

    # Loan type distribution
    loan_dist_rows = db.execute(text("SELECT * FROM v_loan_portfolio_risk")).mappings().all()
    
    # Delinquency buckets
    delinq_rows = db.execute(text("SELECT * FROM v_delinquency_trends")).mappings().all()

    # Credit utilization stress
    util_rows = db.execute(text("SELECT * FROM v_credit_utilization_stress")).mappings().all()

    data = dict(kpi_row) if kpi_row else {}
    data["risk_distribution"] = risk_dist
    data["loan_type_distribution"] = [dict(r) for r in loan_dist_rows]
    data["delinquency_buckets"] = [dict(r) for r in delinq_rows]
    data["credit_utilization_stress"] = [dict(r) for r in util_rows]
    return data

@router.get("/insights", response_model=List[AutomatedInsight])
def get_automated_insights(db: Session = Depends(get_db)):
    """
    Dynamically generates natural language risk insights calculated directly
    from real SQL aggregations across loans, deposits, credit cards, and customers.
    """
    insights = []

    # 1. High risk customer share
    kpi = db.execute(text("SELECT * FROM v_executive_kpi_summary")).mappings().first()
    if kpi and kpi["total_customers"]:
        tot_cust = kpi["total_customers"]
        high_risk_cnt = kpi["high_risk_customers_count"] or 0
        pct = round(100.0 * high_risk_cnt / tot_cust, 2)
        insights.append(AutomatedInsight(
            insight_id="INS_001",
            category="Customer Risk Concentration",
            title="Portfolio Risk Exposure",
            metric_headline=f"{pct}% High Risk",
            description=f"{pct}% of portfolio customers ({high_risk_cnt:,} accounts) fall into High Risk or Critical Review categories based on combined financial stress factors."
        ))

    # 2. Dominant Loan Exposure & Highest Delinquent Category
    loan_rows = db.execute(text("SELECT * FROM v_loan_portfolio_risk ORDER BY total_outstanding_balance DESC")).mappings().all()
    if loan_rows:
        top_exp = loan_rows[0]
        insights.append(AutomatedInsight(
            insight_id="INS_002",
            category="Loan Portfolio Exposure",
            title="Primary Exposure Concentration",
            metric_headline=f"${float(top_exp['total_outstanding_balance'])/1e6:.1f}M in {top_exp['loan_type']}s",
            description=f"{top_exp['loan_type']} accounts represent the single largest asset class with ${float(top_exp['total_outstanding_balance']):,.2f} in outstanding balance."
        ))
        
        # Sort by delinquency rate
        highest_delinq = sorted(loan_rows, key=lambda x: x["delinquency_rate_pct"], reverse=True)[0]
        insights.append(AutomatedInsight(
            insight_id="INS_003",
            category="Delinquency Risk",
            title="Highest Delinquency Asset Class",
            metric_headline=f"{highest_delinq['delinquency_rate_pct']}% in {highest_delinq['loan_type']}",
            description=f"{highest_delinq['loan_type']}s exhibit the elevated delinquency rate of {highest_delinq['delinquency_rate_pct']}%, with {highest_delinq['delinquent_loans_count']} active delinquent contracts."
        ))

    # 3. Credit Card Utilization Stress
    card_stress = db.execute(text("""
        SELECT COUNT(*) as high_util_count, ROUND(AVG(utilization_ratio), 2) as avg_util 
        FROM fact_credit_card WHERE utilization_ratio >= 75.0
    """)).mappings().first()
    if card_stress and card_stress["high_util_count"]:
        insights.append(AutomatedInsight(
            insight_id="INS_004",
            category="Credit Utilization",
            title="High Revolving Utilization Threshold",
            metric_headline=f"{card_stress['high_util_count']:,} Over-Utilized Cards",
            description=f"{card_stress['high_util_count']:,} cardholders have exhausted 75%+ of their revolving credit limit (averaging {card_stress['avg_util']}%), indicating heightened liquidity pressure."
        ))

    # 4. Deposit Coverage Cushion
    dep_cushion = db.execute(text("""
        SELECT 
            ROUND(SUM(total_deposit_balance) / NULLIF(SUM(total_outstanding_balance), 0) * 100.0, 1) as deposit_cushion_pct
        FROM customer_risk_summary WHERE total_loans > 0
    """)).scalar()
    if dep_cushion:
        insights.append(AutomatedInsight(
            insight_id="INS_005",
            category="Liquidity Buffer",
            title="Deposit-to-Loan Cushion",
            metric_headline=f"{dep_cushion}% Aggregate Coverage",
            description=f"Borrower deposit balances cover {dep_cushion}% of all active outstanding loan liabilities, providing a moderate liquidity backstop against portfolio losses."
        ))

    return insights

@router.get("/alerts", response_model=List[RiskAlert])
def get_risk_alerts(db: Session = Depends(get_db)):
    """
    Returns active analytical risk alerts prioritized by severity
    (CRITICAL REVIEW, HIGH, WATCH, INFO).
    """
    alerts = []
    
    # 1. Critical: Customer with Default or 90+ DPD and High Balance
    crit_sql = """
        SELECT c.customer_id, c.customer_code, s.risk_score, s.total_outstanding_balance, s.max_days_past_due
        FROM dim_customer c
        JOIN customer_risk_summary s ON c.customer_id = s.customer_id
        WHERE s.has_default = 1 OR s.max_days_past_due >= 90
        ORDER BY s.total_outstanding_balance DESC
        LIMIT 10
    """
    crit_rows = db.execute(text(crit_sql)).mappings().all()
    for r in crit_rows:
        alerts.append(RiskAlert(
            alert_id=f"ALT_{uuid.uuid4().hex[:6].upper()}",
            severity="CRITICAL REVIEW",
            category="Default / Severe Delinquency",
            customer_id=r["customer_id"],
            customer_name=f"Customer {r['customer_code']}",
            metric_name="Days Past Due",
            metric_value=float(r["max_days_past_due"]),
            threshold=90.0,
            message=f"Customer has {r['max_days_past_due']} DPD with outstanding loan exposure of ${float(r['total_outstanding_balance']):,.2f}."
        ))

    # 2. High: High Credit Card Utilization (>85%) and Late Payment Status
    high_sql = """
        SELECT c.customer_id, c.customer_code, cc.utilization_ratio, cc.current_balance
        FROM dim_customer c
        JOIN fact_credit_card cc ON c.customer_id = cc.customer_id
        WHERE cc.utilization_ratio >= 85.0 AND cc.payment_status = 'Late'
        ORDER BY cc.current_balance DESC
        LIMIT 10
    """
    high_rows = db.execute(text(high_sql)).mappings().all()
    for r in high_rows:
        alerts.append(RiskAlert(
            alert_id=f"ALT_{uuid.uuid4().hex[:6].upper()}",
            severity="HIGH",
            category="Revolving Credit Stress",
            customer_id=r["customer_id"],
            customer_name=f"Customer {r['customer_code']}",
            metric_name="Card Utilization %",
            metric_value=float(r["utilization_ratio"]),
            threshold=85.0,
            message=f"Credit card drawn to {r['utilization_ratio']}% (${float(r['current_balance']):,.2f}) with marked late payment status."
        ))

    # 3. Watch: Debt-To-Income > 55%
    watch_sql = """
        SELECT c.customer_id, c.customer_code, s.debt_to_income_ratio, s.annual_income
        FROM dim_customer c
        JOIN customer_risk_summary s ON c.customer_id = s.customer_id
        WHERE s.debt_to_income_ratio >= 55.0 AND s.max_days_past_due = 0
        ORDER BY s.debt_to_income_ratio DESC
        LIMIT 8
    """
    watch_rows = db.execute(text(watch_sql)).mappings().all()
    for r in watch_rows:
        alerts.append(RiskAlert(
            alert_id=f"ALT_{uuid.uuid4().hex[:6].upper()}",
            severity="WATCH",
            category="High Leverage",
            customer_id=r["customer_id"],
            customer_name=f"Customer {r['customer_code']}",
            metric_name="Debt-To-Income %",
            metric_value=float(r["debt_to_income_ratio"]),
            threshold=55.0,
            message=f"DTI at {r['debt_to_income_ratio']}% indicates high debt servicing burden relative to monthly income."
        ))

    # 4. Info: Rapid account expansion (multiple active loans)
    info_sql = """
        SELECT c.customer_id, c.customer_code, s.total_loans
        FROM dim_customer c
        JOIN customer_risk_summary s ON c.customer_id = s.customer_id
        WHERE s.total_loans >= 4
        LIMIT 5
    """
    info_rows = db.execute(text(info_sql)).mappings().all()
    for r in info_rows:
        alerts.append(RiskAlert(
            alert_id=f"ALT_{uuid.uuid4().hex[:6].upper()}",
            severity="INFO",
            category="Portfolio Concentration",
            customer_id=r["customer_id"],
            customer_name=f"Customer {r['customer_code']}",
            metric_name="Active Loans",
            metric_value=float(r["total_loans"]),
            threshold=4.0,
            message=f"Customer maintains {r['total_loans']} simultaneous active loan contracts."
        ))

    return alerts

@router.get("/demographics")
def get_demographic_patterns(db: Session = Depends(get_db)):
    """Demographic and occupational risk breakdown."""
    rows = db.execute(text("SELECT * FROM v_demographic_risk_patterns ORDER BY high_risk_percentage DESC LIMIT 30")).mappings().all()
    return {"demographic_patterns": [dict(r) for r in rows]}

@router.get("/time-reduction")
def get_time_reduction_analysis():
    """Automated reporting workflow analysis and 60% time reduction benchmark."""
    return calculate_time_reduction_metrics()
