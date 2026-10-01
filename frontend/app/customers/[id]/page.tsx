'use client';
import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { useParams } from 'next/navigation';
import { Header } from '@/components/Header';
import { RiskBadge } from '@/components/RiskBadge';
import { fetchCustomerDetail } from '@/lib/api';
import { CustomerDetail } from '@/lib/types';
import {
  ArrowLeft, User, ShieldAlert, Landmark, CreditCard,
  PiggyBank, ArrowRightLeft, Calendar, MapPin, Briefcase
} from 'lucide-react';

export default function CustomerDetailPage() {
  const params = useParams();
  const customerId = params?.id as string;
  const [detail, setDetail] = useState<CustomerDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!customerId) return;
    setLoading(true);
    fetchCustomerDetail(customerId)
      .then((data) => setDetail(data))
      .catch((err) => setError(err.message || 'Customer not found'))
      .finally(() => setLoading(false));
  }, [customerId]);

  const formatCurrency = (v: number) => `$${Number(v || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

  if (loading) {
    return (
      <div className="flex-1 flex flex-col h-screen">
        <Header title="Customer Risk Profile" />
        <div className="flex-1 flex items-center justify-center text-slate-400 text-sm">
          Loading customer risk dossier...
        </div>
      </div>
    );
  }

  if (error || !detail) {
    return (
      <div className="flex-1 flex flex-col h-screen">
        <Header title="Customer Risk Profile" />
        <div className="p-8 max-w-xl mx-auto text-center space-y-4">
          <p className="text-red-600 font-semibold">{error || 'Customer not found.'}</p>
          <Link
            href="/customers"
            className="inline-flex items-center gap-1.5 text-xs text-sky-600 hover:underline"
          >
            <ArrowLeft className="w-3.5 h-3.5" /> Back to Customers
          </Link>
        </div>
      </div>
    );
  }

  const { customer, risk_summary, loans, deposits, credit_cards, transactions } = detail;

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title={`Customer Dossier: ${customer.customer_code}`}
        subtitle={`ID: ${customer.customer_id} • Member since ${customer.customer_since}`}
        actions={
          <Link
            href="/customers"
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-700 bg-white border border-slate-200 rounded-lg hover:bg-slate-50 transition-colors shadow-sm"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>Directory</span>
          </Link>
        }
      />

      <main className="flex-1 p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Top Profile Summary Card */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="flex items-center gap-4">
            <div className="w-14 h-14 rounded-2xl bg-sky-100 text-sky-700 flex items-center justify-center font-bold text-xl">
              {customer.occupation?.charAt(0) || 'C'}
            </div>
            <div>
              <div className="flex items-center gap-3">
                <h2 className="text-xl font-bold text-slate-900">{customer.customer_code}</h2>
                <RiskBadge category={risk_summary?.risk_category || customer.risk_category} score={risk_summary?.risk_score || customer.risk_score} size="lg" />
              </div>
              <div className="flex flex-wrap items-center gap-4 text-xs text-slate-500 mt-1.5">
                <span className="flex items-center gap-1"><Briefcase className="w-3.5 h-3.5" /> {customer.occupation}</span>
                <span className="flex items-center gap-1"><User className="w-3.5 h-3.5" /> {customer.age} yrs • {customer.gender}</span>
                <span className="flex items-center gap-1"><MapPin className="w-3.5 h-3.5" /> {customer.city}, {customer.state}</span>
                <span className="flex items-center gap-1"><Calendar className="w-3.5 h-3.5" /> Tenure: {customer.account_tenure} yrs</span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-6 border-t md:border-t-0 md:border-l border-slate-100 pt-4 md:pt-0 md:pl-6 w-full md:w-auto">
            <div>
              <span className="text-[11px] text-slate-400 uppercase font-medium">Annual Income</span>
              <p className="text-lg font-bold text-slate-900 font-mono">{formatCurrency(customer.annual_income)}</p>
            </div>
            <div>
              <span className="text-[11px] text-slate-400 uppercase font-medium">Status</span>
              <p className="text-lg font-bold text-emerald-600">{customer.status}</p>
            </div>
          </div>
        </div>

        {/* Multi-factor Risk Scorecard */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 tracking-tight mb-4 flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-sky-600" />
            <span>Multi-Factor Financial Risk Scorecard</span>
          </h3>

          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
              <span className="text-[10px] text-slate-500 uppercase font-medium">Debt-To-Income</span>
              <p className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                {risk_summary?.debt_to_income_ratio ?? 0}%
              </p>
              <span className="text-[10px] text-slate-400">Monthly debt share</span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
              <span className="text-[10px] text-slate-500 uppercase font-medium">Card Utilization</span>
              <p className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                {risk_summary?.avg_credit_utilization ?? 0}%
              </p>
              <span className="text-[10px] text-slate-400">Revolving credit limit</span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
              <span className="text-[10px] text-slate-500 uppercase font-medium">Max Delinquency</span>
              <p className="text-lg font-bold text-amber-600 font-mono mt-0.5">
                {risk_summary?.max_days_past_due ?? 0} DPD
              </p>
              <span className="text-[10px] text-slate-400">Peak days past due</span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
              <span className="text-[10px] text-slate-500 uppercase font-medium">Default History</span>
              <p className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                {risk_summary?.has_default ? 'YES (Defaulted)' : 'None (Clean)'}
              </p>
              <span className="text-[10px] text-slate-400">Past write-offs</span>
            </div>

            <div className="p-3 bg-slate-50 rounded-lg border border-slate-100">
              <span className="text-[10px] text-slate-500 uppercase font-medium">Deposit Cushion</span>
              <p className="text-lg font-bold text-slate-900 font-mono mt-0.5">
                {risk_summary?.deposit_to_loan_ratio ?? 0}x
              </p>
              <span className="text-[10px] text-slate-400">Deposit / Loan balance</span>
            </div>

            <div className="p-3 bg-sky-50 rounded-lg border border-sky-100">
              <span className="text-[10px] text-sky-700 uppercase font-medium">Internal Risk Score</span>
              <p className="text-lg font-bold text-sky-900 font-mono mt-0.5">
                {risk_summary?.risk_score ?? 0} / 100
              </p>
              <span className="text-[10px] text-sky-600">{risk_summary?.risk_category}</span>
            </div>
          </div>
        </div>

        {/* Tabbed / Split Financial Products */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Active Loans */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <Landmark className="w-4 h-4 text-slate-600" />
                <span>Loan Obligations ({loans.length})</span>
              </h3>
              <span className="text-xs font-mono font-medium text-slate-700">
                Total: {formatCurrency(risk_summary?.total_outstanding_balance ?? 0)}
              </span>
            </div>

            {loans.length === 0 ? (
              <p className="text-xs text-slate-400 py-6 text-center">No active or historical loans found.</p>
            ) : (
              <div className="space-y-3">
                {loans.map((l) => (
                  <div key={l.loan_id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-xs">
                    <div className="flex items-center justify-between font-semibold text-slate-900">
                      <span>{l.loan_type} ({l.loan_id})</span>
                      <span className="font-mono">{formatCurrency(l.outstanding_balance)}</span>
                    </div>
                    <div className="grid grid-cols-3 gap-2 mt-2 text-slate-500 text-[11px]">
                      <div>Principal: <span className="font-mono text-slate-800">{formatCurrency(l.loan_amount)}</span></div>
                      <div>Rate: <span className="font-mono text-slate-800">{l.interest_rate}%</span></div>
                      <div>Monthly: <span className="font-mono text-slate-800">{formatCurrency(l.monthly_installment)}</span></div>
                    </div>
                    <div className="flex items-center justify-between mt-2 pt-2 border-t border-slate-200/60 text-[11px]">
                      <span className={`px-2 py-0.5 rounded font-medium ${l.repayment_status === 'Default' ? 'bg-red-50 text-red-700' : l.days_past_due > 0 ? 'bg-amber-50 text-amber-700' : 'bg-emerald-50 text-emerald-700'}`}>
                        {l.repayment_status} ({l.days_past_due} DPD)
                      </span>
                      <span className="text-slate-400">Term: {l.loan_term} months</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Credit Cards */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <CreditCard className="w-4 h-4 text-slate-600" />
                <span>Revolving Credit Cards ({credit_cards.length})</span>
              </h3>
              <span className="text-xs font-mono font-medium text-slate-700">
                Drawn: {formatCurrency(risk_summary?.total_credit_balance ?? 0)}
              </span>
            </div>

            {credit_cards.length === 0 ? (
              <p className="text-xs text-slate-400 py-6 text-center">No revolving credit cards assigned.</p>
            ) : (
              <div className="space-y-3">
                {credit_cards.map((c) => (
                  <div key={c.card_id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 text-xs">
                    <div className="flex items-center justify-between font-semibold text-slate-900">
                      <span>{c.card_type} ({c.card_id})</span>
                      <span className="font-mono">{c.utilization_ratio}% Utilized</span>
                    </div>
                    <div className="grid grid-cols-3 gap-2 mt-2 text-slate-500 text-[11px]">
                      <div>Limit: <span className="font-mono text-slate-800">{formatCurrency(c.credit_limit)}</span></div>
                      <div>Balance: <span className="font-mono text-slate-800">{formatCurrency(c.current_balance)}</span></div>
                      <div>Min Pay: <span className="font-mono text-slate-800">{formatCurrency(c.minimum_payment)}</span></div>
                    </div>
                    <div className="w-full bg-slate-200 rounded-full h-1.5 mt-2">
                      <div className={`h-1.5 rounded-full ${c.utilization_ratio > 80 ? 'bg-red-500' : c.utilization_ratio > 50 ? 'bg-amber-500' : 'bg-emerald-500'}`} style={{ width: `${Math.min(c.utilization_ratio, 100)}%` }} />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Deposits & Transactions Section */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Deposit Accounts */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <PiggyBank className="w-4 h-4 text-slate-600" />
                <span>Deposit Accounts ({deposits.length})</span>
              </h3>
              <span className="text-xs font-mono font-medium text-emerald-700">
                Total: {formatCurrency(risk_summary?.total_deposit_balance ?? 0)}
              </span>
            </div>

            {deposits.length === 0 ? (
              <p className="text-xs text-slate-400 py-6 text-center">No deposit accounts on record.</p>
            ) : (
              <div className="space-y-2.5">
                {deposits.map((d) => (
                  <div key={d.deposit_id} className="p-3 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between text-xs">
                    <div>
                      <span className="font-semibold text-slate-900">{d.account_type}</span>
                      <div className="text-[11px] text-slate-400 mt-0.5">Rate: {d.interest_rate}% APY • Status: {d.account_status}</div>
                    </div>
                    <div className="text-right">
                      <span className="font-bold font-mono text-slate-900">{formatCurrency(d.balance)}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Recent Transaction Log */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
              <ArrowRightLeft className="w-4 h-4 text-slate-600" />
              <span>Recent Transaction History ({transactions.length})</span>
            </h3>

            {transactions.length === 0 ? (
              <p className="text-xs text-slate-400 py-6 text-center">No transactions recorded.</p>
            ) : (
              <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
                {transactions.slice(0, 8).map((t) => (
                  <div key={t.transaction_id} className="p-2.5 bg-slate-50 rounded-lg border border-slate-100 flex items-center justify-between text-xs">
                    <div>
                      <div className="font-medium text-slate-900">{t.merchant_category}</div>
                      <div className="text-[10px] text-slate-400">{t.transaction_date} • {t.channel}</div>
                    </div>
                    <div className="text-right">
                      <span className={`font-mono font-bold ${t.transaction_type === 'Credit' ? 'text-emerald-600' : 'text-slate-900'}`}>
                        {t.transaction_type === 'Credit' ? '+' : '-'}{formatCurrency(t.amount)}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
