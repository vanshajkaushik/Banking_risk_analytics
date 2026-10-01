from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.models.database import get_db

router = APIRouter(prefix="/credit-cards", tags=["Credit Cards"])

@router.get("", response_model=dict)
def get_credit_cards(
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    card_type: Optional[str] = None,
    payment_status: Optional[str] = None,
    high_utilization_only: bool = False,
    db: Session = Depends(get_db)
):
    """Paginated list of revolving credit accounts with utilization stress analysis."""
    query = "SELECT * FROM fact_credit_card WHERE 1=1"
    params = {}
    if card_type:
        query += " AND card_type = :card_type"
        params["card_type"] = card_type
    if payment_status:
        query += " AND payment_status = :payment_status"
        params["payment_status"] = payment_status
    if high_utilization_only:
        query += " AND utilization_ratio >= 75.0"

    count_sql = f"SELECT COUNT(*) FROM ({query}) AS t"
    total_count = db.execute(text(count_sql), params).scalar()

    query += " ORDER BY utilization_ratio DESC LIMIT :limit OFFSET :offset"
    params["limit"] = limit
    params["offset"] = (page - 1) * limit

    items = db.execute(text(query), params).mappings().all()

    # Utilization Stress Tiers from view
    stress_tiers = db.execute(text("SELECT * FROM v_credit_utilization_stress")).mappings().all()

    return {
        "total": total_count,
        "page": page,
        "limit": limit,
        "items": [dict(r) for r in items],
        "utilization_stress_tiers": [dict(r) for r in stress_tiers]
    }
