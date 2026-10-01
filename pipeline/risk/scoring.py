"""
Banking Risk Analytics - Customer Risk Scoring Engine
Implements multi-factor, non-linear risk calculations adhering to banking analytics standards.
"""
import numpy as np
import pandas as pd

def calculate_dti_score(dti_ratio: float) -> float:
    """Calculates component risk score (0-100) based on Debt-To-Income percentage."""
    if pd.isna(dti_ratio) or dti_ratio <= 0:
        return 5.0
    if dti_ratio < 25.0:
        return 10.0
    elif dti_ratio < 36.0:
        return 25.0
    elif dti_ratio < 45.0:
        return 45.0
    elif dti_ratio < 60.0:
        return 75.0
    else:
        return 100.0

def calculate_utilization_score(util_pct: float) -> float:
    """Calculates component risk score (0-100) based on Revolving Credit Utilization percentage."""
    if pd.isna(util_pct) or util_pct <= 0:
        return 5.0
    if util_pct < 20.0:
        return 5.0
    elif util_pct < 40.0:
        return 20.0
    elif util_pct < 60.0:
        return 45.0
    elif util_pct < 80.0:
        return 75.0
    else:
        return 100.0

def calculate_delinquency_score(max_dpd: int, has_default: int) -> float:
    """Calculates component risk score (0-100) based on delinquency severity and default flags."""
    if has_default == 1:
        return 100.0
    if max_dpd == 0:
        return 0.0
    elif max_dpd <= 30:
        return 35.0
    elif max_dpd <= 60:
        return 65.0
    elif max_dpd <= 90:
        return 85.0
    else:
        return 95.0

def calculate_stability_score(deposit_to_loan_ratio: float, account_tenure_years: int) -> float:
    """Calculates stability component score (0-100, where 0 is high stability, 100 is low stability)."""
    score = 40.0  # neutral baseline
    
    # Deposit cushion effect
    if deposit_to_loan_ratio >= 1.0:
        score -= 25.0
    elif deposit_to_loan_ratio >= 0.5:
        score -= 15.0
    elif deposit_to_loan_ratio < 0.1:
        score += 25.0
        
    # Account tenure effect
    if account_tenure_years >= 5:
        score -= 15.0
    elif account_tenure_years >= 2:
        score -= 5.0
    elif account_tenure_years < 1:
        score += 15.0
        
    return float(np.clip(score, 0.0, 100.0))

def classify_risk_category(risk_score: float) -> str:
    """Classifies risk score into standard reporting segments."""
    if risk_score < 30.0:
        return "LOW RISK"
    elif risk_score < 60.0:
        return "MEDIUM RISK"
    elif risk_score < 80.0:
        return "HIGH RISK"
    else:
        return "CRITICAL / REVIEW REQUIRED"

def compute_customer_risk_vectorized(df_customers: pd.DataFrame, 
                                     df_loans: pd.DataFrame, 
                                     df_deposits: pd.DataFrame, 
                                     df_cards: pd.DataFrame) -> pd.DataFrame:
    """
    Vectorized computation of customer-level financial metrics and composite risk scores.
    Adheres strictly to the multidimensional risk requirement:
    - High income + large loans + 0 delinquency = LOW RISK
    - Moderate income + high DTI + high utilization + delinquency = HIGH / CRITICAL
    """
    # 1. Aggregate Loans per Customer
    if not df_loans.empty:
        loan_agg = df_loans.groupby("customer_id").agg(
            total_loans=("loan_id", "count"),
            total_loan_exposure=("loan_amount", "sum"),
            total_outstanding_balance=("outstanding_balance", "sum"),
            max_days_past_due=("days_past_due", "max"),
            has_default=("default_flag", "max"),
            total_monthly_installment=("monthly_installment", "sum")
        ).reset_index()
    else:
        loan_agg = pd.DataFrame(columns=[
            "customer_id", "total_loans", "total_loan_exposure", 
            "total_outstanding_balance", "max_days_past_due", "has_default", "total_monthly_installment"
        ])

    # 2. Aggregate Deposits per Customer
    if not df_deposits.empty:
        deposit_agg = df_deposits.groupby("customer_id").agg(
            total_deposits=("deposit_id", "count"),
            total_deposit_balance=("balance", "sum")
        ).reset_index()
    else:
        deposit_agg = pd.DataFrame(columns=["customer_id", "total_deposits", "total_deposit_balance"])

    # 3. Aggregate Credit Cards per Customer
    if not df_cards.empty:
        card_agg = df_cards.groupby("customer_id").agg(
            total_cards=("card_id", "count"),
            total_credit_limit=("credit_limit", "sum"),
            total_credit_balance=("current_balance", "sum"),
            total_card_min_payment=("minimum_payment", "sum"),
            max_card_utilization=("utilization_ratio", "max"),
            avg_credit_utilization=("utilization_ratio", "mean")
        ).reset_index()
    else:
        card_agg = pd.DataFrame(columns=[
            "customer_id", "total_cards", "total_credit_limit", 
            "total_credit_balance", "total_card_min_payment", "max_card_utilization", "avg_credit_utilization"
        ])

    # 4. Merge all into Customers base
    merged = df_customers[["customer_id", "customer_code", "annual_income", "account_tenure"]].copy()
    merged = merged.merge(loan_agg, on="customer_id", how="left")
    merged = merged.merge(deposit_agg, on="customer_id", how="left")
    merged = merged.merge(card_agg, on="customer_id", how="left")

    # Fill NaNs with defaults
    merged["total_loans"] = merged["total_loans"].fillna(0).astype(int)
    merged["total_loan_exposure"] = merged["total_loan_exposure"].fillna(0.0).round(2)
    merged["total_outstanding_balance"] = merged["total_outstanding_balance"].fillna(0.0).round(2)
    merged["max_days_past_due"] = merged["max_days_past_due"].fillna(0).astype(int)
    merged["has_default"] = merged["has_default"].fillna(0).astype(int)
    merged["total_monthly_installment"] = merged["total_monthly_installment"].fillna(0.0)

    merged["total_deposits"] = merged["total_deposits"].fillna(0).astype(int)
    merged["total_deposit_balance"] = merged["total_deposit_balance"].fillna(0.0).round(2)

    merged["total_cards"] = merged["total_cards"].fillna(0).astype(int)
    merged["total_credit_limit"] = merged["total_credit_limit"].fillna(0.0).round(2)
    merged["total_credit_balance"] = merged["total_credit_balance"].fillna(0.0).round(2)
    merged["total_card_min_payment"] = merged["total_card_min_payment"].fillna(0.0)
    merged["avg_credit_utilization"] = merged["avg_credit_utilization"].fillna(0.0).round(2)

    # 5. Financial Indicators
    monthly_income = np.maximum(merged["annual_income"] / 12.0, 100.0)
    monthly_debt_obligations = merged["total_monthly_installment"] + merged["total_card_min_payment"]
    merged["monthly_debt_obligations"] = monthly_debt_obligations.round(2)

    # Debt-To-Income Ratio (DTI %)
    merged["debt_to_income_ratio"] = np.clip((monthly_debt_obligations / monthly_income) * 100.0, 0.0, 200.0).round(2)

    # Loan-To-Income Ratio
    merged["loan_to_income_ratio"] = np.clip(merged["total_outstanding_balance"] / np.maximum(merged["annual_income"], 1.0), 0.0, 20.0).round(2)

    # Deposit-To-Loan Ratio
    merged["deposit_to_loan_ratio"] = np.where(
        merged["total_outstanding_balance"] > 0,
        (merged["total_deposit_balance"] / np.maximum(merged["total_outstanding_balance"], 1.0)).round(2),
        10.0
    )

    # 6. Component Risk Scores
    dti_scores = np.vectorize(calculate_dti_score)(merged["debt_to_income_ratio"])
    util_scores = np.vectorize(calculate_utilization_score)(merged["avg_credit_utilization"])
    delinq_scores = np.vectorize(calculate_delinquency_score)(merged["max_days_past_due"], merged["has_default"])
    stability_scores = np.vectorize(calculate_stability_score)(merged["deposit_to_loan_ratio"], merged["account_tenure"])

    # 7. Composite Risk Formula (0 to 100)
    # Weights: 35% Delinquency, 25% DTI, 25% Utilization, 15% Stability
    raw_risk_score = (
        0.35 * delinq_scores +
        0.25 * dti_scores +
        0.25 * util_scores +
        0.15 * stability_scores
    )

    # If customer has no active loans and no credit cards, baseline low risk
    no_credit_mask = (merged["total_loans"] == 0) & (merged["total_cards"] == 0)
    raw_risk_score = np.where(no_credit_mask, 15.0, raw_risk_score)

    # Bound strictly between 0 and 100
    merged["risk_score"] = np.clip(raw_risk_score, 0.0, 100.0).round(2)
    merged["risk_category"] = np.vectorize(classify_risk_category)(merged["risk_score"])
    merged["last_calculated_at"] = pd.Timestamp.now()

    return merged
