-- ============================================================
-- BANKING RISK ANALYTICS & FINANCIAL INTELLIGENCE SYSTEM
-- Relational Schema DDL (PostgreSQL & SQLite Compatible)
-- ============================================================

-- Dimensions
CREATE TABLE IF NOT EXISTS dim_geography (
    geography_id VARCHAR(32) PRIMARY KEY,
    city VARCHAR(64) NOT NULL,
    state VARCHAR(64) NOT NULL,
    region VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_branch (
    branch_id VARCHAR(32) PRIMARY KEY,
    branch_name VARCHAR(128) NOT NULL,
    city VARCHAR(64) NOT NULL,
    state VARCHAR(64) NOT NULL,
    region VARCHAR(32) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_occupation (
    occupation_id VARCHAR(64) PRIMARY KEY,
    occupation_name VARCHAR(64) NOT NULL,
    risk_category_baseline VARCHAR(32) DEFAULT 'Standard'
);

CREATE TABLE IF NOT EXISTS dim_date (
    date_id INTEGER PRIMARY KEY,
    full_date DATE NOT NULL UNIQUE,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    month_name VARCHAR(20) NOT NULL,
    day INTEGER NOT NULL,
    day_of_week VARCHAR(20) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_customer (
    customer_id VARCHAR(32) PRIMARY KEY,
    customer_code VARCHAR(32) UNIQUE NOT NULL,
    age INTEGER NOT NULL,
    gender VARCHAR(16) NOT NULL,
    occupation VARCHAR(64) NOT NULL,
    marital_status VARCHAR(32) NOT NULL,
    education VARCHAR(64) NOT NULL,
    city VARCHAR(64) NOT NULL,
    state VARCHAR(64) NOT NULL,
    branch_id VARCHAR(32) NOT NULL,
    annual_income NUMERIC(14, 2) NOT NULL,
    employment_type VARCHAR(64) NOT NULL,
    account_tenure INTEGER NOT NULL,
    customer_since DATE NOT NULL,
    status VARCHAR(32) DEFAULT 'Active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Fact Tables
CREATE TABLE IF NOT EXISTS fact_loan (
    loan_id VARCHAR(32) PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL REFERENCES dim_customer(customer_id) ON DELETE CASCADE,
    loan_type VARCHAR(32) NOT NULL,
    loan_amount NUMERIC(14, 2) NOT NULL,
    interest_rate NUMERIC(5, 2) NOT NULL,
    loan_term INTEGER NOT NULL,
    loan_start_date DATE NOT NULL,
    loan_end_date DATE NOT NULL,
    monthly_installment NUMERIC(12, 2) NOT NULL,
    outstanding_balance NUMERIC(14, 2) NOT NULL,
    repayment_status VARCHAR(32) NOT NULL,
    days_past_due INTEGER NOT NULL DEFAULT 0,
    default_flag INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS fact_deposit (
    deposit_id VARCHAR(32) PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL REFERENCES dim_customer(customer_id) ON DELETE CASCADE,
    account_type VARCHAR(32) NOT NULL,
    deposit_date DATE NOT NULL,
    deposit_amount NUMERIC(14, 2) NOT NULL,
    balance NUMERIC(14, 2) NOT NULL,
    interest_rate NUMERIC(5, 2) NOT NULL,
    account_status VARCHAR(32) NOT NULL DEFAULT 'Active'
);

CREATE TABLE IF NOT EXISTS fact_credit_card (
    card_id VARCHAR(32) PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL REFERENCES dim_customer(customer_id) ON DELETE CASCADE,
    card_type VARCHAR(32) NOT NULL,
    credit_limit NUMERIC(14, 2) NOT NULL,
    current_balance NUMERIC(14, 2) NOT NULL,
    available_credit NUMERIC(14, 2) NOT NULL,
    utilization_ratio NUMERIC(6, 2) NOT NULL,
    minimum_payment NUMERIC(12, 2) NOT NULL,
    payment_amount NUMERIC(12, 2) NOT NULL,
    payment_status VARCHAR(32) NOT NULL,
    statement_date DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_transaction (
    transaction_id VARCHAR(32) PRIMARY KEY,
    customer_id VARCHAR(32) NOT NULL REFERENCES dim_customer(customer_id) ON DELETE CASCADE,
    transaction_date DATE NOT NULL,
    transaction_type VARCHAR(32) NOT NULL,
    amount NUMERIC(14, 2) NOT NULL,
    channel VARCHAR(32) NOT NULL,
    merchant_category VARCHAR(64) NOT NULL,
    transaction_status VARCHAR(32) NOT NULL DEFAULT 'Completed'
);

-- Analytical Materialized Summary Table
CREATE TABLE IF NOT EXISTS customer_risk_summary (
    customer_id VARCHAR(32) PRIMARY KEY REFERENCES dim_customer(customer_id) ON DELETE CASCADE,
    total_loans INTEGER DEFAULT 0,
    total_loan_exposure NUMERIC(14, 2) DEFAULT 0.00,
    total_outstanding_balance NUMERIC(14, 2) DEFAULT 0.00,
    max_days_past_due INTEGER DEFAULT 0,
    has_default INTEGER DEFAULT 0,
    total_deposits INTEGER DEFAULT 0,
    total_deposit_balance NUMERIC(14, 2) DEFAULT 0.00,
    total_credit_limit NUMERIC(14, 2) DEFAULT 0.00,
    total_credit_balance NUMERIC(14, 2) DEFAULT 0.00,
    avg_credit_utilization NUMERIC(6, 2) DEFAULT 0.00,
    monthly_debt_obligations NUMERIC(14, 2) DEFAULT 0.00,
    debt_to_income_ratio NUMERIC(6, 2) DEFAULT 0.00,
    loan_to_income_ratio NUMERIC(6, 2) DEFAULT 0.00,
    deposit_to_loan_ratio NUMERIC(6, 2) DEFAULT 0.00,
    risk_score NUMERIC(5, 2) NOT NULL DEFAULT 0.00,
    risk_category VARCHAR(32) NOT NULL DEFAULT 'LOW RISK',
    last_calculated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- System & Audit Tables
CREATE TABLE IF NOT EXISTS data_quality_log (
    log_id INTEGER PRIMARY KEY,
    run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    file_name VARCHAR(256) NOT NULL,
    total_records INTEGER NOT NULL,
    valid_records INTEGER NOT NULL,
    duplicate_records INTEGER NOT NULL,
    invalid_records INTEGER NOT NULL,
    warning_count INTEGER NOT NULL DEFAULT 0,
    rejected_details TEXT
);

CREATE TABLE IF NOT EXISTS pipeline_run_log (
    run_id VARCHAR(64) PRIMARY KEY,
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    status VARCHAR(32) NOT NULL,
    duration_seconds NUMERIC(8, 2),
    records_processed INTEGER DEFAULT 0,
    steps_completed TEXT,
    summary_notes TEXT
);
