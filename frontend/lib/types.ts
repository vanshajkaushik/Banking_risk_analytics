export interface ExecutiveKPIs {
  total_customers: number;
  total_loan_exposure: number;
  total_outstanding_loan_balance: number;
  total_deposit_balance: number;
  total_credit_limit: number;
  total_credit_drawn: number;
  high_risk_customers_count: number;
  high_risk_percentage: number;
  loan_default_rate_pct: number;
  loan_delinquency_rate_pct: number;
  avg_credit_utilization_pct: number;
  portfolio_avg_risk_score: number;
  risk_distribution: Record<string, number>;
  loan_type_distribution: Array<{
    loan_type: string;
    total_loans: number;
    total_outstanding_balance: number;
    avg_interest_rate: number;
    delinquency_rate_pct: number;
    default_rate_pct: number;
  }>;
  delinquency_buckets: Array<{
    aging_bucket: string;
    loan_count: number;
    total_outstanding_exposure: number;
    portfolio_share_pct: number;
  }>;
  credit_utilization_stress: Array<{
    utilization_tier: string;
    card_count: number;
    total_drawn_balance: number;
    avg_utilization_pct: number;
    late_payment_rate_pct: number;
  }>;
}

export interface AutomatedInsight {
  insight_id: string;
  category: string;
  title: string;
  description: string;
  metric_headline: string;
  confidence: number;
}

export interface RiskAlert {
  alert_id: string;
  severity: 'INFO' | 'WATCH' | 'HIGH' | 'CRITICAL REVIEW';
  category: string;
  customer_id: string;
  customer_name: string;
  metric_name: string;
  metric_value: number;
  threshold: number;
  message: string;
  timestamp: string;
}

export interface Customer {
  customer_id: string;
  customer_code: string;
  age: number;
  gender: string;
  occupation: string;
  marital_status: string;
  education: string;
  city: string;
  state: string;
  branch_id: string;
  annual_income: number;
  employment_type: string;
  account_tenure: number;
  customer_since: string;
  status: string;
  risk_score: number;
  risk_category: string;
  total_loans: number;
  total_loan_exposure: number;
  total_outstanding_balance: number;
  total_deposit_balance: number;
  avg_credit_utilization: number;
  debt_to_income_ratio: number;
}

export interface CustomerDetail {
  customer: Customer;
  risk_summary: {
    customer_id: string;
    total_loans: number;
    total_loan_exposure: number;
    total_outstanding_balance: number;
    max_days_past_due: number;
    has_default: number;
    total_deposits: number;
    total_deposit_balance: number;
    total_credit_limit: number;
    total_credit_balance: number;
    avg_credit_utilization: number;
    monthly_debt_obligations: number;
    debt_to_income_ratio: number;
    loan_to_income_ratio: number;
    deposit_to_loan_ratio: number;
    risk_score: number;
    risk_category: string;
  };
  loans: Array<{
    loan_id: string;
    loan_type: string;
    loan_amount: number;
    interest_rate: number;
    loan_term: number;
    loan_start_date: string;
    monthly_installment: number;
    outstanding_balance: number;
    repayment_status: string;
    days_past_due: number;
    default_flag: number;
  }>;
  deposits: Array<{
    deposit_id: string;
    account_type: string;
    balance: number;
    deposit_amount: number;
    interest_rate: number;
    account_status: string;
    deposit_date: string;
  }>;
  credit_cards: Array<{
    card_id: string;
    card_type: string;
    credit_limit: number;
    current_balance: number;
    utilization_ratio: number;
    minimum_payment: number;
    payment_status: string;
    statement_date: string;
  }>;
  transactions: Array<{
    transaction_id: string;
    transaction_date: string;
    transaction_type: string;
    amount: number;
    channel: string;
    merchant_category: string;
    transaction_status: string;
  }>;
}

export interface ImportValidationResult {
  file_name: string;
  detected_entity: string;
  total_rows: number;
  valid_rows: number;
  invalid_rows: number;
  duplicate_rows: number;
  warning_count: number;
  errors_sample: Array<{
    row_number: number;
    field: string;
    value: string;
    reason: string;
  }>;
  preview_valid_sample: Array<Record<string, any>>;
  can_commit: boolean;
}
