"""
Banking Risk Analytics - Synthetic Data Generator
Generates 10,000+ customers and 60,000+ related financial fact records.
Includes realistic business correlations and deliberate data-quality anomalies in raw datasets.
"""
import os
import random
from datetime import date, datetime, timedelta
from pathlib import Path
import numpy as np
import pandas as pd

CITIES_DATA = [
    {"city": "New York", "state": "NY", "region": "Northeast"},
    {"city": "Buffalo", "state": "NY", "region": "Northeast"},
    {"city": "Boston", "state": "MA", "region": "Northeast"},
    {"city": "Philadelphia", "state": "PA", "region": "Northeast"},
    {"city": "Pittsburgh", "state": "PA", "region": "Northeast"},
    {"city": "Chicago", "state": "IL", "region": "Midwest"},
    {"city": "Columbus", "state": "OH", "region": "Midwest"},
    {"city": "Indianapolis", "state": "IN", "region": "Midwest"},
    {"city": "Detroit", "state": "MI", "region": "Midwest"},
    {"city": "Minneapolis", "state": "MN", "region": "Midwest"},
    {"city": "Charlotte", "state": "NC", "region": "South"},
    {"city": "Atlanta", "state": "GA", "region": "South"},
    {"city": "Miami", "state": "FL", "region": "South"},
    {"city": "Tampa", "state": "FL", "region": "South"},
    {"city": "Dallas", "state": "TX", "region": "South"},
    {"city": "Houston", "state": "TX", "region": "South"},
    {"city": "Austin", "state": "TX", "region": "South"},
    {"city": "Denver", "state": "CO", "region": "West"},
    {"city": "Phoenix", "state": "AZ", "region": "West"},
    {"city": "Seattle", "state": "WA", "region": "West"},
    {"city": "San Francisco", "state": "CA", "region": "West"},
    {"city": "Los Angeles", "state": "CA", "region": "West"},
    {"city": "San Diego", "state": "CA", "region": "West"},
    {"city": "Portland", "state": "OR", "region": "West"},
    {"city": "Salt Lake City", "state": "UT", "region": "West"}
]

OCCUPATIONS = [
    ("Software Engineer", "Low", 85000, 195000),
    ("Financial Analyst", "Low", 70000, 160000),
    ("Physician", "Low", 140000, 320000),
    ("Registered Nurse", "Low", 60000, 110000),
    ("Corporate Attorney", "Low", 110000, 280000),
    ("Operations Manager", "Medium", 65000, 130000),
    ("Accountant", "Low", 58000, 115000),
    ("Sales Representative", "Medium", 42000, 125000),
    ("Teacher", "Low", 45000, 85000),
    ("Civil Engineer", "Low", 72000, 140000),
    ("Retail Store Manager", "Medium", 38000, 75000),
    ("Electrician / Trades", "Medium", 48000, 98000),
    ("Marketing Specialist", "Medium", 52000, 105000),
    ("Customer Service Agent", "High", 30000, 52000),
    ("Logistics Driver", "Medium", 36000, 68000),
    ("Restaurant Supervisor", "High", 32000, 58000),
    ("Real Estate Broker", "Medium", 50000, 210000),
    ("Construction Worker", "High", 34000, 65000),
    ("Consultant", "Low", 80000, 185000),
    ("Freelancer / Gig Worker", "High", 28000, 85000)
]

LOAN_TYPES_CONFIG = {
    "Mortgage": {"min_amt": 150000, "max_amt": 850000, "term": 360, "min_rate": 3.8, "max_rate": 6.8},
    "Auto Loan": {"min_amt": 15000, "max_amt": 75000, "term": 60, "min_rate": 4.5, "max_rate": 10.5},
    "Personal Loan": {"min_amt": 3000, "max_amt": 40000, "term": 36, "min_rate": 8.0, "max_rate": 18.0},
    "Commercial Loan": {"min_amt": 50000, "max_amt": 500000, "term": 84, "min_rate": 6.0, "max_rate": 12.0},
    "Student Loan": {"min_amt": 10000, "max_amt": 90000, "term": 120, "min_rate": 3.5, "max_rate": 7.5}
}

BRANCHES = [
    {"branch_id": f"BR_{i:03d}", "branch_name": f"{c['city']} Central Branch", "city": c["city"], "state": c["state"], "region": c["region"]}
    for i, c in enumerate(CITIES_DATA, 1)
]

def generate_dimensions(base_dir: Path):
    """Generates DimGeography, DimBranch, DimOccupation, DimDate."""
    # 1. DimGeography
    df_geo = pd.DataFrame(CITIES_DATA)
    df_geo["geography_id"] = [f"GEO_{i:03d}" for i in range(1, len(df_geo) + 1)]
    df_geo = df_geo[["geography_id", "city", "state", "region"]]
    
    # 2. DimBranch
    df_branch = pd.DataFrame(BRANCHES)
    
    # 3. DimOccupation
    df_occ = pd.DataFrame([
        {"occupation_id": f"OCC_{i:03d}", "occupation_name": o[0], "risk_category_baseline": o[1]}
        for i, o in enumerate(OCCUPATIONS, 1)
    ])
    
    # 4. DimDate (3 years: 2023-01-01 to 2025-12-31)
    dates = pd.date_range(start="2023-01-01", end="2025-12-31", freq="D")
    df_date = pd.DataFrame({
        "date_id": [int(d.strftime("%Y%m%d")) for d in dates],
        "full_date": dates.date,
        "year": dates.year,
        "quarter": dates.quarter,
        "month": dates.month,
        "month_name": dates.strftime("%B"),
        "day": dates.day,
        "day_of_week": dates.strftime("%A")
    })

    return df_geo, df_branch, df_occ, df_date

def generate_synthetic_banking_data(n_customers: int = 12000, seed: int = 42):
    """
    Generates realistic customer, loan, deposit, credit card, and transaction datasets.
    Introduces multi-factor risk profiles and realistic distributions.
    """
    np.random.seed(seed)
    random.seed(seed)

    print(f"[*] Generating {n_customers} synthetic customers...")
    
    # 1. DimCustomer Generation
    customer_records = []
    genders = ["Male", "Female"]
    marital_statuses = ["Single", "Married", "Divorced"]
    educations = ["High School", "Bachelor's", "Master's", "Doctorate", "Associate's"]
    employment_types = ["Full-Time", "Part-Time", "Self-Employed", "Contract", "Retired"]

    for i in range(1, n_customers + 1):
        cust_id = f"CUST_{i:06d}"
        cust_code = f"BNK-{100000 + i}"
        age = int(np.random.triangular(21, 38, 75))
        gender = random.choice(genders)
        occ_tuple = random.choice(OCCUPATIONS)
        occ_name = occ_tuple[0]
        
        # Income correlated with occupation and age
        min_inc, max_inc = occ_tuple[2], occ_tuple[3]
        base_income = np.random.uniform(min_inc, max_inc)
        age_factor = 1.0 + (min(age, 55) - 21) * 0.008
        annual_income = round(base_income * age_factor, 2)

        geo = random.choice(CITIES_DATA)
        city, state = geo["city"], geo["state"]
        # Match branch to city
        branch = next(b for b in BRANCHES if b["city"] == city)
        branch_id = branch["branch_id"]

        tenure = max(1, min(int((age - 18) * np.random.uniform(0.1, 0.7)), 25))
        since_date = date.today() - timedelta(days=tenure * 365 + random.randint(0, 364))

        customer_records.append({
            "customer_id": cust_id,
            "customer_code": cust_code,
            "age": age,
            "gender": gender,
            "occupation": occ_name,
            "marital_status": random.choice(marital_statuses),
            "education": random.choice(educations),
            "city": city,
            "state": state,
            "branch_id": branch_id,
            "annual_income": annual_income,
            "employment_type": "Retired" if age >= 65 else random.choice(employment_types[:4]),
            "account_tenure": tenure,
            "customer_since": since_date.isoformat(),
            "status": "Active" if random.random() > 0.03 else "Dormant"
        })

    df_customers = pd.DataFrame(customer_records)

    # 2. FactLoan Generation (~22,000 loans)
    print("[*] Generating loan portfolio...")
    loan_records = []
    loan_id_counter = 1

    for _, cust in df_customers.iterrows():
        # Loan probability: higher for middle age & established tenure
        n_loans = 0
        rand_val = random.random()
        if rand_val < 0.25:
            n_loans = 1
        elif rand_val < 0.65:
            n_loans = 2
        elif rand_val < 0.85:
            n_loans = 3
        elif rand_val < 0.95:
            n_loans = 4

        # Risk archetype assignment
        # Archetype A: High income, large mortgage, 0 delinquency (Low Risk)
        # Archetype B: Low/Mod income, multiple high-rate loans, missed payments (High Risk)
        # Archetype C: Average consumer, occasional 30-day slip
        is_stressed_profile = (cust["annual_income"] < 50000 and random.random() < 0.28)
        
        for _ in range(n_loans):
            loan_id = f"LOAN_{loan_id_counter:07d}"
            loan_id_counter += 1
            
            # Select loan type based on income & age
            if cust["annual_income"] > 80000 and random.random() < 0.45:
                l_type = "Mortgage"
            elif cust["annual_income"] > 60000 and random.random() < 0.35:
                l_type = "Commercial Loan"
            else:
                l_type = random.choice(["Auto Loan", "Personal Loan", "Student Loan"])

            cfg = LOAN_TYPES_CONFIG[l_type]
            
            # Loan amount bounded by income
            max_borrow = cust["annual_income"] * (4.5 if l_type == "Mortgage" else 1.2)
            loan_amt = round(min(np.random.uniform(cfg["min_amt"], cfg["max_amt"]), max_borrow), 2)
            if loan_amt < cfg["min_amt"]:
                loan_amt = float(cfg["min_amt"])

            int_rate = round(np.random.uniform(cfg["min_rate"], cfg["max_rate"]), 2)
            if is_stressed_profile:
                int_rate = min(38.0, round(int_rate + 4.5, 2))

            term = cfg["term"]
            start_offset_days = random.randint(30, 730)
            start_date = date.today() - timedelta(days=start_offset_days)
            end_date = start_date + timedelta(days=term * 30)

            # Monthly payment estimation
            monthly_rate = (int_rate / 100.0) / 12.0
            if monthly_rate > 0:
                installment = round(loan_amt * (monthly_rate * (1 + monthly_rate)**term) / ((1 + monthly_rate)**term - 1), 2)
            else:
                installment = round(loan_amt / term, 2)

            # Outstanding balance (amortized)
            elapsed_months = min(term - 1, max(1, start_offset_days // 30))
            amortization_factor = max(0.15, 1.0 - (elapsed_months / term) * 0.75)
            outstanding_bal = round(loan_amt * amortization_factor, 2)

            # Delinquency logic
            if is_stressed_profile:
                dpd_choice = random.choices([0, 15, 35, 65, 110], weights=[0.2, 0.25, 0.25, 0.15, 0.15])[0]
            else:
                dpd_choice = random.choices([0, 10, 30], weights=[0.94, 0.04, 0.02])[0]

            days_past_due = dpd_choice
            default_flag = 1 if days_past_due >= 90 else 0
            
            if default_flag == 1:
                repayment_status = "Default"
            elif days_past_due > 0:
                repayment_status = "Delinquent"
            else:
                repayment_status = "Current"

            loan_records.append({
                "loan_id": loan_id,
                "customer_id": cust["customer_id"],
                "loan_type": l_type,
                "loan_amount": loan_amt,
                "interest_rate": int_rate,
                "loan_term": term,
                "loan_start_date": start_date.isoformat(),
                "loan_end_date": end_date.isoformat(),
                "monthly_installment": installment,
                "outstanding_balance": outstanding_bal,
                "repayment_status": repayment_status,
                "days_past_due": days_past_due,
                "default_flag": default_flag
            })

    df_loans = pd.DataFrame(loan_records)

    # 3. FactDeposit Generation (~21,000 deposits)
    print("[*] Generating deposit records...")
    deposit_records = []
    dep_id_counter = 1
    acc_types = ["Checking", "Savings", "Money Market", "Certificate of Deposit"]

    for _, cust in df_customers.iterrows():
        # Every customer has at least 1-3 deposit accounts
        n_deposits = random.choices([1, 2, 3], weights=[0.35, 0.50, 0.15])[0]
        
        for _ in range(n_deposits):
            dep_id = f"DEP_{dep_id_counter:07d}"
            dep_id_counter += 1
            acc_type = random.choice(acc_types)
            
            # Balance strongly correlates with income and tenure
            income_ratio = cust["annual_income"] / 75000.0
            if acc_type == "Checking":
                base_bal = np.random.uniform(1200, 15000) * income_ratio
                rate = 0.05
            elif acc_type == "Savings":
                base_bal = np.random.uniform(3000, 45000) * income_ratio
                rate = 3.75
            elif acc_type == "Money Market":
                base_bal = np.random.uniform(15000, 120000) * income_ratio
                rate = 4.50
            else: # CD
                base_bal = np.random.uniform(5000, 80000) * income_ratio
                rate = 5.15

            balance = round(max(150.0, base_bal), 2)
            dep_date = date.today() - timedelta(days=random.randint(5, 700))

            deposit_records.append({
                "deposit_id": dep_id,
                "customer_id": cust["customer_id"],
                "account_type": acc_type,
                "deposit_date": dep_date.isoformat(),
                "deposit_amount": round(balance * random.uniform(0.05, 0.4), 2),
                "balance": balance,
                "interest_rate": rate,
                "account_status": "Active"
            })

    df_deposits = pd.DataFrame(deposit_records)

    # 4. FactCreditCard Generation (~20,000 credit cards)
    print("[*] Generating credit card accounts...")
    card_records = []
    card_id_counter = 1
    card_types = ["Standard Cashback", "Platinum Rewards", "Premier Travel", "Secured Credit"]

    for _, cust in df_customers.iterrows():
        n_cards = random.choices([0, 1, 2, 3], weights=[0.10, 0.50, 0.30, 0.10])[0]
        is_stressed = (cust["annual_income"] < 45000 and random.random() < 0.30)

        for _ in range(n_cards):
            card_id = f"CARD_{card_id_counter:07d}"
            card_id_counter += 1
            
            # Credit limit scales with income
            if cust["annual_income"] > 120000:
                card_type = random.choice(["Platinum Rewards", "Premier Travel"])
                limit = round(np.random.uniform(15000, 45000), -2)
            elif cust["annual_income"] > 60000:
                card_type = random.choice(["Standard Cashback", "Platinum Rewards"])
                limit = round(np.random.uniform(6000, 20000), -2)
            else:
                card_type = random.choice(["Standard Cashback", "Secured Credit"])
                limit = round(np.random.uniform(1500, 8000), -2)

            # Credit utilization behavior
            if is_stressed:
                # Stressed borrowers have high utilization (75-98%)
                util_pct = round(np.random.uniform(76.0, 97.5), 2)
                pay_status = random.choices(["Current", "Late", "Minimum Only"], weights=[0.25, 0.35, 0.40])[0]
            else:
                # Healthy borrowers have low/moderate utilization (5-45%)
                util_pct = round(np.random.exponential(18.0) + 2.0, 2)
                util_pct = min(util_pct, 65.0)
                pay_status = random.choices(["Current", "Full Payment", "Late"], weights=[0.70, 0.28, 0.02])[0]

            curr_bal = round(limit * (util_pct / 100.0), 2)
            avail_credit = round(max(0.0, limit - curr_bal), 2)
            min_payment = round(max(35.0, curr_bal * 0.03), 2)
            
            if pay_status == "Full Payment":
                actual_payment = curr_bal
            elif pay_status == "Late":
                actual_payment = round(min_payment * random.uniform(0.0, 0.5), 2)
            else:
                actual_payment = round(min_payment * random.uniform(1.0, 2.5), 2)

            stmt_date = date.today() - timedelta(days=random.randint(1, 30))

            card_records.append({
                "card_id": card_id,
                "customer_id": cust["customer_id"],
                "card_type": card_type,
                "credit_limit": limit,
                "current_balance": curr_bal,
                "available_credit": avail_credit,
                "utilization_ratio": util_pct,
                "minimum_payment": min_payment,
                "payment_amount": actual_payment,
                "payment_status": pay_status,
                "statement_date": stmt_date.isoformat()
            })

    df_cards = pd.DataFrame(card_records)

    # 5. FactTransaction Generation (~42,000 transactions)
    print("[*] Generating transaction history...")
    trans_records = []
    trans_id_counter = 1
    t_channels = ["Mobile App", "Online Banking", "POS Terminal", "ATM", "Branch Wire"]
    merchants = ["Grocery & Essentials", "Travel & Airlines", "Dining & Restaurants", "Utilities & Bills", "Healthcare", "Electronics & Retail"]

    for _ in range(42000):
        cust = df_customers.iloc[random.randint(0, len(df_customers) - 1)]
        trans_id = f"TXN_{trans_id_counter:08d}"
        trans_id_counter += 1

        t_date = date.today() - timedelta(days=random.randint(1, 365))
        t_type = random.choices(["Debit", "Credit", "Transfer", "Withdrawal"], weights=[0.55, 0.25, 0.12, 0.08])[0]
        
        if t_type == "Debit":
            amount = round(np.random.exponential(45.0) + 5.0, 2)
        elif t_type == "Credit":
            amount = round(np.random.exponential(120.0) + 20.0, 2)
        else:
            amount = round(np.random.exponential(250.0) + 50.0, 2)

        trans_records.append({
            "transaction_id": trans_id,
            "customer_id": cust["customer_id"],
            "transaction_date": t_date.isoformat(),
            "transaction_type": t_type,
            "amount": amount,
            "channel": random.choice(t_channels),
            "merchant_category": random.choice(merchants),
            "transaction_status": "Completed" if random.random() > 0.015 else "Failed"
        })

    df_transactions = pd.DataFrame(trans_records)

    return df_customers, df_loans, df_deposits, df_cards, df_transactions

def inject_raw_data_anomalies(df_customers: pd.DataFrame, 
                              df_loans: pd.DataFrame, 
                              df_deposits: pd.DataFrame, 
                              df_cards: pd.DataFrame) -> tuple:
    """
    Deliberately injects realistic data hygiene issues into RAW copies
    to demonstrate Python/Pandas validation, cleaning, and rejection capabilities.
    """
    print("[*] Injecting deliberate data anomalies into RAW datasets...")
    raw_cust = df_customers.copy()
    raw_loan = df_loans.copy()
    raw_dep = df_deposits.copy()
    raw_card = df_cards.copy()

    # 1. Customers: whitespace and messy casing in occupation
    dirty_indices = np.random.choice(raw_cust.index, size=350, replace=False)
    for idx in dirty_indices[:120]:
        val = raw_cust.loc[idx, "occupation"]
        raw_cust.loc[idx, "occupation"] = f"  {val.lower()}   "
    for idx in dirty_indices[120:250]:
        val = raw_cust.loc[idx, "occupation"]
        raw_cust.loc[idx, "occupation"] = val.upper()
    
    # Missing annual income in 45 rows
    missing_inc_indices = np.random.choice(raw_cust.index, size=45, replace=False)
    raw_cust.loc[missing_inc_indices, "annual_income"] = np.nan

    # Invalid age (<18 or >110) in 25 rows
    invalid_age_indices = np.random.choice(raw_cust.index, size=25, replace=False)
    raw_cust.loc[invalid_age_indices[:15], "age"] = 12
    raw_cust.loc[invalid_age_indices[15:], "age"] = 142

    # Duplicate customer records (50 duplicate rows)
    dup_cust = raw_cust.iloc[:50].copy()
    raw_cust = pd.concat([raw_cust, dup_cust], ignore_index=True)

    # 2. Loans: negative loan amount and negative days past due
    neg_amt_indices = np.random.choice(raw_loan.index, size=30, replace=False)
    raw_loan.loc[neg_amt_indices, "loan_amount"] = -5000.0

    neg_dpd_indices = np.random.choice(raw_loan.index, size=25, replace=False)
    raw_loan.loc[neg_dpd_indices, "days_past_due"] = -15

    # Invalid end dates earlier than start date
    date_err_indices = np.random.choice(raw_loan.index, size=20, replace=False)
    for idx in date_err_indices:
        raw_loan.loc[idx, "loan_end_date"] = "2020-01-01"

    # Duplicate loans (40 duplicate rows)
    dup_loans = raw_loan.iloc[:40].copy()
    raw_loan = pd.concat([raw_loan, dup_loans], ignore_index=True)

    # 3. Credit Cards: impossible utilization (> 150%)
    invalid_util_indices = np.random.choice(raw_card.index, size=35, replace=False)
    raw_card.loc[invalid_util_indices, "utilization_ratio"] = 285.5

    # Negative credit limits in 15 rows
    neg_limit_indices = np.random.choice(raw_card.index, size=15, replace=False)
    raw_card.loc[neg_limit_indices, "credit_limit"] = -1000.0

    return raw_cust, raw_loan, raw_dep, raw_card

def main():
    base_dir = Path(__file__).resolve().parent.parent
    raw_dir = base_dir / "data" / "raw"
    processed_dir = base_dir / "data" / "processed"
    raw_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)

    print("============================================================")
    print("STARTING BANKING DATA GENERATION PIPELINE")
    print("============================================================")
    
    # 1. Dimensions
    df_geo, df_branch, df_occ, df_date = generate_dimensions(base_dir)
    df_geo.to_csv(processed_dir / "dim_geography.csv", index=False)
    df_branch.to_csv(processed_dir / "dim_branch.csv", index=False)
    df_occ.to_csv(processed_dir / "dim_occupation.csv", index=False)
    df_date.to_csv(processed_dir / "dim_date.csv", index=False)
    print("[OK] Dimensions saved to processed directory.")

    # 2. Synthesize Facts
    df_cust, df_loan, df_dep, df_card, df_txn = generate_synthetic_banking_data(n_customers=10500)
    
    # Save clean baseline copies
    df_cust.to_csv(processed_dir / "clean_customers.csv", index=False)
    df_loan.to_csv(processed_dir / "clean_loans.csv", index=False)
    df_dep.to_csv(processed_dir / "clean_deposits.csv", index=False)
    df_card.to_csv(processed_dir / "clean_credit_cards.csv", index=False)
    df_txn.to_csv(processed_dir / "clean_transactions.csv", index=False)

    # 3. Inject Anomalies for RAW files
    raw_cust, raw_loan, raw_dep, raw_card = inject_raw_data_anomalies(
        df_cust, df_loan, df_dep, df_card
    )
    raw_cust.to_csv(raw_dir / "customers_raw.csv", index=False)
    raw_loan.to_csv(raw_dir / "loans_raw.csv", index=False)
    raw_dep.to_csv(raw_dir / "deposits_raw.csv", index=False)
    raw_card.to_csv(raw_dir / "credit_cards_raw.csv", index=False)
    df_txn.to_csv(raw_dir / "transactions_raw.csv", index=False)

    print("============================================================")
    print("DATA GENERATION COMPLETE:")
    print(f"  Customers:    {len(df_cust):,} clean, {len(raw_cust):,} raw")
    print(f"  Loans:        {len(df_loan):,} clean, {len(raw_loan):,} raw")
    print(f"  Deposits:     {len(df_dep):,} clean, {len(raw_dep):,} raw")
    print(f"  Credit Cards: {len(df_card):,} clean, {len(raw_card):,} raw")
    print(f"  Transactions: {len(df_txn):,} clean, {len(df_txn):,} raw")
    print("============================================================")

if __name__ == "__main__":
    main()
