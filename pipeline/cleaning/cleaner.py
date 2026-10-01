"""
Banking Risk Analytics - Cleaning & Sanitization Engine
Vectorized string normalization, casing standardization, deduplication, and type casting.
"""
from typing import Dict, Any
import pandas as pd
import numpy as np

def clean_customers_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Vectorized cleaning of customer demographic and profile records."""
    cleaned = df.copy()
    
    # 1. ID normalization (always uppercase trimmed)
    for col in ["customer_id", "customer_code", "branch_id"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.upper()

    # 2. String normalization & casing
    categorical_cols = ["gender", "occupation", "marital_status", "education", "city", "state", "employment_type", "status"]
    for col in categorical_cols:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.title()

    # 3. Numeric Casting & Bounds
    if "age" in cleaned.columns:
        cleaned["age"] = pd.to_numeric(cleaned["age"], errors="coerce").fillna(35).astype(int)
    if "annual_income" in cleaned.columns:
        cleaned["annual_income"] = pd.to_numeric(cleaned["annual_income"], errors="coerce").fillna(55000.0).round(2)
    if "account_tenure" in cleaned.columns:
        cleaned["account_tenure"] = pd.to_numeric(cleaned["account_tenure"], errors="coerce").fillna(1).astype(int)

    # 4. Dates
    if "customer_since" in cleaned.columns:
        cleaned["customer_since"] = pd.to_datetime(cleaned["customer_since"], errors="coerce").dt.date

    # 5. Deduplication by primary key
    if "customer_id" in cleaned.columns:
        cleaned = cleaned.drop_duplicates(subset=["customer_id"], keep="first")

    return cleaned

def clean_loans_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Vectorized cleaning of loan contracts."""
    cleaned = df.copy()
    
    # IDs uppercase
    for col in ["loan_id", "customer_id"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.upper()

    # Categorical title case
    for col in ["loan_type", "repayment_status"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.title()

    # Numerics
    if "loan_amount" in cleaned.columns:
        cleaned["loan_amount"] = pd.to_numeric(cleaned["loan_amount"], errors="coerce").fillna(10000.0).abs().round(2)
    if "interest_rate" in cleaned.columns:
        cleaned["interest_rate"] = pd.to_numeric(cleaned["interest_rate"], errors="coerce").fillna(8.5).round(2)
    if "loan_term" in cleaned.columns:
        cleaned["loan_term"] = pd.to_numeric(cleaned["loan_term"], errors="coerce").fillna(36).astype(int)
    if "monthly_installment" in cleaned.columns:
        cleaned["monthly_installment"] = pd.to_numeric(cleaned["monthly_installment"], errors="coerce").fillna(300.0).round(2)
    if "outstanding_balance" in cleaned.columns:
        cleaned["outstanding_balance"] = pd.to_numeric(cleaned["outstanding_balance"], errors="coerce").fillna(5000.0).abs().round(2)
    if "days_past_due" in cleaned.columns:
        cleaned["days_past_due"] = pd.to_numeric(cleaned["days_past_due"], errors="coerce").fillna(0).abs().astype(int)
        cleaned["default_flag"] = (cleaned["days_past_due"] >= 90).astype(int)

    # Dates
    if "loan_start_date" in cleaned.columns:
        cleaned["loan_start_date"] = pd.to_datetime(cleaned["loan_start_date"], errors="coerce").dt.date
    if "loan_end_date" in cleaned.columns:
        cleaned["loan_end_date"] = pd.to_datetime(cleaned["loan_end_date"], errors="coerce").dt.date

    # Deduplication
    if "loan_id" in cleaned.columns:
        cleaned = cleaned.drop_duplicates(subset=["loan_id"], keep="first")
    return cleaned

def clean_deposits_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Vectorized cleaning of deposit accounts."""
    cleaned = df.copy()
    
    for col in ["deposit_id", "customer_id"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.upper()

    for col in ["account_type", "account_status"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.title()

    if "deposit_amount" in cleaned.columns:
        cleaned["deposit_amount"] = pd.to_numeric(cleaned["deposit_amount"], errors="coerce").fillna(500.0).abs().round(2)
    if "balance" in cleaned.columns:
        cleaned["balance"] = pd.to_numeric(cleaned["balance"], errors="coerce").fillna(1500.0).abs().round(2)
    if "interest_rate" in cleaned.columns:
        cleaned["interest_rate"] = pd.to_numeric(cleaned["interest_rate"], errors="coerce").fillna(1.5).round(2)
    if "deposit_date" in cleaned.columns:
        cleaned["deposit_date"] = pd.to_datetime(cleaned["deposit_date"], errors="coerce").dt.date

    if "deposit_id" in cleaned.columns:
        cleaned = cleaned.drop_duplicates(subset=["deposit_id"], keep="first")
    return cleaned

def clean_credit_cards_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Vectorized cleaning of credit card revolving accounts."""
    cleaned = df.copy()
    
    for col in ["card_id", "customer_id"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.upper()

    for col in ["card_type", "payment_status"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.title()

    if "credit_limit" in cleaned.columns:
        cleaned["credit_limit"] = pd.to_numeric(cleaned["credit_limit"], errors="coerce").fillna(5000.0).abs().round(2)
    if "current_balance" in cleaned.columns:
        cleaned["current_balance"] = pd.to_numeric(cleaned["current_balance"], errors="coerce").fillna(500.0).abs().round(2)
    
    if "credit_limit" in cleaned.columns and "current_balance" in cleaned.columns:
        cleaned["available_credit"] = np.maximum(0.0, cleaned["credit_limit"] - cleaned["current_balance"]).round(2)
        cleaned["utilization_ratio"] = np.clip((cleaned["current_balance"] / np.maximum(cleaned["credit_limit"], 1.0)) * 100.0, 0.0, 150.0).round(2)
    
    if "minimum_payment" in cleaned.columns:
        cleaned["minimum_payment"] = pd.to_numeric(cleaned["minimum_payment"], errors="coerce").fillna(35.0).round(2)
    if "payment_amount" in cleaned.columns:
        cleaned["payment_amount"] = pd.to_numeric(cleaned["payment_amount"], errors="coerce").fillna(50.0).round(2)
    if "statement_date" in cleaned.columns:
        cleaned["statement_date"] = pd.to_datetime(cleaned["statement_date"], errors="coerce").dt.date

    if "card_id" in cleaned.columns:
        cleaned = cleaned.drop_duplicates(subset=["card_id"], keep="first")
    return cleaned

def clean_transactions_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Vectorized cleaning of banking transactions."""
    cleaned = df.copy()
    
    for col in ["transaction_id", "customer_id"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.upper()

    for col in ["transaction_type", "channel", "merchant_category", "transaction_status"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype(str).str.strip().str.title()

    if "amount" in cleaned.columns:
        cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce").fillna(25.0).abs().round(2)
    if "transaction_date" in cleaned.columns:
        cleaned["transaction_date"] = pd.to_datetime(cleaned["transaction_date"], errors="coerce").dt.date
        
    if "transaction_id" in cleaned.columns:
        cleaned = cleaned.drop_duplicates(subset=["transaction_id"], keep="first")
    return cleaned
