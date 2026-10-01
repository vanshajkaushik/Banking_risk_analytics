import pytest
import pandas as pd
from pipeline.risk.scoring import (
    compute_customer_risk_vectorized,
    classify_risk_category,
    calculate_dti_score,
    calculate_utilization_score
)

def test_risk_category_classification():
    assert classify_risk_category(15.0) == "LOW RISK"
    assert classify_risk_category(29.9) == "LOW RISK"
    assert classify_risk_category(30.0) == "MEDIUM RISK"
    assert classify_risk_category(59.9) == "MEDIUM RISK"
    assert classify_risk_category(60.0) == "HIGH RISK"
    assert classify_risk_category(79.9) == "HIGH RISK"
    assert classify_risk_category(80.0) == "CRITICAL / REVIEW REQUIRED"
    assert classify_risk_category(95.0) == "CRITICAL / REVIEW REQUIRED"

def test_section_13_business_rule_high_earner_low_risk():
    """
    SECTION 13 RULE:
    High loan amount + high income + good repayment history must NOT be classified as high risk.
    """
    df_cust = pd.DataFrame([{
        "customer_id": "CUST_AFFLUENT",
        "customer_code": "BNK-001",
        "annual_income": 250000.0,
        "account_tenure": 8
    }])

    # Large mortgage ($800k) with flawless payment record
    df_loans = pd.DataFrame([{
        "loan_id": "L_AFFLUENT",
        "customer_id": "CUST_AFFLUENT",
        "loan_amount": 800000.0,
        "outstanding_balance": 750000.0,
        "monthly_installment": 3800.0,
        "days_past_due": 0,
        "default_flag": 0
    }])

    # Healthy deposits ($150k)
    df_dep = pd.DataFrame([{
        "deposit_id": "D_AFFLUENT",
        "customer_id": "CUST_AFFLUENT",
        "balance": 150000.0
    }])

    # High credit limit with low utilization ($5k drawn on $50k limit)
    df_cards = pd.DataFrame([{
        "card_id": "C_AFFLUENT",
        "customer_id": "CUST_AFFLUENT",
        "credit_limit": 50000.0,
        "current_balance": 5000.0,
        "minimum_payment": 150.0,
        "utilization_ratio": 10.0
    }])

    res = compute_customer_risk_vectorized(df_cust, df_loans, df_dep, df_cards)
    score = res.loc[0, "risk_score"]
    category = res.loc[0, "risk_category"]

    # Must be categorized as LOW RISK
    assert category == "LOW RISK", f"Expected LOW RISK, got {category} with score {score}"
    assert score < 30.0

def test_section_13_business_rule_stressed_borrower_high_risk():
    """
    SECTION 13 RULE:
    Moderate/Low income + high DTI + high utilization + delinquency must produce materially higher risk.
    """
    df_cust = pd.DataFrame([{
        "customer_id": "CUST_STRESSED",
        "customer_code": "BNK-002",
        "annual_income": 38000.0, # ~$3,166/month
        "account_tenure": 1
    }])

    # Multiple loans with 65 days past due
    df_loans = pd.DataFrame([
        {
            "loan_id": "L_STRESSED_1",
            "customer_id": "CUST_STRESSED",
            "loan_amount": 25000.0,
            "outstanding_balance": 24000.0,
            "monthly_installment": 1100.0,
            "days_past_due": 65,
            "default_flag": 0
        },
        {
            "loan_id": "L_STRESSED_2",
            "customer_id": "CUST_STRESSED",
            "loan_amount": 10000.0,
            "outstanding_balance": 9500.0,
            "monthly_installment": 450.0,
            "days_past_due": 35,
            "default_flag": 0
        }
    ])

    # Low deposits ($300)
    df_dep = pd.DataFrame([{
        "deposit_id": "D_STRESSED",
        "customer_id": "CUST_STRESSED",
        "balance": 300.0
    }])

    # Maxed-out credit card (92% utilization) with late payment
    df_cards = pd.DataFrame([{
        "card_id": "C_STRESSED",
        "customer_id": "CUST_STRESSED",
        "credit_limit": 5000.0,
        "current_balance": 4600.0,
        "minimum_payment": 200.0,
        "utilization_ratio": 92.0
    }])

    res = compute_customer_risk_vectorized(df_cust, df_loans, df_dep, df_cards)
    score = res.loc[0, "risk_score"]
    category = res.loc[0, "risk_category"]

    # Must be categorized as HIGH or CRITICAL
    assert category in ["HIGH RISK", "CRITICAL / REVIEW REQUIRED"], f"Expected HIGH/CRITICAL, got {category} with score {score}"
    assert score >= 60.0
