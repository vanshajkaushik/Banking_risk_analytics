-- ============================================================
-- BANKING RISK ANALYTICS - ANALYTICAL SQL QUERIES & BENCHMARKS
-- Diagnostic, Stress-Testing, and Segment Discovery Queries
-- ============================================================

-- Query 1: Top 50 Critical Exposure Customers (Multi-factor Stress)
-- Finds customers with moderate income, DTI > 50%, Utilization > 75%, and Delinquency
SELECT 
    c.customer_id,
    c.customer_code,
    c.occupation,
    c.city,
    c.state,
    c.annual_income,
    s.total_outstanding_balance AS outstanding_loans,
    s.total_credit_balance AS drawn_credit,
    s.avg_credit_utilization,
    s.debt_to_income_ratio,
    s.max_days_past_due,
    s.risk_score,
    s.risk_category
FROM dim_customer c
JOIN customer_risk_summary s ON c.customer_id = s.customer_id
WHERE s.risk_category IN ('HIGH RISK', 'CRITICAL / REVIEW REQUIRED')
ORDER BY s.risk_score DESC, s.total_outstanding_balance DESC
LIMIT 50;

-- Query 2: Risk Concentration by Geography & Branch
SELECT 
    b.branch_name,
    b.city,
    b.state,
    COUNT(c.customer_id) AS total_customers,
    ROUND(SUM(s.total_loan_exposure), 2) AS total_exposure,
    ROUND(SUM(s.total_outstanding_balance), 2) AS total_outstanding,
    ROUND(AVG(s.risk_score), 2) AS avg_branch_risk_score,
    SUM(CASE WHEN s.risk_category IN ('HIGH RISK', 'CRITICAL / REVIEW REQUIRED') THEN 1 ELSE 0 END) AS high_risk_customers,
    ROUND(100.0 * SUM(CASE WHEN s.risk_category IN ('HIGH RISK', 'CRITICAL / REVIEW REQUIRED') THEN 1 ELSE 0 END) / NULLIF(COUNT(c.customer_id), 0), 2) AS branch_risk_concentration_pct
FROM dim_branch b
JOIN dim_customer c ON b.branch_id = c.branch_id
LEFT JOIN customer_risk_summary s ON c.customer_id = s.customer_id
GROUP BY b.branch_id, b.branch_name, b.city, b.state
HAVING COUNT(c.customer_id) > 10
ORDER BY branch_risk_concentration_pct DESC;

-- Query 3: Multi-Account Cross-Exposure Stress Matrix
-- Evaluates customers with both active loans AND credit cards experiencing payment distress
SELECT 
    c.customer_id,
    c.annual_income,
    COUNT(DISTINCT l.loan_id) AS active_loans_count,
    ROUND(SUM(l.outstanding_balance), 2) AS loan_balance,
    COUNT(DISTINCT cc.card_id) AS active_cards_count,
    ROUND(SUM(cc.current_balance), 2) AS card_balance,
    MAX(l.days_past_due) AS max_loan_dpd,
    MAX(CASE WHEN cc.payment_status = 'Late' THEN 1 ELSE 0 END) AS card_late_flag,
    s.risk_score,
    s.risk_category
FROM dim_customer c
JOIN fact_loan l ON c.customer_id = l.customer_id
JOIN fact_credit_card cc ON c.customer_id = cc.customer_id
JOIN customer_risk_summary s ON c.customer_id = s.customer_id
WHERE l.days_past_due > 30 OR cc.payment_status = 'Late'
GROUP BY c.customer_id, c.annual_income, s.risk_score, s.risk_category
ORDER BY s.risk_score DESC;

-- Query 4: Deposit-to-Loan Cushion Analysis (Liquidity Buffers)
SELECT 
    CASE 
        WHEN s.deposit_to_loan_ratio >= 1.0 THEN 'Fully Collateralized / Stable (>100%)'
        WHEN s.deposit_to_loan_ratio BETWEEN 0.5 AND 0.999 THEN 'Moderate Buffer (50-100%)'
        WHEN s.deposit_to_loan_ratio BETWEEN 0.1 AND 0.499 THEN 'Low Liquidity Cushion (10-50%)'
        ELSE 'Severe Liquidity Deficit (<10%)'
    END AS liquidity_cushion_tier,
    COUNT(c.customer_id) AS customer_count,
    ROUND(SUM(s.total_outstanding_balance), 2) AS total_loan_exposure,
    ROUND(SUM(s.total_deposit_balance), 2) AS total_deposits_held,
    ROUND(AVG(s.risk_score), 2) AS avg_risk_score,
    ROUND(100.0 * SUM(CASE WHEN s.has_default = 1 THEN 1 ELSE 0 END) / NULLIF(COUNT(c.customer_id), 0), 2) AS default_rate_pct
FROM dim_customer c
JOIN customer_risk_summary s ON c.customer_id = s.customer_id
WHERE s.total_loans > 0
GROUP BY liquidity_cushion_tier
ORDER BY avg_risk_score DESC;
