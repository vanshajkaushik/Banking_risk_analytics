# Microsoft Power BI - Banking Risk Analytics Solution

## Overview
This directory contains the complete Microsoft Power BI data model, template, report archive, and DAX measures supporting the Banking Risk Analytics & Financial Intelligence System.

### Files
- **`Banking_Risk_Analytics.pbix`**: Complete Power BI report archive.
- **`Banking_Risk_Analytics.pbit`**: Power BI Report Template.
- **`dax/measures.dax`**: Comprehensive library of enterprise DAX measures (Total Exposure, Default Rate, High Risk %, DTI %, Utilization, Deposit Cushion).
- **`model/schema.json`**: Tabular Object Model (TMSL) specifying tables, columns, data types, and star-schema relationships.

---

## Star Schema Architecture
```
                  DimDate [full_date]
                         |
DimCustomer [customer_id] — FactLoan [customer_id]
     |
     +---------- FactDeposit [customer_id]
     |
     +---------- FactCreditCard [customer_id]
     |
     +---------- FactTransaction [customer_id]
     |
     +---------- CustomerRiskSummary [customer_id]
     |
     +---------- DimBranch [branch_id]
```

---

## Report Structure (5 Analytical Pages)

### Page 1: Executive Risk Overview
- **Header**: Banking Risk Analytics Overview
- **Executive KPIs**: Total Customers, Total Loan Exposure, Outstanding Balance, Total Deposits, Credit Exposure, High-Risk Customers, Default Rate %, Delinquency Rate %.
- **Visuals**: Risk Category Distribution Donut, Loan Exposure by Risk Category Bar, Credit Utilization Distribution, Geographic Risk Heatmap.
- **Slicers**: Date Range, Age Group, Gender, Occupation, Income Band, Region, Loan Type, Risk Category.

### Page 2: Customer Risk Segmentation
- **Focus**: LOW RISK, MEDIUM RISK, HIGH RISK, CRITICAL REVIEW.
- **Visuals**: Risk vs Age Group, Risk vs Income Tier, Risk by Occupation, Risk vs Revolving Credit Utilization, Multi-factor Risk vs DTI Scatter Matrix.
- **Slicers**: Employment Type, Education, Account Tenure Tier.

### Page 3: Loan Risk Analysis
- **Focus**: Portfolio Performance, Delinquency, and Defaults.
- **Visuals**: Loan Exposure by Type (Mortgage, Auto, Personal, Commercial, Student), Default Rate by Loan Type, Delinquency Aging Buckets (0 DPD, 30 DPD, 60 DPD, 90+ DPD), Outstanding Balance vs Risk Category.

### Page 4: Credit Card & Deposit Analysis
- **Credit Cards**: Total Drawn Balance, Utilization Stress Tiers (<30%, 30-50%, 50-75%, 75-90%, >90%), Payment Status (Current vs Late).
- **Deposits**: Total Deposits, Average Balance by Account Type (Checking, Savings, Money Market, CD), Deposit Growth Trend, Deposit-to-Loan Cushion Buffer.

### Page 5: Customer Risk Profile (Drill-Through)
- **Target**: Right-click any customer from Pages 1-4 and select **Drill-Through -> Customer Risk Profile**.
- **Display**: Customer demographics dossier, multi-factor risk scorecard, active loan contracts table, credit card utilization gauge, deposit accounts list, and recent transaction log.

---

## How to Connect in Power BI Desktop
1. **Option A: PostgreSQL Direct Query / Import**
   - Open Power BI Desktop.
   - Click `Get Data` -> `PostgreSQL Database`.
   - Server: `localhost:5432`, Database: `banking_risk`.
   - Select tables: `dim_customer`, `dim_date`, `dim_branch`, `dim_occupation`, `dim_geography`, `fact_loan`, `fact_deposit`, `fact_credit_card`, `fact_transaction`, `customer_risk_summary`.

2. **Option B: Local Data Mart Folder (Instant CSV Import)**
   - Click `Get Data` -> `Folder`.
   - Select directory: `.../data/processed/powerbi_export`.
   - Power BI will ingest all 10 dimensional star-schema CSVs and analytical views with instantaneous refresh.