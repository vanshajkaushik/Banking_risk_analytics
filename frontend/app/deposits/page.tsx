'use client';
import React, { useEffect, useState } from 'react';
import { Header } from '@/components/Header';
import { fetchDeposits } from '@/lib/api';
import { PiggyBank, ShieldCheck, ChevronLeft, ChevronRight } from 'lucide-react';

export default function DepositsPage() {
  const [deposits, setDeposits] = useState<any[]>([]);
  const [summary, setSummary] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [accountType, setAccountType] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchDeposits(page, 25, accountType || undefined)
      .then((data) => {
        setDeposits(data.items || []);
        setSummary(data.account_type_summary || []);
        setTotal(data.total || 0);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, [page, accountType]);

  const formatCurrency = (v: number) => `$${Number(v || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Deposit Behavior & Liquidity Analytics"
        subtitle={`Consumer and commercial deposit base (${total.toLocaleString()} active accounts)`}
      />

      <main className="flex-1 p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Account Type Summary Strip */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {summary.map((s) => (
            <div key={s.account_type} className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
              <span className="text-[11px] font-semibold text-slate-500 uppercase">{s.account_type}</span>
              <p className="text-lg font-bold text-slate-900 mt-1 font-mono">{formatCurrency(s.total_balance)}</p>
              <div className="mt-2 pt-2 border-t border-slate-100 flex items-center justify-between text-[11px] text-slate-500">
                <span>Accounts: <strong className="font-mono text-slate-700">{s.account_count?.toLocaleString()}</strong></span>
                <span>Avg APY: <strong className="font-mono text-emerald-700">{s.avg_interest_rate}%</strong></span>
              </div>
            </div>
          ))}
        </div>

        {/* Filters */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="text-xs font-semibold text-slate-700">Account Type:</span>
            <select
              value={accountType}
              onChange={(e) => {
                setAccountType(e.target.value);
                setPage(1);
              }}
              className="px-3 py-1.5 text-xs bg-slate-50 border border-slate-200 rounded-lg text-slate-700"
            >
              <option value="">All Account Types</option>
              <option value="Checking">Checking</option>
              <option value="Savings">Savings</option>
              <option value="Money Market">Money Market</option>
              <option value="Certificate of Deposit">Certificate of Deposit</option>
            </select>
          </div>
          <span className="text-xs text-slate-400 font-mono">Accounts: {total.toLocaleString()}</span>
        </div>

        {/* Deposits Table */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50/80 border-b border-slate-200 text-slate-500 uppercase tracking-wider font-semibold">
                <tr>
                  <th className="py-3 px-4">Deposit ID</th>
                  <th className="py-3 px-4">Customer ID</th>
                  <th className="py-3 px-4">Account Type</th>
                  <th className="py-3 px-4 text-right">Current Balance</th>
                  <th className="py-3 px-4 text-right">Last Deposit Amount</th>
                  <th className="py-3 px-4 text-right">Interest Rate (APY)</th>
                  <th className="py-3 px-4 text-center">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {loading ? (
                  <tr>
                    <td colSpan={7} className="py-12 text-center text-slate-400">Loading deposit records...</td>
                  </tr>
                ) : (
                  deposits.map((d) => (
                    <tr key={d.deposit_id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4 font-mono font-bold text-slate-800">{d.deposit_id}</td>
                      <td className="py-3 px-4 font-mono text-sky-700">{d.customer_id}</td>
                      <td className="py-3 px-4 font-medium text-slate-900">{d.account_type}</td>
                      <td className="py-3 px-4 text-right font-mono font-bold text-slate-900">{formatCurrency(d.balance)}</td>
                      <td className="py-3 px-4 text-right font-mono text-slate-700">{formatCurrency(d.deposit_amount)}</td>
                      <td className="py-3 px-4 text-right font-mono text-emerald-700 font-medium">{d.interest_rate}%</td>
                      <td className="py-3 px-4 text-center">
                        <span className="px-2 py-0.5 rounded text-[11px] font-medium bg-emerald-50 text-emerald-700">
                          {d.account_status}
                        </span>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          <div className="p-4 border-t border-slate-200 flex items-center justify-between text-xs text-slate-500">
            <span>Page {page} of {Math.ceil(total / 25) || 1}</span>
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
                disabled={deposits.length < 25 || loading}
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
