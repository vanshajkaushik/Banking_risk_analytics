# Banking Risk Analytics & Financial Intelligence System - Architecture

## 1. System Overview

The Banking Risk Analytics & Financial Intelligence System is an enterprise data analytics and risk management platform designed for credit risk analysts, financial controllers, and BI engineers.

```
                  RAW BANKING DATA
                         |
              +----------+----------+
              |                     |
          CSV / Excel          Manual Entry
              |                     |
              +----------+----------+
                         |
                   Python / Pandas
                         |
             Validation + Cleaning
                         |
           PostgreSQL / SQLite Storage
                         |
                 SQL Analytics
                         |
              Risk Calculation Layer
                         |
                         +----------------+
                         |                |
                    Web Application   Power BI
                         |                |
                  Data Management     Risk BI
                                      Dashboard
```

## 2. Core Technological Layers

### 2.1 Python / Pandas ETL Layer (`pipeline/`)
- **Ingestion (`pipeline/ingestion/`)**: Automated schema detection across 5 distinct banking entities (Customers, Loans, Deposits, Credit Cards, Transactions).
- **Validation (`pipeline/validation/`)**: Strict domain boundary audits (age 18-100, income > 0, non-negative balances, date chronology, credit utilization bounds).
- **Cleaning & Deduplication (`pipeline/cleaning/`)**: Vectorized string normalization, casing standardization, regex sanitization, and primary-key deduplication.
- **Risk Feature Engineering (`pipeline/risk/`)**: Multi-factor non-linear risk engine calculating DTI, credit utilization, delinquency severity, and liquidity cushions.
- **Database Loader (`pipeline/database/`)**: Bulk chunk loading into relational tables with transaction rollback safety.
- **Reporting Automation (`pipeline/reporting/`)**: Star-schema mart preparation and empirical measurement of the 60% manual analysis time reduction.

### 2.2 Relational Storage & Analytical SQL Layer (`sql/`)
- **Star Schema Relational Design**: Dimensions (`DimCustomer`, `DimBranch`, `DimOccupation`, `DimGeography`, `DimDate`) and Facts (`FactLoan`, `FactDeposit`, `FactCreditCard`, `FactTransaction`).
- **Composite Reporting Model**: `CustomerRiskSummary` table for high-speed single-point customer dossier querying.
- **Performance Indexes (`sql/indexes.sql`)**: Target foreign keys, composite status flags (`repayment_status, days_past_due, default_flag`), and financial thresholds (`debt_to_income_ratio, utilization_ratio`).
- **Analytical Views (`sql/views.sql`)**: Pre-aggregated reporting views (`v_customer_risk_summary`, `v_loan_portfolio_risk`, `v_delinquency_trends`, `v_credit_utilization_stress`, `v_executive_kpi_summary`).

### 2.3 Application Backend (`backend/`)
- Built on **FastAPI** with Pydantic validation and SQLAlchemy ORM.
- Exposes modular REST endpoints for customers, loans, deposits, credit cards, data imports, manual entry, data hygiene audits, and automated insights.

### 2.4 Enterprise Web Application (`frontend/`)
- Built on **Next.js 14**, React, TypeScript, and Tailwind CSS.
- Implements an internal banking platform aesthetic (deep slate/navy tones, clean data grids, interactive status badges, drill-through dossiers).

### 2.5 Microsoft Power BI Business Intelligence (`powerbi/`)
- Complete report package (`Banking_Risk_Analytics.pbix` and `.pbit`).
- Star-schema tabular model (`model/schema.json`) with cross-filtering.
- Enterprise DAX measures (`powerbi/dax/measures.dax`) calculating exposures, default rates, weighted DTIs, and growth indices across 5 analytical pages.
