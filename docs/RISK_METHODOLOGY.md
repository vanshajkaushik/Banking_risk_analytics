# Banking Risk Analytics - Risk Scoring Methodology

> **Disclaimer**: This risk scoring framework is an internal analytical risk indicator developed on synthetic demonstration data. It does not constitute an officially approved credit underwriting, regulatory credit score, or lending decision model.

---

## 1. Core Mathematical Framework

The risk assessment engine uses a multi-factor non-linear scoring framework combining four dimensions:
1. **Financial Leverage Stress (DTI)** (Weight: 25%)
2. **Revolving Credit Line Utilization** (Weight: 25%)
3. **Repayment Delinquency & Default History** (Weight: 35%)
4. **Liquidity Cushion & Relationship Stability** (Weight: 15%)

$$\text{Composite Risk Score} = 0.35 \times S_{\text{delinq}} + 0.25 \times S_{\text{dti}} + 0.25 \times S_{\text{util}} + 0.15 \times S_{\text{stability}}$$

Bounded strictly between `[0.0, 100.0]`.

---

## 2. Component Scoring Breakdown

### 2.1 Debt-to-Income (DTI) Score ($S_{\text{dti}}$)
- **Formula**:
  $$\text{DTI} = \frac{\sum \text{Monthly Loan Installments} + \sum \text{Card Minimum Payments}}{\text{Annual Income} / 12} \times 100$$
- **Scoring Scale**:
  - $\text{DTI} < 25.0\%$: $10.0$ points (Comfortable debt servicing)
  - $25.0\% \le \text{DTI} < 36.0\%$: $25.0$ points (Moderate standard debt)
  - $36.0\% \le \text{DTI} < 45.0\%$: $45.0$ points (Elevated leverage)
  - $45.0\% \le \text{DTI} < 60.0\%$: $75.0$ points (High debt burden)
  - $\text{DTI} \ge 60.0\%$: $100.0$ points (Critical financial stress)

### 2.2 Credit Utilization Score ($S_{\text{util}}$)
- **Formula**:
  $$\text{Utilization} = \frac{\sum \text{Current Balance}}{\sum \text{Credit Limit}} \times 100$$
- **Scoring Scale**:
  - $\text{Util} < 20.0\%$: $5.0$ points (Low card dependency)
  - $20.0\% \le \text{Util} < 40.0\%$: $20.0$ points (Standard revolving use)
  - $40.0\% \le \text{Util} < 60.0\%$: $45.0$ points (Moderate draw)
  - $60.0\% \le \text{Util} < 80.0\%$: $75.0$ points (Strained liquidity)
  - $\text{Util} \ge 80.0\%$: $100.0$ points (Exhausted credit line)

### 2.3 Repayment Delinquency & Default Score ($S_{\text{delinq}}$)
- **Default Flag**:
  - If $\text{has\_default} = 1$ (any loan $\ge 90$ DPD): $S_{\text{delinq}} = 100.0$ points.
- **Overdue Days (DPD)**:
  - $0 \text{ DPD}$: $0.0$ points (Clean payment history)
  - $1-30 \text{ DPD}$: $35.0$ points (Minor 30-day slip)
  - $31-60 \text{ DPD}$: $65.0$ points (Intermediate delinquency)
  - $61-90 \text{ DPD}$: $85.0$ points (Severe delinquency)
  - $>90 \text{ DPD}$: $95.0$ points (Near-writeoff status)

### 2.4 Liquidity & Stability Score ($S_{\text{stability}}$)
- Baseline: $40.0$ points.
- **Deposit-to-Loan Cushion Adjustments**:
  - $\frac{\text{Deposits}}{\text{Loans}} \ge 1.0$: $-25.0$ points (Fully collateralized cash cushion)
  - $0.5 \le \frac{\text{Deposits}}{\text{Loans}} < 1.0$: $-15.0$ points (Substantial cash buffer)
  - $\frac{\text{Deposits}}{\text{Loans}} < 0.1$: $+25.0$ points (Severe liquidity deficit)
- **Customer Tenure Adjustments**:
  - Tenure $\ge 5$ years: $-15.0$ points (Established loyal relationship)
  - Tenure $\ge 2$ years: $-5.0$ points (Seasoned borrower)
  - Tenure $< 1$ year: $+15.0$ points (Unseasoned newly onboarded account)

---

## 3. Strict Compliance with Section 13 Business Logic

> **CRITICAL RULE**: Do NOT classify customers as high risk solely because they have high income, large loans, high deposits, or high credit limits.

### Case A: Affluent Prime Borrower
- **Profile**: Annual Income = $250,000 | Mortgage Balance = $750,000 | Deposits = $150,000 | Credit Limit = $50,000 (Drawn: $5,000) | DPD = 0.
- **Metrics**:
  - Monthly Income = $20,833
  - Monthly Installment = $3,800 + $150 = $3,950
  - $\text{DTI} = 18.9\%$ ($S_{\text{dti}} = 10$)
  - $\text{Utilization} = 10\%$ ($S_{\text{util}} = 5$)
  - $\text{DPD} = 0$ ($S_{\text{delinq}} = 0$)
  - $\text{Stability} = 40 - 15 - 15 = 10$
- **Composite Score**:
  $$0.35(0) + 0.25(10) + 0.25(5) + 0.15(10) = 0 + 2.5 + 1.25 + 1.5 = \mathbf{5.25} \implies \text{\textbf{LOW RISK}}$$

### Case B: Stressed Over-Leveraged Borrower
- **Profile**: Annual Income = $38,000 | Outstanding Balance = $33,500 | Deposits = $300 | Credit Limit = $5,000 (Drawn: $4,600) | DPD = 65.
- **Metrics**:
  - Monthly Income = $3,166
  - Monthly Obligations = $1,550 + $200 = $1,750
  - $\text{DTI} = 55.2\%$ ($S_{\text{dti}} = 75$)
  - $\text{Utilization} = 92.0\%$ ($S_{\text{util}} = 100$)
  - $\text{DPD} = 65$ ($S_{\text{delinq}} = 85$)
  - $\text{Stability} = 40 + 25 + 15 = 80$
- **Composite Score**:
  $$0.35(85) + 0.25(75) + 0.25(100) + 0.15(80) = 29.75 + 18.75 + 25.0 + 12.0 = \mathbf{85.5} \implies \text{\textbf{CRITICAL REVIEW}}$$

---

## 4. Risk Categorization Segmentation

| Segment Name | Score Range | Operational Definition | Action Recommended |
| :--- | :--- | :--- | :--- |
| **LOW RISK** | `0.00 – 29.99` | Stable debt servicing, low utilization, zero delinquency. | Standard automated servicing. Pre-approved credit expansions. |
| **MEDIUM RISK** | `30.00 – 59.99` | Moderate leverage, occasional minor delays, adequate cash cushion. | Standard portfolio surveillance. |
| **HIGH RISK** | `60.00 – 79.99` | Significant leverage (DTI > 45%), credit exhaustion (>75%), 30-60 DPD. | Heightened monitoring. Limit expansion freeze. |
| **CRITICAL REVIEW** | `80.00 – 100.00` | Over-leveraged, 60+ DPD, prior default, liquidity deficit. | Immediate credit team review. Collections outreach. |
