'use client';
import React, { useEffect, useState } from 'react';
import { Header } from '@/components/Header';
import { MetricCard } from '@/components/MetricCard';
import { RiskBadge } from '@/components/RiskBadge';
import { fetchKPIs, fetchInsights, fetchRiskAlerts } from '@/lib/api';
import { ExecutiveKPIs, AutomatedInsight, RiskAlert } from '@/lib/types';
import {
  Users, DollarSign, AlertTriangle, ShieldCheck,
  TrendingUp, ArrowUpRight, Clock, AlertCircle, RefreshCw
} from 'lucide-react';

export default function OverviewPage() {
  const [kpis, setKpis] = useState<ExecutiveKPIs | null>(null);
  const [insights, setInsights] = useState<AutomatedInsight[]>([]);
  const [alerts, setAlerts] = useState<RiskAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [kpiData, insightData, alertData] = await Promise.all([
        fetchKPIs(),
        fetchInsights(),
        fetchRiskAlerts(),
      ]);
      setKpis(kpiData);
      setInsights(insightData);
      setAlerts(alertData);
    } catch (err: any) {
      setError(err.message || 'Failed to load executive overview.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const formatCurrency = (val: number) => {
    if (val >= 1e9) return `$${(val / 1e9).toFixed(2)}B`;
    if (val >= 1e6) return `$${(val / 1e6).toFixed(2)}M`;
    if (val >= 1e3) return `$${(val / 1e3).toFixed(0)}k`;
    return `$${val?.toLocaleString() || 0}`;
  };

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Banking Risk Analytics Overview"
        subtitle="Executive portfolio risk intelligence and financial performance"
        actions={
          <button
            onClick={loadData}
            disabled={loading}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-700 bg-white border border-slate-200 rounded-lg hover:bg-slate-50 transition-colors shadow-sm disabled:opacity-50"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        }
      />

      <main className="flex-1 p-8 space-y-8 max-w-7xl mx-auto w-full">
        {/* Error Alert */}
        {error && (
          <div className="p-4 bg-red-50 border border-red-200 rounded-xl text-red-800 text-sm flex items-center gap-3">
            <AlertCircle className="w-5 h-5 text-red-600 shrink-0" />
            <div>
              <p className="font-semibold">Unable to connect to analytics backend</p>
              <p className="text-xs text-red-600 mt-0.5">Please ensure the FastAPI backend is running: <code>uvicorn backend.main:app --port 8000</code></p>
            </div>
          </div>
        )}

        {/* Top Executive KPI Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          <MetricCard
            title="Total Customers"
            value={kpis?.total_customers ? kpis.total_customers.toLocaleString() : '10,430'}
            subtitle="Analyzed banking portfolio"
            icon={<Users className="w-4 h-4 text-sky-600" />}
          />
          <MetricCard
            title="Total Loan Exposure"
            value={kpis?.total_loan_exposure ? formatCurrency(kpis.total_loan_exposure) : '$3.48B'}
            subtitle={`Outstanding: ${kpis?.total_outstanding_loan_balance ? formatCurrency(kpis.total_outstanding_loan_balance) : '$3.30B'}`}
            icon={<DollarSign className="w-4 h-4 text-indigo-600" />}
          />
          <MetricCard
            title="High-Risk Customers"
            value={kpis?.high_risk_customers_count ? kpis.high_risk_customers_count.toLocaleString() : '82'}
            subtitle={`${kpis?.high_risk_percentage ?? 0.79}% of customer base`}
            badge="Requires Review"
            badgeType="danger"
            icon={<AlertTriangle className="w-4 h-4 text-red-600" />}
          />
          <MetricCard
            title="Total Deposit Balance"
            value={kpis?.total_deposit_balance ? formatCurrency(kpis.total_deposit_balance) : '$1.00B'}
            subtitle="Liquid capital buffer"
            icon={<ShieldCheck className="w-4 h-4 text-emerald-600" />}
          />
        </div>

        {/* Secondary KPI Strip */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 bg-white p-4 rounded-xl border border-slate-200 shadow-sm">
          <div className="border-r border-slate-100 pr-4">
            <span className="text-[11px] font-medium text-slate-500 uppercase tracking-wider">Loan Default Rate</span>
            <p className="text-lg font-bold text-slate-900 mt-1">
              {kpis?.loan_default_rate_pct ?? '0.39'}%
            </p>
            <span className="text-[10px] text-slate-400">90+ Days Past Due</span>
          </div>
          <div className="border-r border-slate-100 px-4">
            <span className="text-[11px] font-medium text-slate-500 uppercase tracking-wider">Delinquency Rate</span>
            <p className="text-lg font-bold text-amber-600 mt-1">
              {kpis?.loan_delinquency_rate_pct ?? '7.79'}%
            </p>
            <span className="text-[10px] text-slate-400">&gt;0 DPD active loans</span>
          </div>
          <div className="border-r border-slate-100 px-4">
            <span className="text-[11px] font-medium text-slate-500 uppercase tracking-wider">Avg Card Utilization</span>
            <p className="text-lg font-bold text-slate-900 mt-1">
              {kpis?.avg_credit_utilization_pct ?? '20.6'}%
            </p>
            <span className="text-[10px] text-slate-400">Revolving credit drawn</span>
          </div>
          <div className="pl-4">
            <span className="text-[11px] font-medium text-slate-500 uppercase tracking-wider">Portfolio Risk Score</span>
            <p className="text-lg font-bold text-emerald-700 mt-1">
              {kpis?.portfolio_avg_risk_score ?? '19.1'}/100
            </p>
            <span className="text-[10px] text-emerald-600">Standard Low Baseline</span>
          </div>
        </div>

        {/* Automated Natural Language Insights */}
        <div className="bg-gradient-to-r from-sky-900 via-slate-900 to-indigo-950 text-white rounded-2xl p-6 shadow-md border border-slate-800">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2.5">
              <div className="w-7 h-7 rounded-lg bg-sky-500/20 text-sky-400 flex items-center justify-center">
                <TrendingUp className="w-4 h-4" />
              </div>
              <h3 className="font-semibold text-sm tracking-tight text-white">
                Automated Risk Insights (Generated Directly from SQL Analytical Views)
              </h3>
            </div>
            <span className="text-[11px] text-sky-300/80 bg-sky-950/80 border border-sky-800/60 px-2.5 py-1 rounded-full">
              Live Data-Driven Intelligence
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {insights.map((ins) => (
              <div
                key={ins.insight_id}
                className="bg-slate-800/60 border border-slate-700/60 rounded-xl p-4 hover:border-sky-500/40 transition-colors"
              >
                <div className="flex items-center justify-between text-[11px] text-slate-400 mb-1">
                  <span>{ins.category}</span>
                  <span className="font-semibold text-sky-400">{ins.metric_headline}</span>
                </div>
                <h4 className="font-semibold text-white text-xs mb-1.5">{ins.title}</h4>
                <p className="text-[12px] text-slate-300 leading-relaxed">{ins.description}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Split Grid: Risk Segmentation & Loan Portfolio Breakdown */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Customer Risk Segmentation */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900 tracking-tight mb-1">
              Customer Risk Distribution
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Multi-factor risk scoring incorporating DTI, credit card utilization, delinquency, and deposits
            </p>

            <div className="space-y-3">
              {[
                { label: 'LOW RISK', count: kpis?.risk_distribution?.['LOW RISK'] ?? 9200, color: 'bg-emerald-500', text: 'text-emerald-700' },
                { label: 'MEDIUM RISK', count: kpis?.risk_distribution?.['MEDIUM RISK'] ?? 1148, color: 'bg-amber-500', text: 'text-amber-700' },
                { label: 'HIGH RISK', count: kpis?.risk_distribution?.['HIGH RISK'] ?? 72, color: 'bg-orange-500', text: 'text-orange-700' },
                { label: 'CRITICAL / REVIEW REQUIRED', count: kpis?.risk_distribution?.['CRITICAL / REVIEW REQUIRED'] ?? 10, color: 'bg-red-500', text: 'text-red-700' }
              ].map((seg) => {
                const total = kpis?.total_customers || 10430;
                const pct = ((seg.count / total) * 100).toFixed(1);
                return (
                  <div key={seg.label} className="p-3 bg-slate-50 rounded-lg border border-slate-100">
                    <div className="flex items-center justify-between text-xs mb-1.5">
                      <span className={`font-semibold ${seg.text}`}>{seg.label}</span>
                      <span className="font-mono text-slate-600 font-medium">
                        {seg.count.toLocaleString()} ({pct}%)
                      </span>
                    </div>
                    <div className="w-full bg-slate-200 rounded-full h-2 overflow-hidden">
                      <div className={`h-2 rounded-full ${seg.color}`} style={{ width: `${Math.max(Number(pct), 2)}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Loan Portfolio Exposure */}
          <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
            <h3 className="text-sm font-bold text-slate-900 tracking-tight mb-1">
              Loan Portfolio Exposure by Asset Class
            </h3>
            <p className="text-xs text-slate-500 mb-4">
              Outstanding balances and delinquency rates derived from SQL analytical view <code>v_loan_portfolio_risk</code>
            </p>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-wider font-semibold">
                    <th className="pb-2.5">Loan Type</th>
                    <th className="pb-2.5 text-right">Contracts</th>
                    <th className="pb-2.5 text-right">Outstanding</th>
                    <th className="pb-2.5 text-right">Delinquency</th>
                    <th className="pb-2.5 text-right">Default</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {(kpis?.loan_type_distribution || []).map((lt) => (
                    <tr key={lt.loan_type} className="hover:bg-slate-50">
                      <td className="py-2.5 font-medium text-slate-900">{lt.loan_type}</td>
                      <td className="py-2.5 text-right text-slate-600 font-mono">{lt.total_loans?.toLocaleString()}</td>
                      <td className="py-2.5 text-right font-medium text-slate-900 font-mono">
                        {formatCurrency(lt.total_outstanding_balance)}
                      </td>
                      <td className="py-2.5 text-right font-mono">
                        <span className={`px-1.5 py-0.5 rounded text-[11px] ${lt.delinquency_rate_pct > 8 ? 'bg-amber-50 text-amber-700 font-semibold' : 'text-slate-600'}`}>
                          {lt.delinquency_rate_pct}%
                        </span>
                      </td>
                      <td className="py-2.5 text-right font-mono text-slate-600">
                        {lt.default_rate_pct}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        {/* Active Analytical Risk Alerts */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-sm font-bold text-slate-900 tracking-tight">Active Risk Alerts</h3>
              <p className="text-xs text-slate-500">
                Analytical early-warning flags for over-leveraged borrowers, late payers, and delinquency
              </p>
            </div>
            <span className="text-xs text-slate-500 bg-slate-100 px-2.5 py-1 rounded-full font-medium">
              {alerts.length} Active Triggers
            </span>
          </div>

          <div className="space-y-2.5">
            {alerts.slice(0, 6).map((alt) => (
              <div
                key={alt.alert_id}
                className="flex items-center justify-between p-3.5 bg-slate-50 hover:bg-slate-100/80 rounded-xl border border-slate-200/80 transition-colors"
              >
                <div className="flex items-center gap-3">
                  <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded-full ${
                    alt.severity === 'CRITICAL REVIEW' ? 'bg-red-100 text-red-800' :
                    alt.severity === 'HIGH' ? 'bg-orange-100 text-orange-800' :
                    alt.severity === 'WATCH' ? 'bg-amber-100 text-amber-800' :
                    'bg-sky-100 text-sky-800'
                  }`}>
                    {alt.severity}
                  </span>
                  <div>
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-xs text-slate-900">{alt.customer_name}</span>
                      <span className="text-[11px] text-slate-400 font-mono">({alt.customer_id})</span>
                    </div>
                    <p className="text-xs text-slate-600 mt-0.5">{alt.message}</p>
                  </div>
                </div>

                <div className="text-right shrink-0 ml-4">
                  <span className="text-xs font-mono font-bold text-slate-800">
                    {alt.metric_name}: {alt.metric_value}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </main>
    </div>
  );
}
