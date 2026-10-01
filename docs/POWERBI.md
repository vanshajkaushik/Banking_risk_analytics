# Banking Risk Analytics - Microsoft Power BI Solution Architecture

## 1. Overview

Microsoft Power BI provides the primary business intelligence, executive risk reporting, and interactive discovery layer for the Banking Risk Analytics & Financial Intelligence System.

- **Primary Artifact**: `powerbi/Banking_Risk_Analytics.pbix`
- **Template Artifact**: `powerbi/Banking_Risk_Analytics.pbit`
- **Model Definition**: `powerbi/model/schema.json` (Tabular Object Model)
- **DAX Measures**: `powerbi/dax/measures.dax`

---

## 2. Star Schema Architecture

```
                               DimDate [full_date]
                                      |
                                      v
DimCustomer [customer_id] (1) -----> (*) FactLoan [customer_id]
     |
     +-----> (*) FactDeposit [customer_id]
     |
     +-----> (*) FactCreditCard [customer_id]
     |
     +-----> (*) FactTransaction [customer_id]
     |
     +-----> (1) CustomerRiskSummary [customer_id]
     |
     +-----> (1) DimBranch [branch_id]
     |
     +-----> (1) DimOccupation [occupation]
     |
     +-----> (1) DimGeography [city, state]
```

All relationships are configured with **1-to-Many** cardinality and **Single/Bi-directional** cross-filtering enabled.

---

## 3. Power BI Report Pages

### Page 1: Executive Risk Overview
- **KPI Cards**:
  - `Total Customers`
  - `Total Loan Exposure`
  - `Total Outstanding Loan Balance`
  - `Total Deposits`
  - `Credit Exposure`
  - `High-Risk Customers`
  - `Default Rate %`
  - `Delinquency Rate %`
- **Visuals**:
  - Donut Chart: Risk Distribution (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL REVIEW`)
  - Clustered Bar: Loan Exposure by Risk Category
  - Histogram: Credit Utilization Distribution
  - Map / Matrix: Risk Concentration by Geography & Branch
- **Slicers**:
  - Calendar Date Range, Age Group, Gender, Occupation, Income Band, Region, Loan Type, Risk Category.

### Page 2: Customer Risk Segmentation
- **Visuals**:
  - Clustered Column: Risk Distribution across Age Groups
  - Clustered Column: Risk Distribution across Income Tiers
  - Bar Chart: Average Risk Score by Occupation
  - Scatter Plot: Revolving Credit Utilization % (X-Axis) vs Debt-to-Income % (Y-Axis)
  - Heatmap: Multi-dimensional risk concentration across employment types and education

### Page 3: Loan Risk Analysis
- **KPIs**:
  - `Total Loan Exposure`, `Outstanding Balance`, `Default Rate %`, `Delinquency Rate %`, `Average Interest Rate`
- **Visuals**:
  - Treemap / Bar: Loan Exposure by Asset Class (Mortgages, Auto, Personal, Commercial, Student)
  - Stacked Bar: Delinquency Aging Buckets (Current, 1-30 DPD, 31-60 DPD, 61-90 DPD, 90+ DPD)
  - Line Chart: Delinquency and Default Migration Trends
  - Scatter Chart: Loan Principal vs Risk Score

### Page 4: Credit Card & Deposit Behavior
- **Credit Cards**:
  - Total Credit Limit vs Drawn Balance
  - Utilization Stress Tiers (<30%, 30-50%, 50-75%, 75-90%, >90%)
  - Payment Behavior (Current, Full Payment, Late, Minimum Only)
- **Deposits**:
  - Total Deposit Balance by Account Type (Checking, Savings, Money Market, CD)
  - Deposit-to-Loan Cushion Buffer Ratio
  - Quarterly Deposit Growth %

### Page 5: Customer Risk Profile (Drill-Through Target)
- **Drill-Through Action**: Right-click any customer ID or name from Pages 1-4, select **Drill-Through → Customer Risk Profile**.
- **Visuals**:
  - Customer Profile Card (ID, Demographics, Income, Tenure)
  - Multi-Factor Risk Scorecard (DTI, Card Utilization, Max DPD, Default Flag, Composite Score)
  - Table: Active Loan Obligations & Repayment History
  - Table: Active Credit Cards & Utilization Gauges
  - Table: Deposit Accounts & Balances
  - Table: Recent Transactions Log

---

## 4. DAX Measure Library Highlights

```dax
// Exposure
Total Loan Exposure = SUM(FactLoan[loan_amount])
Total Outstanding Balance = SUM(FactLoan[outstanding_balance])
Total Deposits = SUM(FactDeposit[balance])

// Risk & Delinquency Rates
Defaulted Loans Count = CALCULATE(COUNTROWS(FactLoan), FactLoan[default_flag] = 1)
Loan Default Rate % = DIVIDE([Defaulted Loans Count], COUNTROWS(FactLoan), 0) * 100

Delinquent Loans Count = CALCULATE(COUNTROWS(FactLoan), FactLoan[days_past_due] > 0)
Loan Delinquency Rate % = DIVIDE([Delinquent Loans Count], COUNTROWS(FactLoan), 0) * 100

High Risk Customer Count = CALCULATE([Total Customers], CustomerRiskSummary[risk_category] IN {"HIGH RISK", "CRITICAL / REVIEW REQUIRED"})
High Risk Customer % = DIVIDE([High Risk Customer Count], [Total Customers], 0) * 100

Weighted Average DTI % = DIVIDE(SUM(CustomerRiskSummary[monthly_debt_obligations]), DIVIDE(SUM(DimCustomer[annual_income]), 12, 0), 0) * 100
Average Credit Utilization % = AVERAGE(FactCreditCard[utilization_ratio])
Deposit-to-Loan Cushion % = DIVIDE([Total Deposits], [Total Outstanding Balance], 0) * 100
```
