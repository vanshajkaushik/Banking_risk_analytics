from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.models.database import get_db

router = APIRouter(prefix="/deposits", tags=["Deposits"])

@router.get("", response_model=dict)
def get_deposits(
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    account_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Paginated list of deposit accounts with liquidity summary."""
    query = "SELECT * FROM fact_deposit WHERE 1=1"
    params = {}
    if account_type:
        query += " AND account_type = :account_type"
        params["account_type"] = account_type

    count_sql = f"SELECT COUNT(*) FROM ({query}) AS t"
    total_count = db.execute(text(count_sql), params).scalar()

    query += " ORDER BY balance DESC LIMIT :limit OFFSET :offset"
    params["limit"] = limit
    params["offset"] = (page - 1) * limit

    items = db.execute(text(query), params).mappings().all()

    # Breakdown by account type
    type_summary_sql = """
        SELECT 
            account_type,
            COUNT(deposit_id) AS account_count,
            ROUND(SUM(balance), 2) AS total_balance,
            ROUND(AVG(balance), 2) AS avg_balance,
            ROUND(AVG(interest_rate), 2) AS avg_interest_rate
        FROM fact_deposit
        GROUP BY account_type
    """
    type_summary = db.execute(text(type_summary_sql)).mappings().all()

    return {
        "total": total_count,
        "page": page,
        "limit": limit,
        "items": [dict(r) for r in items],
        "account_type_summary": [dict(r) for r in type_summary]
    }
