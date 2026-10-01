'use client';
import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { Header } from '@/components/Header';
import { RiskBadge } from '@/components/RiskBadge';
import { fetchCustomers } from '@/lib/api';
import { Customer } from '@/lib/types';
import { Search, Filter, ArrowUpDown, ChevronLeft, ChevronRight, Eye } from 'lucide-react';

export default function CustomersPage() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [limit] = useState(25);
  const [search, setSearch] = useState('');
  const [riskCategory, setRiskCategory] = useState('');
  const [sortBy, setSortBy] = useState('risk_score');
  const [sortDesc, setSortDesc] = useState(true);
  const [loading, setLoading] = useState(true);

  const loadCustomers = async () => {
    setLoading(true);
    try {
      const data = await fetchCustomers({
        page,
        limit,
        search: search.trim() || undefined,
        risk_category: riskCategory || undefined,
        sort_by: sortBy,
        sort_desc: sortDesc,
      });
      setCustomers(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      console.error('Failed to load customers:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadCustomers();
  }, [page, riskCategory, sortBy, sortDesc]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setPage(1);
    loadCustomers();
  };

  const totalPages = Math.ceil(total / limit) || 1;

  const formatCurrency = (v: number) => `$${Number(v || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 0 })}`;

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Customer Risk Directory"
        subtitle={`Searchable portfolio database (${total.toLocaleString()} total accounts)`}
      />

      <main className="flex-1 p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Controls Bar: Search & Filter */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-sm flex flex-col md:flex-row gap-4 items-center justify-between">
          <form onSubmit={handleSearchSubmit} className="relative flex-1 w-full">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              placeholder="Search by Customer ID, Code, or City..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-4 py-2 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500"
            />
          </form>

          <div className="flex items-center gap-3 w-full md:w-auto">
            {/* Risk Category Filter */}
            <select
              value={riskCategory}
              onChange={(e) => {
                setRiskCategory(e.target.value);
                setPage(1);
              }}
              className="px-3 py-2 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 text-slate-700"
            >
              <option value="">All Risk Categories</option>
              <option value="LOW RISK">Low Risk</option>
              <option value="MEDIUM RISK">Medium Risk</option>
              <option value="HIGH RISK">High Risk</option>
              <option value="CRITICAL / REVIEW REQUIRED">Critical / Review</option>
            </select>

            {/* Sort Dropdown */}
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="px-3 py-2 text-xs bg-slate-50 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-sky-500/20 focus:border-sky-500 text-slate-700"
            >
              <option value="risk_score">Sort by Risk Score</option>
              <option value="annual_income">Sort by Annual Income</option>
              <option value="total_outstanding_balance">Sort by Outstanding Loans</option>
              <option value="avg_credit_utilization">Sort by Credit Utilization</option>
              <option value="age">Sort by Age</option>
            </select>

            {/* Sort Direction Toggle */}
            <button
              onClick={() => setSortDesc(!sortDesc)}
              className="p-2 border border-slate-200 rounded-lg bg-slate-50 hover:bg-slate-100 text-slate-600"
              title={sortDesc ? 'Descending' : 'Ascending'}
            >
              <ArrowUpDown className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Customer Table */}
        <div className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50/80 border-b border-slate-200 text-slate-500 uppercase tracking-wider font-semibold">
                <tr>
                  <th className="py-3 px-4">Customer</th>
                  <th className="py-3 px-4">Demographics</th>
                  <th className="py-3 px-4 text-right">Income</th>
                  <th className="py-3 px-4 text-right">Loan Outstanding</th>
                  <th className="py-3 px-4 text-right">Credit Util</th>
                  <th className="py-3 px-4 text-right">Deposit Bal</th>
                  <th className="py-3 px-4 text-center">DTI %</th>
                  <th className="py-3 px-4 text-center">Risk Assessment</th>
                  <th className="py-3 px-4 text-center">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {loading ? (
                  <tr>
                    <td colSpan={9} className="py-12 text-center text-slate-400">
                      Loading customer risk records...
                    </td>
                  </tr>
                ) : customers.length === 0 ? (
                  <tr>
                    <td colSpan={9} className="py-12 text-center text-slate-400">
                      No customer records match the current filter criteria.
                    </td>
                  </tr>
                ) : (
                  customers.map((c) => (
                    <tr key={c.customer_id} className="hover:bg-slate-50/80 transition-colors">
                      <td className="py-3 px-4">
                        <div className="font-semibold text-slate-900">{c.customer_code}</div>
                        <div className="text-[11px] text-slate-400 font-mono">{c.customer_id}</div>
                      </td>
                      <td className="py-3 px-4">
                        <div className="font-medium text-slate-800">{c.occupation}</div>
                        <div className="text-[11px] text-slate-400">{c.age} yrs • {c.city}, {c.state}</div>
                      </td>
                      <td className="py-3 px-4 text-right font-mono font-medium text-slate-800">
                        {formatCurrency(c.annual_income)}
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800">
                        {formatCurrency(c.total_outstanding_balance)}
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800">
                        <span className={`px-1.5 py-0.5 rounded text-[11px] ${c.avg_credit_utilization > 75 ? 'bg-orange-50 text-orange-700 font-bold' : 'text-slate-700'}`}>
                          {c.avg_credit_utilization}%
                        </span>
                      </td>
                      <td className="py-3 px-4 text-right font-mono text-slate-800">
                        {formatCurrency(c.total_deposit_balance)}
                      </td>
                      <td className="py-3 px-4 text-center font-mono text-slate-700">
                        {c.debt_to_income_ratio}%
                      </td>
                      <td className="py-3 px-4 text-center">
                        <RiskBadge category={c.risk_category} score={c.risk_score} size="sm" />
                      </td>
                      <td className="py-3 px-4 text-center">
                        <Link
                          href={`/customers/${c.customer_id}`}
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-medium text-sky-700 bg-sky-50 border border-sky-200 rounded-md hover:bg-sky-100 transition-colors"
                        >
                          <Eye className="w-3.5 h-3.5" />
                          <span>Dossier</span>
                        </Link>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>

          {/* Pagination Controls */}
          <div className="p-4 border-t border-slate-200 flex items-center justify-between text-xs text-slate-500">
            <span>
              Showing {customers.length > 0 ? (page - 1) * limit + 1 : 0} to {Math.min(page * limit, total)} of {total.toLocaleString()} records
            </span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setPage(Math.max(1, page - 1))}
                disabled={page <= 1 || loading}
                className="flex items-center gap-1 px-3 py-1.5 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-40"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
                <span>Prev</span>
              </button>
              <span className="px-2 font-medium text-slate-800">
                Page {page} of {totalPages}
              </span>
              <button
                onClick={() => setPage(Math.min(totalPages, page + 1))}
                disabled={page >= totalPages || loading}
                className="flex items-center gap-1 px-3 py-1.5 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-40"
              >
                <span>Next</span>
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
