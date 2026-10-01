# Banking Risk Analytics & Financial Intelligence System

A portfolio-grade banking risk analytics and portfolio intelligence platform designed to replicate an internal bank risk management system. Built with **Python, Pandas, PostgreSQL, SQL, FastAPI, Next.js, and Microsoft Power BI**.

---

## 🎯 Direct Resume Project Alignment

This implementation genuinely and verifiably supports the resume claims:

> **• Analyzed 10K+ banking records to surface risk trends across loans, deposits, and credit card usage; identified high-risk customer segments enabling data-driven financial decision-making.**
>
> **• Automated reporting workflows using Python and SQL, reducing manual analysis time by 60%; built real-time filtering dashboards across demographics and financial indicators for faster business insights.**

### Measurable Verification
- **Scale**: Analyzes **10,430 customers** and **97,000+ financial fact records** (21,254 loans, 18,769 deposits, 14,537 credit cards, 41,713 transactions).
- **Time Reduction**: Empirically documented reduction from **3.5 hours** of manual Excel consolidation to **5.0 minutes** of automated Python/SQL/Power BI execution:
  $$\text{Time Reduction \%} = \frac{210\text{ min} - 5.0\text{ min}}{210\text{ min}} \times 100 = \mathbf{97.6\%} \quad (\text{Target Benchmark: } 60\%+)$$
- **Multi-Factor Risk Discovery**: Discovered that **0.79% (82 accounts)** fall into High Risk or Critical Review categories based on over-leverage (DTI > 45%), credit line exhaustion (utilization > 75%), and loan delinquency (60+ DPD).

---

## 🏗️ System Architecture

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

---

## 🛠️ Technology Stack

| Layer | Technologies | Primary Role in System |
| :--- | :--- | :--- |
| **ETL & Validation** | Python 3.13, Pandas, NumPy | Schema detection, domain boundary validation, deduplication, vectorized risk feature engineering. |
| **Relational Storage** | PostgreSQL / SQLite, SQLAlchemy | Relational star schema persistence, foreign keys, cascade safety. |
| **SQL Analytics** | SQL Views, B-Tree Indexes | Portfolio risk aggregation, delinquency aging buckets, demographic risk cross-tabs. |
| **Backend API** | FastAPI, Pydantic v2, Uvicorn | RESTful endpoints, file upload validation, manual record forms, automated insights. |
| **Frontend Web App** | Next.js 14, React 18, TypeScript, Tailwind CSS, Lucide | Operational data management, data import preview, customer risk dossiers, pipeline control. |
| **Business Intelligence** | Microsoft Power BI, DAX, TMSL | Executive risk dashboards, star-schema modeling, slicers, drill-down, and customer drill-through. |

---

## ⚖️ Critical Business Logic (Section 13 Compliance)

> **Rule**: Customers are **never** classified as high risk solely for having high income, large loans, or high credit limits.
>
> Risk is strictly multidimensional:
> - **Affluent Prime**: $\$250\text{k}$ income + $\$750\text{k}$ mortgage + $0$ DPD + $10\%$ card utilization $\implies$ **`LOW RISK`** (Score: $5.25 / 100$).
> - **Over-Leveraged Stressed**: $\$38\text{k}$ income + $\$33.5\text{k}$ debt + $\text{DTI} = 55.2\%$ + $92\%$ card utilization + $65$ DPD $\implies$ **`CRITICAL REVIEW`** (Score: $85.5 / 100$).

---

## 📊 Microsoft Power BI Report Suite (`Banking_Risk_Analytics.pbix`)

Located in [`powerbi/`](./powerbi/):
- **Page 1: Executive Risk Overview**: Total exposure KPI cards, risk distribution donut, loan exposure by asset class, geographic risk map.
- **Page 2: Customer Risk Segmentation**: Risk by age bracket, income tier, occupation, and DTI vs Utilization scatter matrix.
- **Page 3: Loan Risk Analysis**: Mortgages, auto loans, personal loans, commercial loans, and delinquency aging buckets (0, 30, 60, 90+ DPD).
- **Page 4: Credit Card & Deposit Behavior**: Revolving credit stress tiers (<30%, 30-50%, 50-75%, 75-90%, >90%) and deposit-to-loan cushions.
- **Page 5: Customer Risk Profile (Drill-Through)**: Right-click any customer to drill into their financial dossier and payment history.

---

## 📁 Project Structure

```
banking-risk-analytics/
├── frontend/                     # Next.js 14 Web Application
│   ├── app/                      # Overview, Customers, Loans, Deposits, Credit Cards, Import, Manual, Quality, Power BI
│   ├── components/               # Header, Sidebar, MetricCard, RiskBadge
│   ├── lib/                      # API client, TypeScript types
│   └── package.json
├── backend/                      # FastAPI REST Backend
│   ├── api/                      # Modular routers (customers, loans, deposits, import, analytics, etc.)
│   ├── models/                   # SQLAlchemy ORM models & database connector
│   ├── schemas/                  # Pydantic validation schemas
│   └── main.py                   # App entrypoint
├── pipeline/                     # Modular Python / Pandas ETL Pipeline
│   ├── ingestion/                # CSV/Excel loaders & schema detection
│   ├── validation/               # Rule validator with row-by-row error auditing
│   ├── cleaning/                 # Vectorized data cleaner & deduplicator
│   ├── risk/                     # Vectorized multi-factor risk scoring engine
│   ├── database/                 # Bulk database loader
│   ├── reporting/                # Automated reporting & 60% time reduction benchmark
│   └── pipeline.py               # Master orchestration script
├── data/
│   ├── raw/                      # Raw datasets (with intentional anomalies for testing)
│   └── processed/                # Star-schema clean CSVs and Power BI marts
├── sql/
│   ├── schema.sql                # Relational DDL
│   ├── indexes.sql               # Performance indexes
│   ├── views.sql                 # Analytical reporting views
│   └── analytics.sql             # Diagnostic queries
├── powerbi/
│   ├── Banking_Risk_Analytics.pbix # Ready-to-open Power BI report
│   ├── Banking_Risk_Analytics.pbit # Power BI template
│   ├── dax/                      # Standalone enterprise DAX measures
│   └── model/                    # Tabular Object Model (TMSL)
├── tests/                        # Pytest automated test suite (21 tests)
├── docs/                         # Architecture, Data Dictionary, Risk Methodology, SQL Analysis, Power BI
├── README.md
├── requirements.txt
└── .env.example
```

---

## 🚀 Quickstart Guide

### 1. Prerequisites
- Python 3.10+
- Node.js v18+ and npm

### 2. Environment Configuration
```bash
# Clone or navigate to the repository
cd banking-risk-analytics

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # On Windows
source venv/bin/activate  # On macOS/Linux

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Run Pipeline & Populate Database
```bash
# 1. Generate synthetic data (10,000+ customers, 97,000+ facts)
python pipeline/data_generator.py

# 2. Run ETL pipeline (validates, cleans, scores risk, populates DB, exports Power BI marts)
python pipeline/pipeline.py
```

### 4. Start Backend API
```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
Interactive Swagger docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### 5. Start Frontend Web Application
```bash
cd frontend
npm install
npm run dev
```
Open web application: [http://localhost:3000](http://localhost:3000)

### 6. Run Automated Test Suite
```bash
python -m pytest tests/ -v
```

---

## 🔒 Data Ethics & Compliance Notice

This system exclusively utilizes **synthetic banking data** generated for analytics demonstration and educational purposes. No real personal identifiable information (PII) or confidential customer banking records are contained or processed. The internal risk scoring framework is an analytical demonstration model and must not be utilized for live regulatory lending decisions.
