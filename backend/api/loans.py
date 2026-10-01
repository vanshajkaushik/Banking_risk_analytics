from typing import Optional, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.models.database import get_db

router = APIRouter(prefix="/loans", tags=["Loans"])

@router.get("", response_model=dict)
def get_loans(
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    loan_type: Optional[str] = None,
    repayment_status: Optional[str] = None,
    default_only: bool = False,
    db: Session = Depends(get_db)
):
    """Paginated list of loans with portfolio metrics."""
    query = "SELECT * FROM fact_loan WHERE 1=1"
    params = {}
    if loan_type:
        query += " AND loan_type = :loan_type"
        params["loan_type"] = loan_type
    if repayment_status:
        query += " AND repayment_status = :repayment_status"
        params["repayment_status"] = repayment_status
    if default_only:
        query += " AND default_flag = 1"

    count_sql = f"SELECT COUNT(*) FROM ({query}) AS t"
    total_count = db.execute(text(count_sql), params).scalar()

    query += " ORDER BY outstanding_balance DESC LIMIT :limit OFFSET :offset"
    params["limit"] = limit
    params["offset"] = (page - 1) * limit

    items = db.execute(text(query), params).mappings().all()

    # Summary by loan type from view
    type_summary = db.execute(text("SELECT * FROM v_loan_portfolio_risk")).mappings().all()

    return {
        "total": total_count,
        "page": page,
        "limit": limit,
        "items": [dict(r) for r in items],
        "portfolio_summary": [dict(r) for r in type_summary]
    }
