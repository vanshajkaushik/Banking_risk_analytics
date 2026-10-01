-- ============================================================
-- BANKING RISK ANALYTICS - PERFORMANCE INDEXES
-- Optimizing Join, Filtering, and Analytical Aggregation Queries
-- ============================================================

-- FactLoan Performance Indexes
CREATE INDEX IF NOT EXISTS idx_loan_customer_id ON fact_loan(customer_id);
CREATE INDEX IF NOT EXISTS idx_loan_repayment_status ON fact_loan(repayment_status);
CREATE INDEX IF NOT EXISTS idx_loan_default_flag ON fact_loan(default_flag);
CREATE INDEX IF NOT EXISTS idx_loan_days_past_due ON fact_loan(days_past_due);
CREATE INDEX IF NOT EXISTS idx_loan_type ON fact_loan(loan_type);
CREATE INDEX IF NOT EXISTS idx_loan_start_date ON fact_loan(loan_start_date);
CREATE INDEX IF NOT EXISTS idx_loan_composite_risk ON fact_loan(repayment_status, days_past_due, default_flag);

-- FactDeposit Performance Indexes
CREATE INDEX IF NOT EXISTS idx_deposit_customer_id ON fact_deposit(customer_id);
CREATE INDEX IF NOT EXISTS idx_deposit_account_type ON fact_deposit(account_type);
CREATE INDEX IF NOT EXISTS idx_deposit_date ON fact_deposit(deposit_date);
CREATE INDEX IF NOT EXISTS idx_deposit_balance ON fact_deposit(balance);

-- FactCreditCard Performance Indexes
CREATE INDEX IF NOT EXISTS idx_card_customer_id ON fact_credit_card(customer_id);
CREATE INDEX IF NOT EXISTS idx_card_type ON fact_credit_card(card_type);
CREATE INDEX IF NOT EXISTS idx_card_utilization ON fact_credit_card(utilization_ratio);
CREATE INDEX IF NOT EXISTS idx_card_payment_status ON fact_credit_card(payment_status);
CREATE INDEX IF NOT EXISTS idx_card_composite_stress ON fact_credit_card(utilization_ratio, payment_status);

-- FactTransaction Performance Indexes
CREATE INDEX IF NOT EXISTS idx_transaction_customer_id ON fact_transaction(customer_id);
CREATE INDEX IF NOT EXISTS idx_transaction_date ON fact_transaction(transaction_date);
CREATE INDEX IF NOT EXISTS idx_transaction_type ON fact_transaction(transaction_type);
CREATE INDEX IF NOT EXISTS idx_transaction_channel ON fact_transaction(channel);

-- DimCustomer Demographics & Search Indexes
CREATE INDEX IF NOT EXISTS idx_customer_branch_id ON dim_customer(branch_id);
CREATE INDEX IF NOT EXISTS idx_customer_occupation ON dim_customer(occupation);
CREATE INDEX IF NOT EXISTS idx_customer_income ON dim_customer(annual_income);
CREATE INDEX IF NOT EXISTS idx_customer_state_city ON dim_customer(state, city);
CREATE INDEX IF NOT EXISTS idx_customer_age ON dim_customer(age);

-- CustomerRiskSummary Analytical Indexes
CREATE INDEX IF NOT EXISTS idx_risk_summary_category ON customer_risk_summary(risk_category);
CREATE INDEX IF NOT EXISTS idx_risk_summary_score ON customer_risk_summary(risk_score);
CREATE INDEX IF NOT EXISTS idx_risk_summary_dti ON customer_risk_summary(debt_to_income_ratio);
CREATE INDEX IF NOT EXISTS idx_risk_summary_util ON customer_risk_summary(avg_credit_utilization);
CREATE INDEX IF NOT EXISTS idx_risk_summary_composite ON customer_risk_summary(risk_category, debt_to_income_ratio, avg_credit_utilization);
