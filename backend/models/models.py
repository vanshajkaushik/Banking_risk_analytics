from datetime import datetime, date
from sqlalchemy import (
    Column, String, Integer, Float, Numeric, Date, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from backend.models.database import Base

class DimGeography(Base):
    __tablename__ = "dim_geography"
    geography_id = Column(String(32), primary_key=True)
    city = Column(String(64), nullable=False)
    state = Column(String(64), nullable=False)
    region = Column(String(32), nullable=False)

class DimBranch(Base):
    __tablename__ = "dim_branch"
    branch_id = Column(String(32), primary_key=True)
    branch_name = Column(String(128), nullable=False)
    city = Column(String(64), nullable=False)
    state = Column(String(64), nullable=False)
    region = Column(String(32), nullable=False)

class DimOccupation(Base):
    __tablename__ = "dim_occupation"
    occupation_id = Column(String(64), primary_key=True)
    occupation_name = Column(String(64), nullable=False)
    risk_category_baseline = Column(String(32), default="Standard")

class DimDate(Base):
    __tablename__ = "dim_date"
    date_id = Column(Integer, primary_key=True)
    full_date = Column(Date, unique=True, nullable=False)
    year = Column(Integer, nullable=False)
    quarter = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    month_name = Column(String(20), nullable=False)
    day = Column(Integer, nullable=False)
    day_of_week = Column(String(20), nullable=False)

class DimCustomer(Base):
    __tablename__ = "dim_customer"
    customer_id = Column(String(32), primary_key=True)
    customer_code = Column(String(32), unique=True, nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(16), nullable=False)
    occupation = Column(String(64), nullable=False)
    marital_status = Column(String(32), nullable=False)
    education = Column(String(64), nullable=False)
    city = Column(String(64), nullable=False)
    state = Column(String(64), nullable=False)
    branch_id = Column(String(32), nullable=False)
    annual_income = Column(Numeric(14, 2), nullable=False)
    employment_type = Column(String(64), nullable=False)
    account_tenure = Column(Integer, nullable=False)
    customer_since = Column(Date, nullable=False)
    status = Column(String(32), default="Active")
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    loans = relationship("FactLoan", back_populates="customer", cascade="all, delete-orphan")
    deposits = relationship("FactDeposit", back_populates="customer", cascade="all, delete-orphan")
    credit_cards = relationship("FactCreditCard", back_populates="customer", cascade="all, delete-orphan")
    transactions = relationship("FactTransaction", back_populates="customer", cascade="all, delete-orphan")
    risk_summary = relationship("CustomerRiskSummary", back_populates="customer", uselist=False, cascade="all, delete-orphan")

class FactLoan(Base):
    __tablename__ = "fact_loan"
    loan_id = Column(String(32), primary_key=True)
    customer_id = Column(String(32), ForeignKey("dim_customer.customer_id", ondelete="CASCADE"), nullable=False)
    loan_type = Column(String(32), nullable=False)
    loan_amount = Column(Numeric(14, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=False)
    loan_term = Column(Integer, nullable=False)
    loan_start_date = Column(Date, nullable=False)
    loan_end_date = Column(Date, nullable=False)
    monthly_installment = Column(Numeric(12, 2), nullable=False)
    outstanding_balance = Column(Numeric(14, 2), nullable=False)
    repayment_status = Column(String(32), nullable=False)
    days_past_due = Column(Integer, default=0, nullable=False)
    default_flag = Column(Integer, default=0, nullable=False)

    customer = relationship("DimCustomer", back_populates="loans")

class FactDeposit(Base):
    __tablename__ = "fact_deposit"
    deposit_id = Column(String(32), primary_key=True)
    customer_id = Column(String(32), ForeignKey("dim_customer.customer_id", ondelete="CASCADE"), nullable=False)
    account_type = Column(String(32), nullable=False)
    deposit_date = Column(Date, nullable=False)
    deposit_amount = Column(Numeric(14, 2), nullable=False)
    balance = Column(Numeric(14, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=False)
    account_status = Column(String(32), default="Active", nullable=False)

    customer = relationship("DimCustomer", back_populates="deposits")

class FactCreditCard(Base):
    __tablename__ = "fact_credit_card"
    card_id = Column(String(32), primary_key=True)
    customer_id = Column(String(32), ForeignKey("dim_customer.customer_id", ondelete="CASCADE"), nullable=False)
    card_type = Column(String(32), nullable=False)
    credit_limit = Column(Numeric(14, 2), nullable=False)
    current_balance = Column(Numeric(14, 2), nullable=False)
    available_credit = Column(Numeric(14, 2), nullable=False)
    utilization_ratio = Column(Numeric(6, 2), nullable=False)
    minimum_payment = Column(Numeric(12, 2), nullable=False)
    payment_amount = Column(Numeric(12, 2), nullable=False)
    payment_status = Column(String(32), nullable=False)
    statement_date = Column(Date, nullable=False)

    customer = relationship("DimCustomer", back_populates="credit_cards")

class FactTransaction(Base):
    __tablename__ = "fact_transaction"
    transaction_id = Column(String(32), primary_key=True)
    customer_id = Column(String(32), ForeignKey("dim_customer.customer_id", ondelete="CASCADE"), nullable=False)
    transaction_date = Column(Date, nullable=False)
    transaction_type = Column(String(32), nullable=False)
    amount = Column(Numeric(14, 2), nullable=False)
    channel = Column(String(32), nullable=False)
    merchant_category = Column(String(64), nullable=False)
    transaction_status = Column(String(32), default="Completed", nullable=False)

    customer = relationship("DimCustomer", back_populates="transactions")

class CustomerRiskSummary(Base):
    __tablename__ = "customer_risk_summary"
    customer_id = Column(String(32), ForeignKey("dim_customer.customer_id", ondelete="CASCADE"), primary_key=True)
    total_loans = Column(Integer, default=0)
    total_loan_exposure = Column(Numeric(14, 2), default=0.0)
    total_outstanding_balance = Column(Numeric(14, 2), default=0.0)
    max_days_past_due = Column(Integer, default=0)
    has_default = Column(Integer, default=0)
    total_deposits = Column(Integer, default=0)
    total_deposit_balance = Column(Numeric(14, 2), default=0.0)
    total_credit_limit = Column(Numeric(14, 2), default=0.0)
    total_credit_balance = Column(Numeric(14, 2), default=0.0)
    avg_credit_utilization = Column(Numeric(6, 2), default=0.0)
    monthly_debt_obligations = Column(Numeric(14, 2), default=0.0)
    debt_to_income_ratio = Column(Numeric(6, 2), default=0.0)
    loan_to_income_ratio = Column(Numeric(6, 2), default=0.0)
    deposit_to_loan_ratio = Column(Numeric(6, 2), default=0.0)
    risk_score = Column(Numeric(5, 2), default=0.0, nullable=False)
    risk_category = Column(String(32), default="LOW RISK", nullable=False)
    last_calculated_at = Column(DateTime, default=datetime.utcnow)

    customer = relationship("DimCustomer", back_populates="risk_summary")

class DataQualityLog(Base):
    __tablename__ = "data_quality_log"
    log_id = Column(Integer, primary_key=True, autoincrement=True)
    run_timestamp = Column(DateTime, default=datetime.utcnow)
    file_name = Column(String(256), nullable=False)
    total_records = Column(Integer, nullable=False)
    valid_records = Column(Integer, nullable=False)
    duplicate_records = Column(Integer, nullable=False)
    invalid_records = Column(Integer, nullable=False)
    warning_count = Column(Integer, default=0)
    rejected_details = Column(Text, nullable=True)

class PipelineRunLog(Base):
    __tablename__ = "pipeline_run_log"
    run_id = Column(String(64), primary_key=True)
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime, nullable=True)
    status = Column(String(32), nullable=False)
    duration_seconds = Column(Numeric(8, 2), nullable=True)
    records_processed = Column(Integer, default=0)
    steps_completed = Column(Text, nullable=True)
    summary_notes = Column(Text, nullable=True)
