'use client';
import React, { useState } from 'react';
import { Header } from '@/components/Header';
import { createManualRecord } from '@/lib/api';
import {
  PlusCircle, UserPlus, Landmark, PiggyBank,
  CreditCard, ArrowRightLeft, CheckCircle2, AlertCircle
} from 'lucide-react';

export default function ManualEntryPage() {
  const [activeTab, setActiveTab] = useState<'customer' | 'loan' | 'deposit' | 'credit-card' | 'transaction'>('customer');
  const [submitting, setSubmitting] = useState(false);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Form states
  const [customerForm, setCustomerForm] = useState({
    customer_code: 'BNK-9901',
    age: 32,
    gender: 'Female',
    occupation: 'Software Engineer',
    marital_status: 'Single',
    education: "Bachelor's",
    city: 'New York',
    state: 'NY',
    branch_id: 'BR_001',
    annual_income: 115000,
    employment_type: 'Full-Time',
    account_tenure: 4,
    customer_since: '2022-04-15',
    status: 'Active'
  });

  const [loanForm, setLoanForm] = useState({
    customer_id: 'CUST_000001',
    loan_type: 'Mortgage',
    loan_amount: 350000,
    interest_rate: 4.75,
    loan_term: 360,
    loan_start_date: '2024-01-10',
    loan_end_date: '2054-01-10',
    monthly_installment: 1825.50,
    outstanding_balance: 342000,
    repayment_status: 'Current',
    days_past_due: 0,
    default_flag: 0
  });

  const [depositForm, setDepositForm] = useState({
    customer_id: 'CUST_000001',
    account_type: 'Savings',
    deposit_date: '2024-02-01',
    deposit_amount: 2500,
    balance: 18500,
    interest_rate: 3.75,
    account_status: 'Active'
  });

  const [cardForm, setCardForm] = useState({
    customer_id: 'CUST_000001',
    card_type: 'Platinum Rewards',
    credit_limit: 15000,
    current_balance: 2450,
    available_credit: 12550,
    utilization_ratio: 16.33,
    minimum_payment: 65,
    payment_amount: 65,
    payment_status: 'Current',
    statement_date: '2024-03-01'
  });

  const [txnForm, setTxnForm] = useState({
    customer_id: 'CUST_000001',
    transaction_date: '2024-03-15',
    transaction_type: 'Debit',
    amount: 85.50,
    channel: 'Mobile App',
    merchant_category: 'Grocery & Essentials',
    transaction_status: 'Completed'
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setSuccessMsg(null);
    setErrorMsg(null);

    let payload: any = {};
    if (activeTab === 'customer') payload = customerForm;
    else if (activeTab === 'loan') payload = loanForm;
    else if (activeTab === 'deposit') payload = depositForm;
    else if (activeTab === 'credit-card') payload = cardForm;
    else if (activeTab === 'transaction') payload = txnForm;

    try {
      const res = await createManualRecord(activeTab, payload);
      setSuccessMsg(`Successfully created record! Generated ID: ${res.customer_id || res.loan_id || res.deposit_id || res.card_id || res.transaction_id}`);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to submit record.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Manual Banking Record Entry"
        subtitle="Controlled operational workflow for adding individual verified financial records"
      />

      <main className="flex-1 p-8 space-y-6 max-w-4xl mx-auto w-full">
        {/* Entity Selector Tabs */}
        <div className="flex items-center gap-2 border-b border-slate-200 pb-2">
          {[
            { id: 'customer', label: 'Customer', icon: UserPlus },
            { id: 'loan', label: 'Loan Contract', icon: Landmark },
            { id: 'deposit', label: 'Deposit Account', icon: PiggyBank },
            { id: 'credit-card', label: 'Credit Card', icon: CreditCard },
            { id: 'transaction', label: 'Transaction', icon: ArrowRightLeft },
          ].map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => {
                  setActiveTab(tab.id as any);
                  setSuccessMsg(null);
                  setErrorMsg(null);
                }}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold transition-all ${
                  isActive
                    ? 'bg-sky-600 text-white shadow-sm'
                    : 'bg-white text-slate-600 hover:bg-slate-100 border border-slate-200'
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>

        {/* Status Alerts */}
        {successMsg && (
          <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-xl text-xs text-emerald-800 flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
            <span>{successMsg}</span>
          </div>
        )}
        {errorMsg && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-xl text-xs text-red-800 flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-red-600 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm space-y-4">
          <h3 className="text-sm font-bold text-slate-900 capitalize border-b border-slate-100 pb-3">
            Add New {activeTab.replace('-', ' ')}
          </h3>

          {/* Customer Form */}
          {activeTab === 'customer' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div>
                <label className="block font-medium text-slate-700 mb-1">Customer Code</label>
                <input
                  type="text"
                  value={customerForm.customer_code}
                  onChange={(e) => setCustomerForm({ ...customerForm, customer_code: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Annual Income ($)</label>
                <input
                  type="number"
                  value={customerForm.annual_income}
                  onChange={(e) => setCustomerForm({ ...customerForm, annual_income: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Age</label>
                <input
                  type="number"
                  min="18"
                  max="100"
                  value={customerForm.age}
                  onChange={(e) => setCustomerForm({ ...customerForm, age: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Gender</label>
                <select
                  value={customerForm.gender}
                  onChange={(e) => setCustomerForm({ ...customerForm, gender: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                >
                  <option>Female</option>
                  <option>Male</option>
                  <option>Other</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Occupation</label>
                <input
                  type="text"
                  value={customerForm.occupation}
                  onChange={(e) => setCustomerForm({ ...customerForm, occupation: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Employment Type</label>
                <select
                  value={customerForm.employment_type}
                  onChange={(e) => setCustomerForm({ ...customerForm, employment_type: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                >
                  <option>Full-Time</option>
                  <option>Part-Time</option>
                  <option>Self-Employed</option>
                  <option>Contract</option>
                  <option>Retired</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">City</label>
                <input
                  type="text"
                  value={customerForm.city}
                  onChange={(e) => setCustomerForm({ ...customerForm, city: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">State</label>
                <input
                  type="text"
                  value={customerForm.state}
                  onChange={(e) => setCustomerForm({ ...customerForm, state: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Account Tenure (Years)</label>
                <input
                  type="number"
                  min="0"
                  value={customerForm.account_tenure}
                  onChange={(e) => setCustomerForm({ ...customerForm, account_tenure: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Customer Since</label>
                <input
                  type="date"
                  value={customerForm.customer_since}
                  onChange={(e) => setCustomerForm({ ...customerForm, customer_since: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>
            </div>
          )}

          {/* Loan Form */}
          {activeTab === 'loan' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div>
                <label className="block font-medium text-slate-700 mb-1">Customer ID</label>
                <input
                  type="text"
                  value={loanForm.customer_id}
                  onChange={(e) => setLoanForm({ ...loanForm, customer_id: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Loan Type</label>
                <select
                  value={loanForm.loan_type}
                  onChange={(e) => setLoanForm({ ...loanForm, loan_type: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                >
                  <option>Mortgage</option>
                  <option>Auto Loan</option>
                  <option>Personal Loan</option>
                  <option>Commercial Loan</option>
                  <option>Student Loan</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Loan Amount ($)</label>
                <input
                  type="number"
                  value={loanForm.loan_amount}
                  onChange={(e) => setLoanForm({ ...loanForm, loan_amount: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Interest Rate (%)</label>
                <input
                  type="number"
                  step="0.01"
                  value={loanForm.interest_rate}
                  onChange={(e) => setLoanForm({ ...loanForm, interest_rate: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Outstanding Balance ($)</label>
                <input
                  type="number"
                  value={loanForm.outstanding_balance}
                  onChange={(e) => setLoanForm({ ...loanForm, outstanding_balance: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Monthly Installment ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={loanForm.monthly_installment}
                  onChange={(e) => setLoanForm({ ...loanForm, monthly_installment: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Repayment Status</label>
                <select
                  value={loanForm.repayment_status}
                  onChange={(e) => setLoanForm({ ...loanForm, repayment_status: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                >
                  <option>Current</option>
                  <option>Delinquent</option>
                  <option>Default</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Days Past Due</label>
                <input
                  type="number"
                  min="0"
                  value={loanForm.days_past_due}
                  onChange={(e) => setLoanForm({ ...loanForm, days_past_due: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>
            </div>
          )}

          {/* Deposit Form */}
          {activeTab === 'deposit' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div>
                <label className="block font-medium text-slate-700 mb-1">Customer ID</label>
                <input
                  type="text"
                  value={depositForm.customer_id}
                  onChange={(e) => setDepositForm({ ...depositForm, customer_id: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Account Type</label>
                <select
                  value={depositForm.account_type}
                  onChange={(e) => setDepositForm({ ...depositForm, account_type: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                >
                  <option>Checking</option>
                  <option>Savings</option>
                  <option>Money Market</option>
                  <option>Certificate of Deposit</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Current Balance ($)</label>
                <input
                  type="number"
                  value={depositForm.balance}
                  onChange={(e) => setDepositForm({ ...depositForm, balance: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Interest Rate (%)</label>
                <input
                  type="number"
                  step="0.01"
                  value={depositForm.interest_rate}
                  onChange={(e) => setDepositForm({ ...depositForm, interest_rate: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>
            </div>
          )}

          {/* Credit Card Form */}
          {activeTab === 'credit-card' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div>
                <label className="block font-medium text-slate-700 mb-1">Customer ID</label>
                <input
                  type="text"
                  value={cardForm.customer_id}
                  onChange={(e) => setCardForm({ ...cardForm, customer_id: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Card Type</label>
                <select
                  value={cardForm.card_type}
                  onChange={(e) => setCardForm({ ...cardForm, card_type: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                >
                  <option>Standard Cashback</option>
                  <option>Platinum Rewards</option>
                  <option>Premier Travel</option>
                  <option>Secured Credit</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Credit Limit ($)</label>
                <input
                  type="number"
                  value={cardForm.credit_limit}
                  onChange={(e) => setCardForm({ ...cardForm, credit_limit: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Current Balance ($)</label>
                <input
                  type="number"
                  value={cardForm.current_balance}
                  onChange={(e) => setCardForm({ ...cardForm, current_balance: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>
            </div>
          )}

          {/* Transaction Form */}
          {activeTab === 'transaction' && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              <div>
                <label className="block font-medium text-slate-700 mb-1">Customer ID</label>
                <input
                  type="text"
                  value={txnForm.customer_id}
                  onChange={(e) => setTxnForm({ ...txnForm, customer_id: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Transaction Type</label>
                <select
                  value={txnForm.transaction_type}
                  onChange={(e) => setTxnForm({ ...txnForm, transaction_type: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                >
                  <option>Debit</option>
                  <option>Credit</option>
                  <option>Transfer</option>
                  <option>Withdrawal</option>
                </select>
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Amount ($)</label>
                <input
                  type="number"
                  step="0.01"
                  value={txnForm.amount}
                  onChange={(e) => setTxnForm({ ...txnForm, amount: Number(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 font-mono"
                  required
                />
              </div>

              <div>
                <label className="block font-medium text-slate-700 mb-1">Merchant Category</label>
                <input
                  type="text"
                  value={txnForm.merchant_category}
                  onChange={(e) => setTxnForm({ ...txnForm, merchant_category: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
                  required
                />
              </div>
            </div>
          )}

          <div className="pt-4 border-t border-slate-100 flex justify-end">
            <button
              type="submit"
              disabled={submitting}
              className="flex items-center gap-2 px-5 py-2.5 bg-sky-600 text-white rounded-lg text-xs font-semibold hover:bg-sky-700 transition-colors disabled:opacity-50 shadow-sm"
            >
              <PlusCircle className="w-4 h-4" />
              <span>{submitting ? 'Validating & Storing...' : 'Validate & Insert Record'}</span>
            </button>
          </div>
        </form>
      </main>
    </div>
  );
}
