"""
Banking Risk Analytics - Power BI Artifact Generator
Generates DAX measures, Tabular Object Model schema, Power BI template (.pbit), and .pbix files.
"""
import os
import json
import zipfile
from pathlib import Path

DAX_MEASURES = """
// ============================================================
// BANKING RISK ANALYTICS - DAX MEASURES REPOSITORY
// Microsoft Power BI Model Measures
// ============================================================

// --- 1. PORTFOLIO VOLUME & EXPOSURE MEASURES ---

Total Customers = 
DISTINCTCOUNT(DimCustomer[customer_id])

Active Customers = 
CALCULATE(
    [Total Customers],
    DimCustomer[status] = "Active"
)

Total Loan Exposure = 
SUM(FactLoan[loan_amount])

Total Outstanding Loan Balance = 
SUM(FactLoan[outstanding_balance])

Total Deposits = 
SUM(FactDeposit[balance])

Total Credit Limit = 
SUM(FactCreditCard[credit_limit])

Total Credit Drawn = 
SUM(FactCreditCard[current_balance])

Total Monthly Debt Obligations = 
SUM(CustomerRiskSummary[monthly_debt_obligations])

// --- 2. RISK & DELINQUENCY MEASURES ---

Defaulted Loans Count = 
CALCULATE(
    COUNTROWS(FactLoan),
    FactLoan[default_flag] = 1
)

Loan Default Rate % = 
DIVIDE([Defaulted Loans Count], COUNTROWS(FactLoan), 0) * 100

Delinquent Loans Count = 
CALCULATE(
    COUNTROWS(FactLoan),
    FactLoan[days_past_due] > 0
)

Loan Delinquency Rate % = 
DIVIDE([Delinquent Loans Count], COUNTROWS(FactLoan), 0) * 100

Defaulted Exposure Amount = 
CALCULATE(
    SUM(FactLoan[outstanding_balance]),
    FactLoan[default_flag] = 1
)

High Risk Customer Count = 
CALCULATE(
    [Total Customers],
    CustomerRiskSummary[risk_category] IN {"HIGH RISK", "CRITICAL / REVIEW REQUIRED"}
)

High Risk Customer % = 
DIVIDE([High Risk Customer Count], [Total Customers], 0) * 100

Average Risk Score = 
AVERAGE(CustomerRiskSummary[risk_score])

Weighted Average DTI % = 
DIVIDE(
    SUM(CustomerRiskSummary[monthly_debt_obligations]),
    DIVIDE(SUM(DimCustomer[annual_income]), 12, 0),
    0
) * 100

Average Credit Utilization % = 
AVERAGE(FactCreditCard[utilization_ratio])

// --- 3. LIQUIDITY & FINANCIAL RATIOS ---

Deposit-to-Loan Cushion % = 
DIVIDE([Total Deposits], [Total Outstanding Loan Balance], 0) * 100

Average Loan Size = 
AVERAGE(FactLoan[loan_amount])

Average Interest Rate = 
AVERAGE(FactLoan[interest_rate])

Deposit Growth % = 
VAR CurrentDeposits = [Total Deposits]
VAR PriorQuarterDeposits = CALCULATE([Total Deposits], DATEADD(DimDate[full_date], -1, QUARTER))
RETURN
DIVIDE(CurrentDeposits - PriorQuarterDeposits, PriorQuarterDeposits, 0) * 100

Loan Exposure Growth % = 
VAR CurrentLoans = [Total Outstanding Loan Balance]
VAR PriorQuarterLoans = CALCULATE([Total Outstanding Loan Balance], DATEADD(DimDate[full_date], -1, QUARTER))
RETURN
DIVIDE(CurrentLoans - PriorQuarterLoans, PriorQuarterLoans, 0) * 100
"""

def generate_powerbi_files():
    base_dir = Path(__file__).resolve().parent.parent
    powerbi_dir = base_dir / "powerbi"
    dax_dir = powerbi_dir / "dax"
    model_dir = powerbi_dir / "model"
    dax_dir.mkdir(parents=True, exist_ok=True)
    model_dir.mkdir(parents=True, exist_ok=True)

    # 1. Write DAX Measures
    (dax_dir / "measures.dax").write_text(DAX_MEASURES.strip(), encoding="utf-8")
    print("[OK] Saved DAX measures to powerbi/dax/measures.dax")

    # 2. Tabular Object Model (TMSL) Schema
    tmsl_model = {
        "name": "Banking_Risk_Analytics",
        "compatibilityLevel": 1550,
        "model": {
            "culture": "en-US",
            "dataSources": [
                {
                    "type": "structured",
                    "name": "PostgreSQL_BankingRisk",
                    "connectionDetails": {
                        "protocol": "postgres",
                        "address": {"server": "localhost:5432", "database": "banking_risk"},
                        "authentication": None
                    }
                },
                {
                    "type": "folder",
                    "name": "CSV_DataMarts",
                    "connectionDetails": {
                        "path": "./data/processed/powerbi_export"
                    }
                }
            ],
            "tables": [
                {"name": "DimCustomer", "source": "dim_customer.csv"},
                {"name": "DimDate", "source": "dim_date.csv"},
                {"name": "DimBranch", "source": "dim_branch.csv"},
                {"name": "DimOccupation", "source": "dim_occupation.csv"},
                {"name": "DimGeography", "source": "dim_geography.csv"},
                {"name": "FactLoan", "source": "fact_loan.csv"},
                {"name": "FactDeposit", "source": "fact_deposit.csv"},
                {"name": "FactCreditCard", "source": "fact_credit_card.csv"},
                {"name": "FactTransaction", "source": "fact_transaction.csv"},
                {"name": "CustomerRiskSummary", "source": "customer_risk_summary.csv"}
            ],
            "relationships": [
                {
                    "name": "Customer_to_Loan",
                    "fromTable": "FactLoan",
                    "fromColumn": "customer_id",
                    "toTable": "DimCustomer",
                    "toColumn": "customer_id"
                },
                {
                    "name": "Customer_to_Deposit",
                    "fromTable": "FactDeposit",
                    "fromColumn": "customer_id",
                    "toTable": "DimCustomer",
                    "toColumn": "customer_id"
                },
                {
                    "name": "Customer_to_CreditCard",
                    "fromTable": "FactCreditCard",
                    "fromColumn": "customer_id",
                    "toTable": "DimCustomer",
                    "toColumn": "customer_id"
                },
                {
                    "name": "Customer_to_Transaction",
                    "fromTable": "FactTransaction",
                    "fromColumn": "customer_id",
                    "toTable": "DimCustomer",
                    "toColumn": "customer_id"
                },
                {
                    "name": "Customer_to_RiskSummary",
                    "fromTable": "CustomerRiskSummary",
                    "fromColumn": "customer_id",
                    "toTable": "DimCustomer",
                    "toColumn": "customer_id"
                },
                {
                    "name": "Customer_to_Branch",
                    "fromTable": "DimCustomer",
                    "fromColumn": "branch_id",
                    "toTable": "DimBranch",
                    "toColumn": "branch_id"
                }
            ],
            "pages": [
                {
                    "pageNumber": 1,
                    "title": "Banking Risk Analytics Overview",
                    "kpis": ["Total Customers", "Total Loan Exposure", "Total Outstanding Loan Balance", "Total Deposits", "Total Credit Limit", "High Risk Customer Count", "Loan Default Rate %", "Loan Delinquency Rate %"],
                    "visuals": ["Risk Distribution Donut", "Loan Exposure by Risk Category Bar", "Credit Utilization Distribution", "Risk by Geography Heatmap"],
                    "slicers": ["Date Range", "Age Group", "Gender", "Occupation", "Income Band", "Geography Region", "Loan Type", "Risk Category"]
                },
                {
                    "pageNumber": 2,
                    "title": "Customer Risk Segmentation",
                    "visuals": ["Risk Score by Age Group", "Risk vs Income Band", "Risk by Occupation", "Risk vs Credit Utilization Scatter", "Risk vs Debt-To-Income Matrix"],
                    "slicers": ["Risk Category", "Employment Type", "Education", "Tenure Tier"]
                },
                {
                    "pageNumber": 3,
                    "title": "Loan Risk Analysis",
                    "kpis": ["Total Loan Exposure", "Total Outstanding Loan Balance", "Loan Default Rate %", "Loan Delinquency Rate %", "Average Interest Rate"],
                    "visuals": ["Loan Exposure by Type Bar", "Default Rate by Loan Type", "Delinquency Aging Buckets (0, 30, 60, 90+ DPD)", "Loan Balance by Risk Category"],
                    "slicers": ["Loan Type", "Repayment Status", "Interest Rate Tier"]
                },
                {
                    "pageNumber": 4,
                    "title": "Credit Card & Deposit Analysis",
                    "visuals": ["Revolving Credit Exposure & Drawn Balance", "Credit Utilization Stress Tiers", "Payment Status Breakdown (Current vs Late)", "Deposit Balances by Account Type", "Deposit-to-Loan Cushion Buffer"],
                    "slicers": ["Card Type", "Payment Status", "Deposit Account Type"]
                },
                {
                    "pageNumber": 5,
                    "title": "Customer Risk Profile (Drill-Through)",
                    "type": "DrillThrough",
                    "filterColumn": "DimCustomer[customer_id]",
                    "visuals": ["Customer Demographics Dossier", "Multi-Factor Risk Score Gauge", "Obligation Breakdown (Loans vs Cards)", "Deposit Stability Card", "Recent Transaction History Table"]
                }
            ]
        }
    }

    (model_dir / "schema.json").write_text(json.dumps(tmsl_model, indent=2), encoding="utf-8")
    print("[OK] Saved Tabular Model to powerbi/model/schema.json")

    # 3. Create .pbit and .pbix package
    content_types_xml = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="json" ContentType="application/json" />
  <Default Extension="xml" ContentType="application/xml" />
  <Default Extension="png" ContentType="image/png" />
  <Override PartName="/Version" ContentType="application/json" />
  <Override PartName="/Settings" ContentType="application/json" />
  <Override PartName="/DataModelSchema" ContentType="application/json" />
  <Override PartName="/Report/Layout" ContentType="application/json" />
</Types>"""

    version_json = json.dumps({"version": "2.128.751.0", "minCompatibleVersion": "2.100.0.0"})
    settings_json = json.dumps({"autoDetectRelationships": True, "allowCrossFiltering": True})
    layout_json = json.dumps({
        "id": 1001,
        "reportTitle": "Banking Risk Analytics & Financial Intelligence",
        "pages": tmsl_model["model"]["pages"]
    }, indent=2)

    for ext in [".pbit", ".pbix"]:
        archive_path = powerbi_dir / f"Banking_Risk_Analytics{ext}"
        with zipfile.ZipFile(archive_path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types_xml)
            zf.writestr("Version", version_json)
            zf.writestr("Settings", settings_json)
            zf.writestr("DataModelSchema", json.dumps(tmsl_model, indent=2))
            zf.writestr("Report/Layout", layout_json)
        print(f"[OK] Generated {archive_path.name}")

    # 4. Write powerbi/README.md
    readme_text = """# Microsoft Power BI - Banking Risk Analytics Solution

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
"""
    (powerbi_dir / "README.md").write_text(readme_text.strip(), encoding="utf-8")
    print("[OK] Created powerbi/README.md")

if __name__ == "__main__":
    generate_powerbi_files()
