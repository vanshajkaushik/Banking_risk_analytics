# Banking Risk Analytics - SQL Analytical Layer & Performance Architecture

## 1. Overview

The SQL analytics layer provides relational persistence, transactional consistency, and analytical views for high-speed reporting across 100,000+ banking facts.

---

## 2. Analytical Views Catalog

### 2.1 `v_customer_risk_summary`
- **Purpose**: Combines demographic attributes from `dim_customer` with pre-computed financial indicators and risk scores from `customer_risk_summary`.
- **Primary Consumers**: Power BI Customer Directory, FastAPI `/api/customers` paginated endpoint.

### 2.2 `v_loan_portfolio_risk`
- **Purpose**: Aggregates loans by asset class (`Mortgage`, `Auto Loan`, `Personal Loan`, `Commercial Loan`, `Student Loan`) to calculate total issued principal, outstanding balance, average interest rate, and delinquency/default rates.
- **Primary Consumers**: Power BI Page 3 (Loan Risk Analysis), Executive Dashboard.

### 2.3 `v_delinquency_trends`
- **Purpose**: Segments loans into standard delinquency aging buckets (`Current (0 DPD)`, `30 Days (1-30 DPD)`, `60 Days (31-60 DPD)`, `90 Days (61-90 DPD)`, `Severe Delinquency / Default (90+ DPD)`).
- **Primary Consumers**: Delinquency migration tracking and early-loss provisioning.

### 2.4 `v_credit_utilization_stress`
- **Purpose**: Evaluates revolving card exposure across 5 utilization tiers (`<30%`, `30-50%`, `50-75%`, `75-90%`, `>90%`) and correlates utilization stress with late payments.
- **Primary Consumers**: Liquidity risk monitoring, credit card management.

### 2.5 `v_demographic_risk_patterns`
- **Purpose**: Multi-dimensional aggregation grouping risk metrics across occupations, employment types, age groups, and income tiers.
- **Primary Consumers**: Power BI Page 2 (Customer Risk Segmentation).

### 2.6 `v_executive_kpi_summary`
- **Purpose**: Generates high-level executive KPI metrics (Total Customers, Total Loan Exposure, Deposits, High-Risk Count, Default Rate, Delinquency Rate) in a single fast execution.
- **Primary Consumers**: FastAPI `/api/analytics/kpis`, Executive Overview.

---

## 3. Performance Optimization & Indexes

### Indexing Rationale:
1. **Foreign Key Indexes**:
   - `idx_loan_customer_id ON fact_loan(customer_id)`
   - `idx_deposit_customer_id ON fact_deposit(customer_id)`
   - `idx_card_customer_id ON fact_credit_card(customer_id)`
   - **Benefit**: Transforms expensive sequential table scans during customer joins into indexed B-Tree lookups ($O(N) \to O(\log N)$).
2. **Composite Filtering Indexes**:
   - `idx_loan_composite_risk ON fact_loan(repayment_status, days_past_due, default_flag)`
   - `idx_card_composite_stress ON fact_credit_card(utilization_ratio, payment_status)`
   - `idx_risk_summary_composite ON customer_risk_summary(risk_category, debt_to_income_ratio, avg_credit_utilization)`
   - **Benefit**: Allows the query engine to satisfy complex multi-condition analytical queries directly from the index tree without fetching row pages from disk.
3. **Temporal Search Indexes**:
   - `idx_loan_start_date ON fact_loan(loan_start_date)`
   - `idx_transaction_date ON fact_transaction(transaction_date)`
   - **Benefit**: Dramatically accelerates date slicers and quarterly growth calculations in Power BI and SQL.
