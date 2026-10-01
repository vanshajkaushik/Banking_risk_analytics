from datetime import date, datetime
from typing import List, Optional, Any, Dict
from pydantic import BaseModel, Field, field_validator

# ----------------- Customer Schemas -----------------
class CustomerBase(BaseModel):
    customer_code: str
    age: int = Field(..., ge=18, le=100)
    gender: str
    occupation: str
    marital_status: str
    education: str
    city: str
    state: str
    branch_id: str
    annual_income: float = Field(..., gt=0)
    employment_type: str
    account_tenure: int = Field(..., ge=0)
    customer_since: date
    status: str = "Active"

class CustomerCreate(CustomerBase):
    customer_id: Optional[str] = None

class CustomerResponse(CustomerBase):
    customer_id: str
    created_at: Optional[datetime] = None
    risk_score: Optional[float] = 0.0
    risk_category: Optional[str] = "LOW RISK"
    total_loans: Optional[int] = 0
    total_loan_exposure: Optional[float] = 0.0
    total_outstanding_balance: Optional[float] = 0.0
    total_deposit_balance: Optional[float] = 0.0
    avg_credit_utilization: Optional[float] = 0.0
    debt_to_income_ratio: Optional[float] = 0.0

    class Config:
        from_attributes = True

# ----------------- Loan Schemas -----------------
class LoanBase(BaseModel):
    customer_id: str
    loan_type: str
    loan_amount: float = Field(..., gt=0)
    interest_rate: float = Field(..., ge=0.5, le=40.0)
    loan_term: int = Field(..., ge=1, le=480)
    loan_start_date: date
    loan_end_date: date
    monthly_installment: float = Field(..., ge=0)
    outstanding_balance: float = Field(..., ge=0)
    repayment_status: str
    days_past_due: int = Field(..., ge=0)
    default_flag: int = Field(0, ge=0, le=1)

    @field_validator("loan_end_date")
    def validate_dates(cls, v, info):
        if "loan_start_date" in info.data and v < info.data["loan_start_date"]:
            raise ValueError("loan_end_date must be after loan_start_date")
        return v

class LoanCreate(LoanBase):
    loan_id: Optional[str] = None

class LoanResponse(LoanBase):
    loan_id: str

    class Config:
        from_attributes = True

# ----------------- Deposit Schemas -----------------
class DepositBase(BaseModel):
    customer_id: str
    account_type: str
    deposit_date: date
    deposit_amount: float = Field(..., ge=0)
    balance: float = Field(..., ge=0)
    interest_rate: float = Field(..., ge=0, le=25.0)
    account_status: str = "Active"

class DepositCreate(DepositBase):
    deposit_id: Optional[str] = None

class DepositResponse(DepositBase):
    deposit_id: str

    class Config:
        from_attributes = True

# ----------------- Credit Card Schemas -----------------
class CreditCardBase(BaseModel):
    customer_id: str
    card_type: str
    credit_limit: float = Field(..., gt=0)
    current_balance: float = Field(..., ge=0)
    available_credit: float = Field(..., ge=0)
    utilization_ratio: float = Field(..., ge=0, le=150.0)
    minimum_payment: float = Field(..., ge=0)
    payment_amount: float = Field(..., ge=0)
    payment_status: str
    statement_date: date

class CreditCardCreate(CreditCardBase):
    card_id: Optional[str] = None

class CreditCardResponse(CreditCardBase):
    card_id: str

    class Config:
        from_attributes = True

# ----------------- Transaction Schemas -----------------
class TransactionBase(BaseModel):
    customer_id: str
    transaction_date: date
    transaction_type: str
    amount: float = Field(..., gt=0)
    channel: str
    merchant_category: str
    transaction_status: str = "Completed"

class TransactionCreate(TransactionBase):
    transaction_id: Optional[str] = None

class TransactionResponse(TransactionBase):
    transaction_id: str

    class Config:
        from_attributes = True

# ----------------- Customer Detail / Risk Dossier -----------------
class CustomerRiskSummarySchema(BaseModel):
    customer_id: str
    total_loans: int
    total_loan_exposure: float
    total_outstanding_balance: float
    max_days_past_due: int
    has_default: int
    total_deposits: int
    total_deposit_balance: float
    total_credit_limit: float
    total_credit_balance: float
    avg_credit_utilization: float
    monthly_debt_obligations: float
    debt_to_income_ratio: float
    loan_to_income_ratio: float
    deposit_to_loan_ratio: float
    risk_score: float
    risk_category: str
    last_calculated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class CustomerDetailResponse(BaseModel):
    customer: CustomerResponse
    risk_summary: Optional[CustomerRiskSummarySchema] = None
    loans: List[LoanResponse] = []
    deposits: List[DepositResponse] = []
    credit_cards: List[CreditCardResponse] = []
    transactions: List[TransactionResponse] = []

# ----------------- Import & Data Quality Schemas -----------------
class ImportRowError(BaseModel):
    row_number: int
    field: str
    value: Any
    reason: str

class ImportValidationResult(BaseModel):
    file_name: str
    detected_entity: str
    total_rows: int
    valid_rows: int
    invalid_rows: int
    duplicate_rows: int
    warning_count: int
    errors_sample: List[ImportRowError] = []
    preview_valid_sample: List[Dict[str, Any]] = []
    can_commit: bool

class ImportConfirmRequest(BaseModel):
    file_name: str
    entity_type: str
    valid_records: List[Dict[str, Any]]

# ----------------- Manual Entry Schema -----------------
class ManualRecordRequest(BaseModel):
    entity_type: str
    record_data: Dict[str, Any]

# ----------------- Risk Alerts & Insights -----------------
class RiskAlert(BaseModel):
    alert_id: str
    severity: str # INFO, WATCH, HIGH, CRITICAL REVIEW
    category: str
    customer_id: str
    customer_name: str
    metric_name: str
    metric_value: float
    threshold: float
    message: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class AutomatedInsight(BaseModel):
    insight_id: str
    category: str
    title: str
    description: str
    metric_headline: str
    confidence: float = 1.0

# ----------------- KPI Overview -----------------
class ExecutiveKPIResponse(BaseModel):
    total_customers: int
    total_loan_exposure: float
    total_outstanding_loan_balance: float
    total_deposit_balance: float
    total_credit_limit: float
    total_credit_drawn: float
    high_risk_customers_count: int
    high_risk_percentage: float
    loan_default_rate_pct: float
    loan_delinquency_rate_pct: float
    avg_credit_utilization_pct: float
    portfolio_avg_risk_score: float
    risk_distribution: Dict[str, int]
    loan_type_distribution: List[Dict[str, Any]]
    delinquency_buckets: List[Dict[str, Any]]
