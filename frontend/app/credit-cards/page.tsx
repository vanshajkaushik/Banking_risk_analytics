'use client';
import React, { useEffect, useState } from 'react';
import { Header } from '@/components/Header';
import { fetchCreditCards } from '@/lib/api';
import { CreditCard, AlertTriangle, ChevronLeft, ChevronRight } from 'lucide-react';

export default function CreditCardsPage() {
  const [cards, setCards] = useState<any[]>([]);
  const [stressTiers, setStressTiers] = useState<any[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [highUtilOnly, setHighUtilOnly] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchCreditCards(page, 25, highUtilOnly)
      .then((data) => {
        setCards(data.items || []);
        setStressTiers(data.utilization_stress_tiers || []);
        setTotal(data.total || 0);
      })
      .catch((err) => console.error(err))
      .finally(() => setLoading(false));
  }, [page, highUtilOnly]);

  const formatCurrency = (v: number) => `$${Number(v || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Credit Card Utilization & Stress Monitoring"
        subtitle={`Revolving credit limits, drawn balances, and payment behavior (${total.toLocaleString()} accounts)`}
      />

      <main className="flex-1 p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Utilization Stress Tier Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
          {stressTiers.map((t) => (
            <div key={t.utilization_tier} className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm">
              <span className="text-[11px] font-semibold text-slate-500 uppercase">{t.utilization_tier}</span>
              <p className="text-lg font-bold text-slate-900 mt-1 font-mono">{t.card_count?.toLocaleString()} cards</p>
              <div className="mt-2 pt-2 border-t border-slate-100 text-[11px] text-slate-500 space-y-0.5">
                <div className="flex justify-between">
                  <span>Drawn:</span>
                  <span className="font-mono text-slate-800">{formatCurrency(t.total_drawn_balance)}</span>
                </div>
                <div className="flex justify-between">
                  <span>Late Rate:</span>
                  <span className={`font-mono font-bold ${t.late_payment_rate_pct > 10 ? 'text-red-600' : 'text-slate-700'}`}>
                    {t.late_payment_rate_pct}%
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>

        {/* Filter Toggle */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex items-center justify-between">
          <label className="flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={highUtilOnly}
              onChange={(e) => {
                setHighUtilOnly(e.target.checked);
                setPage(1);
              }}
              className="w-4 h-4 rounded text-sky-600 focus:ring-sky-500"
            />
            <span>Show Only High Utilization Stress Accounts (≥75% Drawn)</span>
          </label>
          <span className="text-xs text-slate-400 font-mono">Accounts: {total.toLocaleString()}</span>
        </div>

        {/* Credit Cards Table */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50/80 border-b border-slate-200 text-slate-500 uppercase tracking-wider font-semibold">
                <tr>
                  <th className="py-3 px-4">Card ID</th>
                  <th className="py-3 px-4">Customer ID</th>
                  <th className="py-3 px-4">Product</th>
                  <th className="py-3 px-4 text-right">Credit Limit</th>
                  <th className="py-3 px-4 text-right">Current Balance</th>
                  <th className="py-3 px-4 text-right">Utilization %</th>
                  <th className="py-3 px-4 text-right">Min Payment</th>
                  <th className="py-3 px-4 text-center">Payment Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {loading ? (
                  <tr>
                    <td colSpan={8} className="py-12 text-center text-slate-400">Loading credit card records...</td>
                  </tr>
                ) : (
                  cards.map((c) => (
                    <tr key={c.card_id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4 font-mono font-bold text-slate-800">{c.card_id}</td>
                      <td className="py-3 px-4 font-mono text-sky-700">{c.customer_id}</td>
                      <td className="py-3 px-4 font-medium text-slate-900">{c.card_type}</td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800">{formatCurrency(c.credit_limit)}</td>
                      <td className="py-3 px-4 text-right font-mono font-bold text-slate-900">{formatCurrency(c.current_balance)}</td>
                      <td className="py-3 px-4 text-right font-mono">
                        <span className={`px-1.5 py-0.5 rounded text-[11px] font-bold ${
                          c.utilization_ratio >= 80 ? 'bg-red-50 text-red-700' :
                          c.utilization_ratio >= 50 ? 'bg-amber-50 text-amber-700' :
                          'bg-emerald-50 text-emerald-700'
                        }`}>
                          {c.utilization_ratio}%
                        </span>
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-slate-700">{formatCurrency(c.minimum_payment)}</td>
                      <td className="py-3 px-4 text-center">
                        <span className={`px-2 py-0.5 rounded text-[11px] font-medium ${
                          c.payment_status === 'Late' ? 'bg-red-50 text-red-700 font-bold' :
                          c.payment_status === 'Full Payment' ? 'bg-emerald-50 text-emerald-700' :
                          'bg-slate-100 text-slate-700'
                        }`}>
                          {c.payment_status}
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
                disabled={cards.length < 25 || loading}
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
