from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.models.database import get_db

router = APIRouter(prefix="/data-quality", tags=["Data Quality"])

@router.get("", response_model=dict)
def get_data_quality_overview(db: Session = Depends(get_db)):
    """Fetches data quality metrics, anomaly distributions, and audit logs."""
    # Summary of logs
    logs = db.execute(text("SELECT * FROM data_quality_log ORDER BY run_timestamp DESC LIMIT 15")).mappings().all()

    # Calculate overall hygiene numbers
    totals = db.execute(text("""
        SELECT 
            COALESCE(SUM(total_records), 0) AS grand_total,
            COALESCE(SUM(valid_records), 0) AS grand_valid,
            COALESCE(SUM(duplicate_records), 0) AS grand_duplicates,
            COALESCE(SUM(invalid_records), 0) AS grand_invalid
        FROM data_quality_log
    """)).mappings().first()

    # Stage checklist
    pipeline_stages = [
        {"stage": "Raw Ingestion", "status": "COMPLETED", "description": "CSV / Excel Schema Inspection & Header Normalization"},
        {"stage": "Data Hygiene Validation", "status": "COMPLETED", "description": "Domain boundary checks (Age, Income, Balance, DPD)"},
        {"stage": "Deduplication & Sanitization", "status": "COMPLETED", "description": "Vectorized trimming, Title-Casing, and ID deduplication"},
        {"stage": "Risk Feature Engineering", "status": "COMPLETED", "description": "Multi-Factor DTI, Utilization, Delinquency Scoring"},
        {"stage": "Relational Persistence", "status": "COMPLETED", "description": "Foreign key integrity enforcement in PostgreSQL / SQLite"},
        {"stage": "Power BI Mart Generation", "status": "COMPLETED", "description": "Exporting clean star-schema datasets and analytical views"}
    ]

    return {
        "summary": dict(totals) if totals else {
            "grand_total": 0, "grand_valid": 0, "grand_duplicates": 0, "grand_invalid": 0
        },
        "audit_logs": [dict(l) for l in logs],
        "pipeline_stages": pipeline_stages
    }
