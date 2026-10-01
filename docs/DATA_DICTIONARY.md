# Banking Risk Analytics - Data Dictionary

This document provides complete field-by-field definitions, data types, constraints, and business rules across all dimensions, facts, and analytical summary tables.

---

## 1. Dimensions

### 1.1 `dim_customer`
| Column Name | Data Type | Constraint | Description & Business Rules |
| :--- | :--- | :--- | :--- |
| `customer_id` | VARCHAR(32) | PRIMARY KEY | Unique customer identifier (e.g., `CUST_000001`). |
| `customer_code` | VARCHAR(32) | UNIQUE, NOT NULL | Account holder reference code (e.g., `BNK-100001`). |
| `age` | INTEGER | NOT NULL | Customer age in years. Enforces domain boundary: `18 <= age <= 100`. |
| `gender` | VARCHAR(16) | NOT NULL | Standardized gender identity (`Male`, `Female`, `Other`). |
| `occupation` | VARCHAR(64) | NOT NULL | Title-cased profession title linked to occupational baseline risk. |
| `marital_status` | VARCHAR(32) | NOT NULL | Marital status (`Single`, `Married`, `Divorced`). |
| `education` | VARCHAR(64) | NOT NULL | Highest attained level (`High School`, `Bachelor's`, `Master's`, `Doctorate`). |
| `city` | VARCHAR(64) | NOT NULL | Primary residential municipality. |
| `state` | VARCHAR(64) | NOT NULL | Two-letter state postal code. |
| `branch_id` | VARCHAR(32) | NOT NULL | Foreign key referencing `dim_branch.branch_id`. |
| `annual_income` | NUMERIC(14, 2) | NOT NULL, > 0 | Gross verified annual income in USD. Must be strictly positive. |
| `employment_type` | VARCHAR(64) | NOT NULL | Contract category (`Full-Time`, `Part-Time`, `Self-Employed`, `Retired`). |
| `account_tenure` | INTEGER | NOT NULL, >= 0 | Number of completed years customer has maintained accounts with the bank. |
| `customer_since` | DATE | NOT NULL | Date account relationship was first initiated (`YYYY-MM-DD`). |
| `status` | VARCHAR(32) | DEFAULT 'Active' | Customer status (`Active`, `Dormant`, `Suspended`). |

---

## 2. Fact Tables

### 2.1 `fact_loan`
| Column Name | Data Type | Constraint | Description & Business Rules |
| :--- | :--- | :--- | :--- |
| `loan_id` | VARCHAR(32) | PRIMARY KEY | Unique contract identifier (e.g., `LOAN_0000001`). |
| `customer_id` | VARCHAR(32) | FK to `dim_customer` | Borrower customer identifier. |
| `loan_type` | VARCHAR(32) | NOT NULL | Asset class (`Mortgage`, `Auto Loan`, `Personal Loan`, `Commercial Loan`, `Student Loan`). |
| `loan_amount` | NUMERIC(14, 2) | NOT NULL, > 0 | Original principal disbursement amount. |
| `interest_rate` | NUMERIC(5, 2) | NOT NULL, 0.5-40% | Annualized fixed contract rate. |
| `loan_term` | INTEGER | NOT NULL | Total amortization duration in months (e.g., 36, 60, 360). |
| `loan_start_date` | DATE | NOT NULL | Disbursal inception date. |
| `loan_end_date` | DATE | NOT NULL | Maturity date. Must be strictly after `loan_start_date`. |
| `monthly_installment` | NUMERIC(12, 2) | NOT NULL, >= 0 | Standard amortized monthly payment obligation. |
| `outstanding_balance` | NUMERIC(14, 2) | NOT NULL, >= 0 | Remaining unpaid principal balance. |
| `repayment_status` | VARCHAR(32) | NOT NULL | Current status (`Current`, `Delinquent`, `Default`). |
| `days_past_due` | INTEGER | NOT NULL, >= 0 | Count of overdue days (`0 = current`, `1-30`, `31-60`, `61-90`, `90+`). |
| `default_flag` | INTEGER | 0 or 1 | 1 indicates 90+ DPD default status, 0 otherwise. |

### 2.2 `fact_deposit`
| Column Name | Data Type | Constraint | Description |
| :--- | :--- | :--- | :--- |
| `deposit_id` | VARCHAR(32) | PRIMARY KEY | Unique deposit account identifier. |
| `customer_id` | VARCHAR(32) | FK to `dim_customer` | Primary account owner. |
| `account_type` | VARCHAR(32) | NOT NULL | Product tier (`Checking`, `Savings`, `Money Market`, `Certificate of Deposit`). |
| `deposit_date` | DATE | NOT NULL | Inception or last statement date. |
| `deposit_amount` | NUMERIC(14, 2) | NOT NULL, >= 0 | Most recent credit inflow. |
| `balance` | NUMERIC(14, 2) | NOT NULL, >= 0 | Current ledger balance held. |
| `interest_rate` | NUMERIC(5, 2) | NOT NULL | Annual Percentage Yield (APY). |
| `account_status` | VARCHAR(32) | DEFAULT 'Active' | Status of account (`Active`, `Frozen`, `Closed`). |

### 2.3 `fact_credit_card`
| Column Name | Data Type | Constraint | Description |
| :--- | :--- | :--- | :--- |
| `card_id` | VARCHAR(32) | PRIMARY KEY | Unique revolving card account identifier. |
| `customer_id` | VARCHAR(32) | FK to `dim_customer` | Cardholder identifier. |
| `card_type` | VARCHAR(32) | NOT NULL | Product line (`Standard Cashback`, `Platinum Rewards`, `Premier Travel`, `Secured Credit`). |
| `credit_limit` | NUMERIC(14, 2) | NOT NULL, > 0 | Maximum approved revolving credit line. |
| `current_balance` | NUMERIC(14, 2) | NOT NULL, >= 0 | Unsettled drawn revolving balance. |
| `available_credit` | NUMERIC(14, 2) | NOT NULL, >= 0 | `credit_limit - current_balance`. |
| `utilization_ratio` | NUMERIC(6, 2) | NOT NULL, 0-150% | `(current_balance / credit_limit) * 100`. |
| `minimum_payment` | NUMERIC(12, 2) | NOT NULL, >= 0 | Scheduled minimum required payment. |
| `payment_amount` | NUMERIC(12, 2) | NOT NULL, >= 0 | Actual payment submitted on last cycle. |
| `payment_status` | VARCHAR(32) | NOT NULL | Behavioral status (`Current`, `Late`, `Minimum Only`, `Full Payment`). |
| `statement_date` | DATE | NOT NULL | Billing statement closure date. |

---

## 3. Analytical Summary Table

### 3.1 `customer_risk_summary`
| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| `customer_id` | VARCHAR(32) | PRIMARY KEY, references `dim_customer.customer_id`. |
| `total_loans` | INTEGER | Count of active and closed loans assigned to customer. |
| `total_loan_exposure` | NUMERIC(14, 2) | Sum of all loan principal amounts disbursed. |
| `total_outstanding_balance` | NUMERIC(14, 2) | Total remaining unpaid debt liabilities across all loans. |
| `max_days_past_due` | INTEGER | Maximum overdue days recorded across all customer loan contracts. |
| `has_default` | INTEGER | 1 if customer has at least one defaulted loan (90+ DPD), 0 otherwise. |
| `total_deposits` | INTEGER | Count of deposit accounts maintained. |
| `total_deposit_balance` | NUMERIC(14, 2) | Aggregate cash balance across checking, savings, MM, and CDs. |
| `total_credit_limit` | NUMERIC(14, 2) | Aggregate revolving line of credit across all cards. |
| `total_credit_balance` | NUMERIC(14, 2) | Total drawn revolving credit card balance. |
| `avg_credit_utilization` | NUMERIC(6, 2) | Average revolving credit line utilization percentage. |
| `monthly_debt_obligations`| NUMERIC(14, 2) | Sum of monthly loan installments + credit card minimum payments. |
| `debt_to_income_ratio` | NUMERIC(6, 2) | `(monthly_debt_obligations / (annual_income / 12)) * 100`. |
| `loan_to_income_ratio` | NUMERIC(6, 2) | `total_outstanding_balance / annual_income`. |
| `deposit_to_loan_ratio`| NUMERIC(6, 2) | Liquidity cushion indicator: `total_deposit_balance / total_outstanding_balance`. |
| `risk_score` | NUMERIC(5, 2) | Composite risk score normalized on 0.00 to 100.00 scale. |
| `risk_category` | VARCHAR(32) | Segment: `LOW RISK`, `MEDIUM RISK`, `HIGH RISK`, `CRITICAL / REVIEW REQUIRED`. |
| `last_calculated_at` | TIMESTAMP | Audit timestamp of last scoring execution. |
