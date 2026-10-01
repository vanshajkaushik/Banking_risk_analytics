import pytest
import pandas as pd
from pipeline.validation.validator import validate_dataset

def test_validate_customers_age_bounds():
    df = pd.DataFrame([
        {"customer_id": "CUST_001", "customer_code": "BNK-101", "age": 25, "annual_income": 60000},
        {"customer_id": "CUST_002", "customer_code": "BNK-102", "age": 14, "annual_income": 40000}, # Underage
        {"customer_id": "CUST_003", "customer_code": "BNK-103", "age": 125, "annual_income": 50000} # Overage
    ])
    valid_df, invalid_df, errors, dups = validate_dataset(df, "customers")
    assert len(valid_df) == 1
    assert len(invalid_df) == 2
    assert any("Age out of reasonable bounds" in e.reason for e in errors)

def test_validate_customers_positive_income():
    df = pd.DataFrame([
        {"customer_id": "CUST_001", "age": 30, "annual_income": 75000},
        {"customer_id": "CUST_002", "age": 40, "annual_income": -1000}, # Negative
        {"customer_id": "CUST_003", "age": 50, "annual_income": 0}       # Zero
    ])
    valid_df, invalid_df, errors, dups = validate_dataset(df, "customers")
    assert len(valid_df) == 1
    assert len(invalid_df) == 2
    assert any("Annual income must be positive" in e.reason for e in errors)

def test_validate_duplicate_records():
    df = pd.DataFrame([
        {"customer_id": "CUST_001", "age": 30, "annual_income": 50000},
        {"customer_id": "CUST_001", "age": 30, "annual_income": 50000}  # Duplicate ID
    ])
    valid_df, invalid_df, errors, dups = validate_dataset(df, "customers")
    assert len(valid_df) == 1
    assert dups == 1

def test_validate_loans_positive_amounts_and_dpd():
    df = pd.DataFrame([
        {"loan_id": "L1", "loan_amount": 10000, "days_past_due": 0, "loan_start_date": "2024-01-01", "loan_end_date": "2025-01-01"},
        {"loan_id": "L2", "loan_amount": -5000, "days_past_due": 0, "loan_start_date": "2024-01-01", "loan_end_date": "2025-01-01"}, # Negative amt
        {"loan_id": "L3", "loan_amount": 15000, "days_past_due": -5, "loan_start_date": "2024-01-01", "loan_end_date": "2025-01-01"}, # Negative DPD
        {"loan_id": "L4", "loan_amount": 20000, "days_past_due": 0, "loan_start_date": "2025-01-01", "loan_end_date": "2024-01-01"}  # End before start
    ])
    valid_df, invalid_df, errors, dups = validate_dataset(df, "loans")
    assert len(valid_df) == 1
    assert len(invalid_df) == 3

def test_validate_credit_cards_utilization_limit():
    df = pd.DataFrame([
        {"card_id": "C1", "credit_limit": 5000, "utilization_ratio": 45.0},
        {"card_id": "C2", "credit_limit": 5000, "utilization_ratio": 185.0}, # >150%
        {"card_id": "C3", "credit_limit": -1000, "utilization_ratio": 20.0}   # Negative limit
    ])
    valid_df, invalid_df, errors, dups = validate_dataset(df, "credit_cards")
    assert len(valid_df) == 1
    assert len(invalid_df) == 2
