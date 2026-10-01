"""
Banking Risk Analytics - Validation Engine
Applies strict banking data hygiene and domain validation rules.
Produces detailed row-by-row error logs and data quality metrics.
"""
from typing import Dict, List, Any, Tuple
import pandas as pd
import numpy as np

class ValidationError:
    def __init__(self, row_number: int, field: str, value: Any, reason: str):
        self.row_number = row_number
        self.field = field
        self.value = value
        self.reason = reason

    def to_dict(self) -> Dict[str, Any]:
        return {
            "row_number": self.row_number,
            "field": self.field,
            "value": str(self.value) if not pd.isna(self.value) else "None",
            "reason": self.reason
        }

def validate_dataset(df: pd.DataFrame, entity_type: str) -> Tuple[pd.DataFrame, pd.DataFrame, List[ValidationError], int]:
    """
    Validates a dataset against domain-specific banking rules.
    Returns: (valid_df, invalid_df, error_list, duplicate_count)
    """
    error_list: List[ValidationError] = []
    total_rows = len(df)
    
    # 1. Identify primary key based on entity
    pk_map = {
        "customers": "customer_id",
        "loans": "loan_id",
        "deposits": "deposit_id",
        "credit_cards": "card_id",
        "transactions": "transaction_id"
    }
    pk_col = pk_map.get(entity_type, None)

    # 2. Duplicate Detection
    duplicate_mask = pd.Series(False, index=df.index)
    if pk_col and pk_col in df.columns:
        duplicate_mask = df.duplicated(subset=[pk_col], keep="first")
        for idx in df[duplicate_mask].index:
            error_list.append(ValidationError(
                row_number=int(idx) + 1,
                field=pk_col,
                value=df.loc[idx, pk_col],
                reason=f"Duplicate primary key '{pk_col}'"
            ))

    invalid_mask = duplicate_mask.copy()

    # 3. Entity-Specific Rule Checks
    if entity_type == "customers":
        # Missing customer_id
        if "customer_id" in df.columns:
            m_id = df["customer_id"].isna() | (df["customer_id"].astype(str).str.strip() == "")
            for idx in df[m_id].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "customer_id", None, "Missing customer ID"))
                    invalid_mask.loc[idx] = True

        # Age bounds (18 - 100)
        if "age" in df.columns:
            age_series = pd.to_numeric(df["age"], errors="coerce")
            bad_age = age_series.isna() | (age_series < 18) | (age_series > 100)
            for idx in df[bad_age].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "age", df.loc[idx, "age"], "Age out of reasonable bounds (18-100)"))
                    invalid_mask.loc[idx] = True

        # Annual income (> 0)
        if "annual_income" in df.columns:
            inc_series = pd.to_numeric(df["annual_income"], errors="coerce")
            bad_inc = inc_series.isna() | (inc_series <= 0)
            for idx in df[bad_inc].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "annual_income", df.loc[idx, "annual_income"], "Annual income must be positive and non-null"))
                    invalid_mask.loc[idx] = True

    elif entity_type == "loans":
        # Loan amount (> 0)
        if "loan_amount" in df.columns:
            amt_series = pd.to_numeric(df["loan_amount"], errors="coerce")
            bad_amt = amt_series.isna() | (amt_series <= 0)
            for idx in df[bad_amt].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "loan_amount", df.loc[idx, "loan_amount"], "Negative or zero loan amount"))
                    invalid_mask.loc[idx] = True

        # Days past due (>= 0)
        if "days_past_due" in df.columns:
            dpd_series = pd.to_numeric(df["days_past_due"], errors="coerce")
            bad_dpd = dpd_series.isna() | (dpd_series < 0)
            for idx in df[bad_dpd].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "days_past_due", df.loc[idx, "days_past_due"], "Days past due cannot be negative"))
                    invalid_mask.loc[idx] = True

        # Date chronology (loan_end_date >= loan_start_date)
        if "loan_start_date" in df.columns and "loan_end_date" in df.columns:
            s_dates = pd.to_datetime(df["loan_start_date"], errors="coerce")
            e_dates = pd.to_datetime(df["loan_end_date"], errors="coerce")
            bad_dates = s_dates.isna() | e_dates.isna() | (e_dates < s_dates)
            for idx in df[bad_dates].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "loan_dates", f"Start: {df.loc[idx, 'loan_start_date']} End: {df.loc[idx, 'loan_end_date']}", "Invalid loan date chronological sequence"))
                    invalid_mask.loc[idx] = True

    elif entity_type == "credit_cards":
        # Credit limit (> 0)
        if "credit_limit" in df.columns:
            limit_series = pd.to_numeric(df["credit_limit"], errors="coerce")
            bad_limit = limit_series.isna() | (limit_series <= 0)
            for idx in df[bad_limit].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "credit_limit", df.loc[idx, "credit_limit"], "Credit limit must be greater than zero"))
                    invalid_mask.loc[idx] = True

        # Credit utilization (0 - 150%)
        if "utilization_ratio" in df.columns:
            util_series = pd.to_numeric(df["utilization_ratio"], errors="coerce")
            bad_util = util_series.isna() | (util_series < 0) | (util_series > 150.0)
            for idx in df[bad_util].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "utilization_ratio", df.loc[idx, "utilization_ratio"], "Invalid credit utilization (>150% or negative)"))
                    invalid_mask.loc[idx] = True

    elif entity_type == "deposits":
        # Balance (>= 0)
        if "balance" in df.columns:
            bal_series = pd.to_numeric(df["balance"], errors="coerce")
            bad_bal = bal_series.isna() | (bal_series < 0)
            for idx in df[bad_bal].index:
                if not invalid_mask.loc[idx]:
                    error_list.append(ValidationError(int(idx)+1, "balance", df.loc[idx, "balance"], "Negative deposit balance not allowed"))
                    invalid_mask.loc[idx] = True

    # Split into valid and invalid
    valid_df = df[~invalid_mask].copy()
    invalid_df = df[invalid_mask].copy()
    duplicate_count = int(duplicate_mask.sum())

    return valid_df, invalid_df, error_list, duplicate_count
