import pytest
import pandas as pd
from pipeline.cleaning.cleaner import (
    clean_customers_dataframe, clean_loans_dataframe,
    clean_deposits_dataframe, clean_credit_cards_dataframe
)

def test_clean_customers_whitespace_and_casing():
    df = pd.DataFrame([
        {
            "customer_id": " cust_001 ",
            "customer_code": " bnk-101 ",
            "gender": " female ",
            "occupation": " SOFTWARE ENGINEER ",
            "city": " new york ",
            "state": " ny ",
            "age": "28",
            "annual_income": "85000.50",
            "account_tenure": "3"
        }
    ])
    cleaned = clean_customers_dataframe(df)
    assert cleaned.loc[0, "customer_id"] == "CUST_001"
    assert cleaned.loc[0, "customer_code"] == "BNK-101"
    assert cleaned.loc[0, "occupation"] == "Software Engineer"
    assert cleaned.loc[0, "city"] == "New York"
    assert cleaned.loc[0, "age"] == 28
    assert cleaned.loc[0, "annual_income"] == 85000.50

def test_clean_loans_defaults_and_dates():
    df = pd.DataFrame([
        {
            "loan_id": " loan_01 ",
            "customer_id": " cust_01 ",
            "loan_type": " mortgage ",
            "loan_amount": "-50000",
            "interest_rate": "4.5",
            "days_past_due": "95"
        }
    ])
    cleaned = clean_loans_dataframe(df)
    assert cleaned.loc[0, "loan_id"] == "LOAN_01"
    assert cleaned.loc[0, "customer_id"] == "CUST_01"
    assert cleaned.loc[0, "loan_type"] == "Mortgage"
    assert cleaned.loc[0, "loan_amount"] == 50000.0  # abs applied
    assert cleaned.loc[0, "default_flag"] == 1       # 95 DPD flagged as default

def test_clean_credit_cards_utilization_calc():
    df = pd.DataFrame([
        {
            "card_id": "CARD_1",
            "customer_id": "CUST_1",
            "credit_limit": 10000,
            "current_balance": 3500
        }
    ])
    cleaned = clean_credit_cards_dataframe(df)
    assert cleaned.loc[0, "available_credit"] == 6500.0
    assert cleaned.loc[0, "utilization_ratio"] == 35.0
