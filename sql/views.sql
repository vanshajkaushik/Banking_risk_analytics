-- ============================================================
-- BANKING RISK ANALYTICS - ANALYTICAL SQL VIEWS
-- Optimized analytical views for reporting, segmentation, and Power BI
-- ============================================================

-- 1. Detailed Customer Risk Profile View
CREATE VIEW IF NOT EXISTS v_customer_risk_summary AS
SELECT 
    c.customer_id,
    c.customer_code,
    c.age,
    c.gender,
    c.occupation,
    c.marital_status,
    c.education,
    c.city,
    c.state,
    c.branch_id,
    c.annual_income,
    c.employment_type,
    c.account_tenure,
    c.customer_since,
    c.status AS customer_status,
    COALESCE(s.total_loans, 0) AS total_loans,
    COALESCE(s.total_loan_exposure, 0.0) AS total_loan_exposure,
    COALESCE(s.total_outstanding_balance, 0.0) AS total_outstanding_balance,
    COALESCE(s.max_days_past_due, 0) AS max_days_past_due,
    COALESCE(s.has_default, 0) AS has_default,
    COALESCE(s.total_deposits, 0) AS total_deposits,
    COALESCE(s.total_deposit_balance, 0.0) AS total_deposit_balance,
    COALESCE(s.total_credit_limit, 0.0) AS total_credit_limit,
    COALESCE(s.total_credit_balance, 0.0) AS total_credit_balance,
    COALESCE(s.avg_credit_utilization, 0.0) AS avg_credit_utilization,
    COALESCE(s.debt_to_income_ratio, 0.0) AS debt_to_income_ratio,
    COALESCE(s.loan_to_income_ratio, 0.0) AS loan_to_income_ratio,
    COALESCE(s.deposit_to_loan_ratio, 0.0) AS deposit_to_loan_ratio,
    COALESCE(s.risk_score, 0.0) AS risk_score,
    COALESCE(s.risk_category, 'LOW RISK') AS risk_category,
    s.last_calculated_at
FROM dim_customer c
LEFT JOIN customer_risk_summary s ON c.customer_id = s.customer_id;

-- 2. Loan Portfolio Risk View
CREATE VIEW IF NOT EXISTS v_loan_portfolio_risk AS
SELECT 
    l.loan_type,
    COUNT(l.loan_id) AS total_loans,
    COUNT(DISTINCT l.customer_id) AS distinct_borrowers,
    ROUND(SUM(l.loan_amount), 2) AS total_principal_issued,
    ROUND(SUM(l.outstanding_balance), 2) AS total_outstanding_balance,
    ROUND(AVG(l.interest_rate), 2) AS avg_interest_rate,
    ROUND(AVG(l.loan_term), 1) AS avg_term_months,
    SUM(CASE WHEN l.days_past_due > 0 THEN 1 ELSE 0 END) AS delinquent_loans_count,
    ROUND(100.0 * SUM(CASE WHEN l.days_past_due > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(l.loan_id), 0), 2) AS delinquency_rate_pct,
    SUM(CASE WHEN l.default_flag = 1 THEN 1 ELSE 0 END) AS defaulted_loans_count,
    ROUND(100.0 * SUM(CASE WHEN l.default_flag = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(l.loan_id), 0), 2) AS default_rate_pct,
    ROUND(SUM(CASE WHEN l.default_flag = 1 THEN l.outstanding_balance ELSE 0 END), 2) AS defaulted_exposure_amount
FROM fact_loan l
GROUP BY l.loan_type;

-- 3. Delinquency Aging Buckets View
CREATE VIEW IF NOT EXISTS v_delinquency_trends AS
SELECT 
    CASE 
        WHEN days_past_due = 0 THEN 'Current (0 DPD)'
        WHEN days_past_due BETWEEN 1 AND 30 THEN '30 Days (1-30 DPD)'
        WHEN days_past_due BETWEEN 31 AND 60 THEN '60 Days (31-60 DPD)'
        WHEN days_past_due BETWEEN 61 AND 90 THEN '90 Days (61-90 DPD)'
        ELSE 'Severe Delinquency / Default (90+ DPD)'
    END AS aging_bucket,
    COUNT(loan_id) AS loan_count,
    ROUND(SUM(outstanding_balance), 2) AS total_outstanding_exposure,
    ROUND(AVG(interest_rate), 2) AS avg_interest_rate,
    ROUND(100.0 * COUNT(loan_id) / (SELECT NULLIF(COUNT(*), 0) FROM fact_loan), 2) AS portfolio_share_pct
FROM fact_loan
GROUP BY aging_bucket;

-- 4. Credit Utilization Stress View
CREATE VIEW IF NOT EXISTS v_credit_utilization_stress AS
SELECT 
    CASE 
        WHEN utilization_ratio < 30 THEN 'Low Utilization (<30%)'
        WHEN utilization_ratio BETWEEN 30 AND 50 THEN 'Moderate Utilization (30-50%)'
        WHEN utilization_ratio BETWEEN 50.01 AND 75 THEN 'Elevated Utilization (50-75%)'
        WHEN utilization_ratio BETWEEN 75.01 AND 90 THEN 'High Stress (75-90%)'
        ELSE 'Critical Exhaustion (>90%)'
    END AS utilization_tier,
    COUNT(card_id) AS card_count,
    COUNT(DISTINCT customer_id) AS customer_count,
    ROUND(SUM(credit_limit), 2) AS total_credit_limit,
    ROUND(SUM(current_balance), 2) AS total_drawn_balance,
    ROUND(AVG(utilization_ratio), 2) AS avg_utilization_pct,
    SUM(CASE WHEN payment_status = 'Late' THEN 1 ELSE 0 END) AS late_paying_cards,
    ROUND(100.0 * SUM(CASE WHEN payment_status = 'Late' THEN 1 ELSE 0 END) / NULLIF(COUNT(card_id), 0), 2) AS late_payment_rate_pct
FROM fact_credit_card
GROUP BY utilization_tier;

-- 5. Demographic Risk Patterns View
CREATE VIEW IF NOT EXISTS v_demographic_risk_patterns AS
SELECT 
    c.occupation,
    c.employment_type,
    CASE 
        WHEN c.age < 25 THEN 'Under 25'
        WHEN c.age BETWEEN 25 AND 34 THEN '25-34'
        WHEN c.age BETWEEN 35 AND 49 THEN '35-49'
        WHEN c.age BETWEEN 50 AND 64 THEN '50-64'
        ELSE '65+'
    END AS age_group,
    CASE 
        WHEN c.annual_income < 35000 THEN 'Low Income (<$35k)'
        WHEN c.annual_income BETWEEN 35000 AND 75000 THEN 'Middle Income ($35k-$75k)'
        WHEN c.annual_income BETWEEN 75001 AND 150000 THEN 'Upper Middle ($75k-$150k)'
        ELSE 'High Net Worth (>$150k)'
    END AS income_bracket,
    COUNT(c.customer_id) AS total_customers,
    ROUND(AVG(s.risk_score), 2) AS avg_risk_score,
    ROUND(AVG(s.debt_to_income_ratio), 2) AS avg_debt_to_income,
    ROUND(AVG(s.avg_credit_utilization), 2) AS avg_credit_utilization,
    SUM(CASE WHEN s.risk_category IN ('HIGH RISK', 'CRITICAL / REVIEW REQUIRED') THEN 1 ELSE 0 END) AS high_risk_customer_count,
    ROUND(100.0 * SUM(CASE WHEN s.risk_category IN ('HIGH RISK', 'CRITICAL / REVIEW REQUIRED') THEN 1 ELSE 0 END) / NULLIF(COUNT(c.customer_id), 0), 2) AS high_risk_percentage
FROM dim_customer c
LEFT JOIN customer_risk_summary s ON c.customer_id = s.customer_id
GROUP BY c.occupation, c.employment_type, age_group, income_bracket;

-- 6. Executive KPI Summary View
CREATE VIEW IF NOT EXISTS v_executive_kpi_summary AS
SELECT 
    (SELECT COUNT(*) FROM dim_customer) AS total_customers,
    (SELECT ROUND(COALESCE(SUM(loan_amount), 0), 2) FROM fact_loan) AS total_loan_exposure,
    (SELECT ROUND(COALESCE(SUM(outstanding_balance), 0), 2) FROM fact_loan) AS total_outstanding_loan_balance,
    (SELECT ROUND(COALESCE(SUM(balance), 0), 2) FROM fact_deposit) AS total_deposit_balance,
    (SELECT ROUND(COALESCE(SUM(credit_limit), 0), 2) FROM fact_credit_card) AS total_credit_limit,
    (SELECT ROUND(COALESCE(SUM(current_balance), 0), 2) FROM fact_credit_card) AS total_credit_drawn,
    (SELECT COUNT(*) FROM customer_risk_summary WHERE risk_category IN ('HIGH RISK', 'CRITICAL / REVIEW REQUIRED')) AS high_risk_customers_count,
    (SELECT ROUND(100.0 * COUNT(*) / NULLIF((SELECT COUNT(*) FROM dim_customer), 0), 2) 
     FROM customer_risk_summary WHERE risk_category IN ('HIGH RISK', 'CRITICAL / REVIEW REQUIRED')) AS high_risk_percentage,
    (SELECT ROUND(100.0 * SUM(default_flag) / NULLIF(COUNT(*), 0), 2) FROM fact_loan) AS loan_default_rate_pct,
    (SELECT ROUND(100.0 * SUM(CASE WHEN days_past_due > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) FROM fact_loan) AS loan_delinquency_rate_pct,
    (SELECT ROUND(AVG(utilization_ratio), 2) FROM fact_credit_card) AS avg_credit_utilization_pct,
    (SELECT ROUND(AVG(risk_score), 2) FROM customer_risk_summary) AS portfolio_avg_risk_score;
