import uuid
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from backend.models.database import get_db
from backend.models.models import DimCustomer, FactLoan, FactDeposit, FactCreditCard, FactTransaction
from backend.schemas.schemas import (
    CustomerCreate, CustomerResponse,
    LoanCreate, LoanResponse,
    DepositCreate, DepositResponse,
    CreditCardCreate, CreditCardResponse,
    TransactionCreate, TransactionResponse
)

router = APIRouter(prefix="/records", tags=["Manual Data Entry"])

@router.post("/customer", response_model=CustomerResponse)
def add_customer_manual(data: CustomerCreate, db: Session = Depends(get_db)):
    """Controlled manual entry for a new customer."""
    cust_id = data.customer_id or f"CUST_M{uuid.uuid4().hex[:6].upper()}"
    existing = db.query(DimCustomer).filter(
        (DimCustomer.customer_id == cust_id) | (DimCustomer.customer_code == data.customer_code)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Customer ID or Customer Code already exists.")

    new_cust = DimCustomer(
        customer_id=cust_id,
        customer_code=data.customer_code.upper(),
        age=data.age,
        gender=data.gender.title(),
        occupation=data.occupation.title(),
        marital_status=data.marital_status.title(),
        education=data.education.title(),
        city=data.city.title(),
        state=data.state.title(),
        branch_id=data.branch_id.upper(),
        annual_income=data.annual_income,
        employment_type=data.employment_type.title(),
        account_tenure=data.account_tenure,
        customer_since=data.customer_since,
        status=data.status
    )
    db.add(new_cust)
    db.commit()
    db.refresh(new_cust)
    return new_cust

@router.post("/loan", response_model=LoanResponse)
def add_loan_manual(data: LoanCreate, db: Session = Depends(get_db)):
    """Controlled manual entry for a loan contract."""
    # Check customer existence
    cust = db.query(DimCustomer).filter(DimCustomer.customer_id == data.customer_id.upper()).first()
    if not cust:
        raise HTTPException(status_code=404, detail=f"Customer '{data.customer_id}' does not exist.")

    loan_id = data.loan_id or f"LOAN_M{uuid.uuid4().hex[:6].upper()}"
    new_loan = FactLoan(
        loan_id=loan_id,
        customer_id=data.customer_id.upper(),
        loan_type=data.loan_type.title(),
        loan_amount=data.loan_amount,
        interest_rate=data.interest_rate,
        loan_term=data.loan_term,
        loan_start_date=data.loan_start_date,
        loan_end_date=data.loan_end_date,
        monthly_installment=data.monthly_installment,
        outstanding_balance=data.outstanding_balance,
        repayment_status=data.repayment_status.title(),
        days_past_due=data.days_past_due,
        default_flag=data.default_flag
    )
    db.add(new_loan)
    db.commit()
    db.refresh(new_loan)
    return new_loan

@router.post("/deposit", response_model=DepositResponse)
def add_deposit_manual(data: DepositCreate, db: Session = Depends(get_db)):
    """Controlled manual entry for a deposit account."""
    cust = db.query(DimCustomer).filter(DimCustomer.customer_id == data.customer_id.upper()).first()
    if not cust:
        raise HTTPException(status_code=404, detail=f"Customer '{data.customer_id}' does not exist.")

    dep_id = data.deposit_id or f"DEP_M{uuid.uuid4().hex[:6].upper()}"
    new_dep = FactDeposit(
        deposit_id=dep_id,
        customer_id=data.customer_id.upper(),
        account_type=data.account_type.title(),
        deposit_date=data.deposit_date,
        deposit_amount=data.deposit_amount,
        balance=data.balance,
        interest_rate=data.interest_rate,
        account_status=data.account_status.title()
    )
    db.add(new_dep)
    db.commit()
    db.refresh(new_dep)
    return new_dep

@router.post("/credit-card", response_model=CreditCardResponse)
def add_credit_card_manual(data: CreditCardCreate, db: Session = Depends(get_db)):
    """Controlled manual entry for a revolving credit account."""
    cust = db.query(DimCustomer).filter(DimCustomer.customer_id == data.customer_id.upper()).first()
    if not cust:
        raise HTTPException(status_code=404, detail=f"Customer '{data.customer_id}' does not exist.")

    card_id = data.card_id or f"CARD_M{uuid.uuid4().hex[:6].upper()}"
    new_card = FactCreditCard(
        card_id=card_id,
        customer_id=data.customer_id.upper(),
        card_type=data.card_type.title(),
        credit_limit=data.credit_limit,
        current_balance=data.current_balance,
        available_credit=data.available_credit,
        utilization_ratio=data.utilization_ratio,
        minimum_payment=data.minimum_payment,
        payment_amount=data.payment_amount,
        payment_status=data.payment_status.title(),
        statement_date=data.statement_date
    )
    db.add(new_card)
    db.commit()
    db.refresh(new_card)
    return new_card

@router.post("/transaction", response_model=TransactionResponse)
def add_transaction_manual(data: TransactionCreate, db: Session = Depends(get_db)):
    """Controlled manual entry for a transaction."""
    cust = db.query(DimCustomer).filter(DimCustomer.customer_id == data.customer_id.upper()).first()
    if not cust:
        raise HTTPException(status_code=404, detail=f"Customer '{data.customer_id}' does not exist.")

    txn_id = data.transaction_id or f"TXN_M{uuid.uuid4().hex[:6].upper()}"
    new_txn = FactTransaction(
        transaction_id=txn_id,
        customer_id=data.customer_id.upper(),
        transaction_date=data.transaction_date,
        transaction_type=data.transaction_type.title(),
        amount=data.amount,
        channel=data.channel.title(),
        merchant_category=data.merchant_category.title(),
        transaction_status=data.transaction_status.title()
    )
    db.add(new_txn)
    db.commit()
    db.refresh(new_txn)
    return new_txn
