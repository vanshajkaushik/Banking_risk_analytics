'use client';
import React, { useEffect, useState } from 'react';
import { Header } from '@/components/Header';
import { fetchLoans } from '@/lib/api';
import { Landmark, AlertTriangle, ShieldCheck, ChevronLeft, ChevronRight } from 'lucide-react';

export default function LoansPage() {
  const [loans, setLoans] = useState<any[]>([]);
  const [summary, setSummary] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loanType, setLoanType] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchLoans(page, 25, loanType || undefined)
      .then((data) => {
        setLoans(data.items || []);
        setSummary(data.portfolio_summary || []);
        setTotal(data.total || 0);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, [page, loanType]);

  const formatCurrency = (v: number) => `$${Number(v || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Loan Portfolio Risk Analytics"
        subtitle={`Asset class breakdown and contract-level delinquency monitoring (${total.toLocaleString()} active loans)`}
      />

      <main className="flex-1 p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Portfolio Summary Cards by Asset Class */}
        <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-5 gap-4">
          {summary.map((s) => (
            <div key={s.loan_type} className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
              <span className="text-[11px] font-semibold text-slate-500 uppercase">{s.loan_type}</span>
              <p className="text-lg font-bold text-slate-900 mt-1 font-mono">{formatCurrency(s.total_outstanding_balance)}</p>
              <div className="mt-2 pt-2 border-t border-slate-100 flex items-center justify-between text-[11px]">
                <span className="text-slate-500">Delinquency:</span>
                <span className={`font-mono font-bold ${s.delinquency_rate_pct > 8 ? 'text-amber-600' : 'text-slate-700'}`}>
                  {s.delinquency_rate_pct}%
                </span>
              </div>
              <div className="flex items-center justify-between text-[11px] text-slate-400 mt-0.5">
                <span>Default Rate:</span>
                <span className="font-mono text-slate-600">{s.default_rate_pct}%</span>
              </div>
            </div>
          ))}
        </div>

        {/* Filter Bar */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-slate-700">Filter by Loan Type:</span>
            <select
              value={loanType}
              onChange={(e) => {
                setLoanType(e.target.value);
                setPage(1);
              }}
              className="px-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg text-slate-700 focus:ring-2 focus:ring-sky-500/20"
            >
              <option value="">All Loan Types</option>
              <option value="Mortgage">Mortgage</option>
              <option value="Auto Loan">Auto Loan</option>
              <option value="Personal Loan">Personal Loan</option>
              <option value="Commercial Loan">Commercial Loan</option>
              <option value="Student Loan">Student Loan</option>
            </select>
          </div>
          <span className="text-xs text-slate-400 font-mono">Total Filtered: {total.toLocaleString()}</span>
        </div>

        {/* Loan Contracts Table */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50/80 border-b border-slate-200 text-slate-500 uppercase tracking-wider font-semibold">
                <tr>
                  <th className="py-3 px-4">Loan ID</th>
                  <th className="py-3 px-4">Customer ID</th>
                  <th className="py-3 px-4">Asset Class</th>
                  <th className="py-3 px-4 text-right">Principal</th>
                  <th className="py-3 px-4 text-right">Outstanding</th>
                  <th className="py-3 px-4 text-right">Interest Rate</th>
                  <th className="py-3 px-4 text-right">Monthly Installment</th>
                  <th className="py-3 px-4 text-center">Status</th>
                  <th className="py-3 px-4 text-center">Days Past Due</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {loading ? (
                  <tr>
                    <td colSpan={9} className="py-12 text-center text-slate-400">Loading loan records...</td>
                  </tr>
                ) : (
                  loans.map((l) => (
                    <tr key={l.loan_id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4 font-mono font-bold text-slate-800">{l.loan_id}</td>
                      <td className="py-3 px-4 font-mono text-sky-700">{l.customer_id}</td>
                      <td className="py-3 px-4 font-medium text-slate-900">{l.loan_type}</td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800">{formatCurrency(l.loan_amount)}</td>
                      <td className="py-3 px-4 text-right font-mono font-medium text-slate-900">{formatCurrency(l.outstanding_balance)}</td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800">{l.interest_rate}%</td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800">{formatCurrency(l.monthly_installment)}</td>
                      <td className="py-3 px-4 text-center">
                        <span className={`px-2 py-0.5 rounded text-[11px] font-medium ${
                          l.repayment_status === 'Default' ? 'bg-red-50 text-red-700 font-bold' :
                          l.days_past_due > 0 ? 'bg-amber-50 text-amber-700' : 'bg-emerald-50 text-emerald-700'
                        }`}>
                          {l.repayment_status}
                        </span>
                      </td>
                      <td className="py-3 px-4 text-center font-mono font-bold">
                        <span className={l.days_past_due > 0 ? 'text-amber-600' : 'text-slate-400'}>
                          {l.days_past_due} DPD
                        </span>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="p-4 border-t border-slate-200 flex items-center justify-between text-xs text-slate-500">
            <span>Showing page {page} (25 per page)</span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page <= 1 || loading}
                className="flex items-center gap-1 px-3 py-1.5 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-40"
              >
                <ChevronLeft className="w-3.5 h-3.5" /> Prev
              </button>
              <button
                onClick={() => setPage(page + 1)}
                disabled={loans.length < 25 || loading}
                className="flex items-center gap-1 px-3 py-1.5 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-40"
              >
                Next <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
