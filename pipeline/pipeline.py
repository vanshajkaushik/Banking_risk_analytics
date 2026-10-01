"""
Banking Risk Analytics - Master ETL & Risk Orchestration Pipeline
Coordinates Ingestion -> Validation -> Cleaning -> Feature Engineering -> Risk Calculation -> DB Load -> Power BI Export
"""
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd

# Add project root to sys.path
sys_path = Path(__file__).resolve().parent.parent
if str(sys_path) not in sys.path:
    sys.path.insert(0, str(sys_path))

from backend.config import settings
from backend.models.database import init_db
from pipeline.ingestion.loader import load_file
from pipeline.validation.validator import validate_dataset
from pipeline.cleaning.cleaner import (
    clean_customers_dataframe, clean_loans_dataframe,
    clean_deposits_dataframe, clean_credit_cards_dataframe,
    clean_transactions_dataframe
)
from pipeline.risk.scoring import compute_customer_risk_vectorized
from pipeline.database.loader import (
    bulk_insert_dataframe, clear_all_data,
    log_pipeline_run, log_data_quality_report
)
from pipeline.reporting.automation import export_powerbi_marts

def run_pipeline(clean_run: bool = True) -> dict:
    """Executes the complete end-to-end banking risk analytics pipeline."""
    run_id = f"RUN_{int(time.time())}_{uuid.uuid4().hex[:6]}"
    start_time = time.time()
    started_at = datetime.now(timezone.utc)
    
    print("============================================================")
    print(f"STARTING BANKING RISK PIPELINE: {run_id}")
    print("============================================================")
    
    # 1. Initialize DB schema and views
    print("[1/8] Initializing database schema, indexes, and views...")
    init_db()
    if clean_run:
        clear_all_data()

    raw_dir = Path(settings.DATA_RAW_DIR)
    processed_dir = Path(settings.DATA_PROCESSED_DIR)

    # 2. Ingest Dimensions
    print("[2/8] Loading dimensional hierarchies...")
    dim_files = [
        ("dim_geography.csv", "dim_geography"),
        ("dim_branch.csv", "dim_branch"),
        ("dim_occupation.csv", "dim_occupation"),
        ("dim_date.csv", "dim_date")
    ]
    for fn, tbl in dim_files:
        p = processed_dir / fn
        if p.exists():
            df_dim = pd.read_csv(p)
            bulk_insert_dataframe(df_dim, tbl)
            print(f"  -> Loaded {len(df_dim):,} records into {tbl}")

    # 3. Ingest & Validate Customers
    print("[3/8] Ingesting & validating Customer raw records...")
    df_raw_cust, _ = load_file(raw_dir / "customers_raw.csv")
    valid_cust, invalid_cust, cust_errors, cust_dups = validate_dataset(df_raw_cust, "customers")
    print(f"  -> Total: {len(df_raw_cust):,} | Valid: {len(valid_cust):,} | Duplicates: {cust_dups:,} | Invalid: {len(invalid_cust):,}")
    log_data_quality_report(
        "customers_raw.csv", len(df_raw_cust), len(valid_cust), cust_dups, len(invalid_cust),
        f"Sample errors: {[e.to_dict() for e in cust_errors[:10]]}"
    )
    clean_cust = clean_customers_dataframe(valid_cust)
    bulk_insert_dataframe(clean_cust, "dim_customer")

    # 4. Ingest & Validate Loans
    print("[4/8] Ingesting & validating Loan contracts...")
    df_raw_loans, _ = load_file(raw_dir / "loans_raw.csv")
    valid_loans, invalid_loans, loan_errors, loan_dups = validate_dataset(df_raw_loans, "loans")
    print(f"  -> Total: {len(df_raw_loans):,} | Valid: {len(valid_loans):,} | Duplicates: {loan_dups:,} | Invalid: {len(invalid_loans):,}")
    log_data_quality_report(
        "loans_raw.csv", len(df_raw_loans), len(valid_loans), loan_dups, len(invalid_loans),
        f"Sample errors: {[e.to_dict() for e in loan_errors[:10]]}"
    )
    clean_loans = clean_loans_dataframe(valid_loans)
    # Ensure FK constraint: only include loans for known customers
    clean_loans = clean_loans[clean_loans["customer_id"].isin(clean_cust["customer_id"])]
    bulk_insert_dataframe(clean_loans, "fact_loan")

    # 5. Ingest & Validate Deposits
    print("[5/8] Ingesting & validating Deposit accounts...")
    df_raw_dep, _ = load_file(raw_dir / "deposits_raw.csv")
    valid_dep, invalid_dep, dep_errors, dep_dups = validate_dataset(df_raw_dep, "deposits")
    print(f"  -> Total: {len(df_raw_dep):,} | Valid: {len(valid_dep):,} | Duplicates: {dep_dups:,} | Invalid: {len(invalid_dep):,}")
    log_data_quality_report(
        "deposits_raw.csv", len(df_raw_dep), len(valid_dep), dep_dups, len(invalid_dep),
        f"Sample errors: {[e.to_dict() for e in dep_errors[:10]]}"
    )
    clean_dep = clean_deposits_dataframe(valid_dep)
    clean_dep = clean_dep[clean_dep["customer_id"].isin(clean_cust["customer_id"])]
    bulk_insert_dataframe(clean_dep, "fact_deposit")

    # 6. Ingest & Validate Credit Cards
    print("[6/8] Ingesting & validating Credit Card portfolios...")
    df_raw_cards, _ = load_file(raw_dir / "credit_cards_raw.csv")
    valid_cards, invalid_cards, card_errors, card_dups = validate_dataset(df_raw_cards, "credit_cards")
    print(f"  -> Total: {len(df_raw_cards):,} | Valid: {len(valid_cards):,} | Duplicates: {card_dups:,} | Invalid: {len(invalid_cards):,}")
    log_data_quality_report(
        "credit_cards_raw.csv", len(df_raw_cards), len(valid_cards), card_dups, len(invalid_cards),
        f"Sample errors: {[e.to_dict() for e in card_errors[:10]]}"
    )
    clean_cards = clean_credit_cards_dataframe(valid_cards)
    clean_cards = clean_cards[clean_cards["customer_id"].isin(clean_cust["customer_id"])]
    bulk_insert_dataframe(clean_cards, "fact_credit_card")

    # 7. Ingest Transactions
    print("[7/8] Ingesting Transactions...")
    df_raw_tx, _ = load_file(raw_dir / "transactions_raw.csv")
    clean_tx = clean_transactions_dataframe(df_raw_tx)
    clean_tx = clean_tx[clean_tx["customer_id"].isin(clean_cust["customer_id"])]
    bulk_insert_dataframe(clean_tx, "fact_transaction")

    # 8. Feature Engineering & Multi-Factor Risk Calculation
    print("[8/8] Computing financial indicators & multi-factor risk scores...")
    risk_summary_df = compute_customer_risk_vectorized(
        clean_cust, clean_loans, clean_dep, clean_cards
    )
    
    # Select columns matching customer_risk_summary schema
    risk_cols = [
        "customer_id", "total_loans", "total_loan_exposure", "total_outstanding_balance",
        "max_days_past_due", "has_default", "total_deposits", "total_deposit_balance",
        "total_credit_limit", "total_credit_balance", "avg_credit_utilization",
        "monthly_debt_obligations", "debt_to_income_ratio", "loan_to_income_ratio",
        "deposit_to_loan_ratio", "risk_score", "risk_category", "last_calculated_at"
    ]
    bulk_insert_dataframe(risk_summary_df[risk_cols], "customer_risk_summary")
    
    # Export Power BI data marts
    export_powerbi_marts(processed_dir / "powerbi_export")

    duration = round(time.time() - start_time, 2)
    completed_at = datetime.now(timezone.utc)
    total_records = len(clean_cust) + len(clean_loans) + len(clean_dep) + len(clean_cards) + len(clean_tx)

    log_pipeline_run(
        run_id=run_id,
        started_at=started_at,
        completed_at=completed_at,
        status="SUCCESS",
        duration_sec=duration,
        records_count=total_records,
        steps="Ingestion, Validation, Cleaning, Deduplication, Feature Engineering, Risk Scoring, DB Load, Power BI Mart Export",
        notes=f"Successfully processed {total_records:,} total banking records in {duration}s."
    )

    print("============================================================")
    print(f"[OK] PIPELINE COMPLETED SUCCESSFULLY IN {duration} SECONDS")
    print(f"     Total Records Processed: {total_records:,}")
    print("============================================================")

    return {
        "run_id": run_id,
        "status": "SUCCESS",
        "duration_seconds": duration,
        "records_processed": total_records,
        "customers_count": len(clean_cust),
        "loans_count": len(clean_loans),
        "deposits_count": len(clean_dep),
        "credit_cards_count": len(clean_cards),
        "transactions_count": len(clean_tx)
    }

if __name__ == "__main__":
    run_pipeline()
