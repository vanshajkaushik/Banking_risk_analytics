from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from backend.models.database import get_db
from backend.models.models import DimCustomer, FactLoan, FactDeposit, FactCreditCard, FactTransaction, CustomerRiskSummary
from backend.schemas.schemas import CustomerResponse, CustomerDetailResponse

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("", response_model=dict)
def get_customers(
    page: int = Query(1, ge=1),
    limit: int = Query(25, ge=1, le=100),
    search: Optional[str] = None,
    risk_category: Optional[str] = None,
    occupation: Optional[str] = None,
    min_income: Optional[float] = None,
    max_income: Optional[float] = None,
    sort_by: Optional[str] = "risk_score",
    sort_desc: bool = True,
    db: Session = Depends(get_db)
):
    """Searchable, filterable, paginated customer risk directory."""
    query = """
        SELECT 
            c.customer_id, c.customer_code, c.age, c.gender, c.occupation,
            c.marital_status, c.education, c.city, c.state, c.branch_id,
            c.annual_income, c.employment_type, c.account_tenure, c.customer_since, c.status,
            COALESCE(s.risk_score, 0.0) AS risk_score,
            COALESCE(s.risk_category, 'LOW RISK') AS risk_category,
            COALESCE(s.total_loans, 0) AS total_loans,
            COALESCE(s.total_loan_exposure, 0.0) AS total_loan_exposure,
            COALESCE(s.total_outstanding_balance, 0.0) AS total_outstanding_balance,
            COALESCE(s.total_deposit_balance, 0.0) AS total_deposit_balance,
            COALESCE(s.avg_credit_utilization, 0.0) AS avg_credit_utilization,
            COALESCE(s.debt_to_income_ratio, 0.0) AS debt_to_income_ratio
        FROM dim_customer c
        LEFT JOIN customer_risk_summary s ON c.customer_id = s.customer_id
        WHERE 1=1
    """
    params = {}

    if search:
        query += " AND (c.customer_id LIKE :search OR c.customer_code LIKE :search OR c.city LIKE :search)"
        params["search"] = f"%{search.strip().upper()}%"
    if risk_category:
        query += " AND s.risk_category = :risk_category"
        params["risk_category"] = risk_category
    if occupation:
        query += " AND c.occupation = :occupation"
        params["occupation"] = occupation
    if min_income is not None:
        query += " AND c.annual_income >= :min_income"
        params["min_income"] = min_income
    if max_income is not None:
        query += " AND c.annual_income <= :max_income"
        params["max_income"] = max_income

    # Count total
    count_sql = f"SELECT COUNT(*) FROM ({query}) AS t"
    total_count = db.execute(text(count_sql), params).scalar()

    # Sorting
    valid_sorts = {
        "risk_score": "risk_score",
        "annual_income": "c.annual_income",
        "total_outstanding_balance": "s.total_outstanding_balance",
        "avg_credit_utilization": "s.avg_credit_utilization",
        "age": "c.age"
    }
    sort_col = valid_sorts.get(sort_by, "risk_score")
    order = "DESC" if sort_desc else "ASC"
    query += f" ORDER BY {sort_col} {order} LIMIT :limit OFFSET :offset"
    params["limit"] = limit
    params["offset"] = (page - 1) * limit

    rows = db.execute(text(query), params).mappings().all()

    return {
        "total": total_count,
        "page": page,
        "limit": limit,
        "total_pages": (total_count + limit - 1) // limit if total_count else 1,
        "items": [dict(r) for r in rows]
    }

@router.get("/{customer_id}", response_model=CustomerDetailResponse)
def get_customer_detail(customer_id: str, db: Session = Depends(get_db)):
    """Fetches the complete single-customer risk profile dossier."""
    customer = db.query(DimCustomer).filter(DimCustomer.customer_id == customer_id.upper()).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")

    risk_sum = db.query(CustomerRiskSummary).filter(CustomerRiskSummary.customer_id == customer_id.upper()).first()
    loans = db.query(FactLoan).filter(FactLoan.customer_id == customer_id.upper()).all()
    deposits = db.query(FactDeposit).filter(FactDeposit.customer_id == customer_id.upper()).all()
    cards = db.query(FactCreditCard).filter(FactCreditCard.customer_id == customer_id.upper()).all()
    transactions = db.query(FactTransaction).filter(FactTransaction.customer_id == customer_id.upper()).order_by(FactTransaction.transaction_date.desc()).limit(25).all()

    return CustomerDetailResponse(
        customer=customer,
        risk_summary=risk_sum,
        loans=loans,
        deposits=deposits,
        credit_cards=cards,
        transactions=transactions
    )
