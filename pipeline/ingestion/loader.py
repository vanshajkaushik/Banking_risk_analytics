"""
Banking Risk Analytics - Ingestion Module
Handles loading of CSV and Excel banking records with schema detection.
"""
from pathlib import Path
from typing import Dict, Any, Tuple
import pandas as pd

REQUIRED_SCHEMAS = {
    "customers": [
        "customer_id", "customer_code", "age", "gender", "occupation",
        "marital_status", "education", "city", "state", "branch_id",
        "annual_income", "employment_type", "account_tenure", "customer_since"
    ],
    "loans": [
        "loan_id", "customer_id", "loan_type", "loan_amount", "interest_rate",
        "loan_term", "loan_start_date", "loan_end_date", "monthly_installment",
        "outstanding_balance", "repayment_status", "days_past_due"
    ],
    "deposits": [
        "deposit_id", "customer_id", "account_type", "deposit_date",
        "deposit_amount", "balance", "interest_rate"
    ],
    "credit_cards": [
        "card_id", "customer_id", "card_type", "credit_limit", "current_balance",
        "available_credit", "utilization_ratio", "minimum_payment", "payment_amount",
        "payment_status", "statement_date"
    ],
    "transactions": [
        "transaction_id", "customer_id", "transaction_date", "transaction_type",
        "amount", "channel", "merchant_category"
    ]
}

def detect_entity_type(columns: list) -> str:
    """Detects which banking entity is represented by the column headers."""
    cols_set = {str(c).strip().lower() for c in columns}
    
    best_match = "unknown"
    highest_overlap = 0
    for entity, req_cols in REQUIRED_SCHEMAS.items():
        overlap = len(cols_set.intersection(set(req_cols)))
        if overlap > highest_overlap:
            highest_overlap = overlap
            best_match = entity
            
    if highest_overlap >= 3:
        return best_match
    return "unknown"

def load_file(file_path: Path) -> Tuple[pd.DataFrame, str]:
    """Loads CSV or Excel file and detects the banking entity type."""
    suffix = file_path.suffix.lower()
    if suffix in [".csv", ".txt"]:
        df = pd.read_csv(file_path, encoding="utf-8-sig")
    elif suffix in [".xlsx", ".xls"]:
        df = pd.read_excel(file_path)
    else:
        raise ValueError(f"Unsupported file extension: {suffix}")

    # Normalize column names: strip whitespace, lowercase
    df.columns = [str(col).strip().lower().replace(" ", "_") for col in df.columns]
    entity = detect_entity_type(df.columns.tolist())
    
    return df, entity
