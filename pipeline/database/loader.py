"""
Banking Risk Analytics - Database Loader
Handles bulk loading of dimensional models, facts, and analytical risk scores into PostgreSQL / SQLite.
"""
from typing import Dict, Any, Optional
import pandas as pd
from sqlalchemy import text
from backend.models.database import engine

def bulk_insert_dataframe(df: pd.DataFrame, table_name: str, if_exists: str = "append", chunksize: int = 5000):
    """Inserts a pandas DataFrame in chunks with rollback protection."""
    if df.empty:
        return 0

    # Ensure table exists if needed
    with engine.begin() as conn:
        df.to_sql(
            name=table_name,
            con=conn,
            if_exists=if_exists,
            index=False,
            chunksize=chunksize,
            method="multi" if not str(engine.url).startswith("sqlite") else None
        )
    return len(df)

def clear_all_data():
    """Clears all fact and dimension data in relational order."""
    with engine.begin() as conn:
        tables = [
            "customer_risk_summary", "fact_transaction", "fact_credit_card",
            "fact_deposit", "fact_loan", "dim_customer", "dim_date",
            "dim_occupation", "dim_branch", "dim_geography"
        ]
        for tbl in tables:
            try:
                conn.execute(text(f"DELETE FROM {tbl};"))
            except Exception:
                pass

def log_pipeline_run(run_id: str, started_at, completed_at, status: str, duration_sec: float, records_count: int, steps: str, notes: str):
    """Records an execution entry in the pipeline run log."""
    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO pipeline_run_log (run_id, started_at, completed_at, status, duration_seconds, records_processed, steps_completed, summary_notes)
                VALUES (:run_id, :started_at, :completed_at, :status, :duration_seconds, :records_processed, :steps_completed, :summary_notes)
            """),
            {
                "run_id": run_id,
                "started_at": started_at,
                "completed_at": completed_at,
                "status": status,
                "duration_seconds": duration_sec,
                "records_processed": records_count,
                "steps_completed": steps,
                "summary_notes": notes
            }
        )

def log_data_quality_report(file_name: str, total: int, valid: int, duplicates: int, invalid: int, details: str):
    """Records a data quality audit entry."""
    with engine.begin() as conn:
        conn.execute(
            text("""
                INSERT INTO data_quality_log (file_name, total_records, valid_records, duplicate_records, invalid_records, rejected_details)
                VALUES (:file_name, :total_records, :valid_records, :duplicate_records, :invalid_records, :rejected_details)
            """),
            {
                "file_name": file_name,
                "total_records": total,
                "valid_records": valid,
                "duplicate_records": duplicates,
                "invalid_records": invalid,
                "rejected_details": details
            }
        )
