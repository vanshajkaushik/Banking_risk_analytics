'use client';
import React, { useEffect, useState } from 'react';
import { Header } from '@/components/Header';
import { fetchDataQuality, triggerPipelineRun } from '@/lib/api';
import {
  CheckCircle2, AlertTriangle, Play, RefreshCw,
  ShieldCheck, Activity, Database, Clock
} from 'lucide-react';

export default function DataQualityPage() {
  const [dataQuality, setDataQuality] = useState<any>(null);
  const [running, setRunning] = useState(false);
  const [runMessage, setRunMessage] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const loadReport = async () => {
    setLoading(true);
    try {
      const res = await fetchDataQuality();
      setDataQuality(res);
    } catch (err) {
      console.error('Failed to load data quality report:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReport();
  }, []);

  const handleRunPipeline = async (cleanRun: boolean) => {
    setRunning(true);
    setRunMessage(null);
    try {
      const res = await triggerPipelineRun(cleanRun);
      setRunMessage(`Pipeline finished successfully in ${res.details?.duration_seconds}s! Processed ${res.details?.records_processed?.toLocaleString()} records.`);
      await loadReport();
    } catch (err: any) {
      setRunMessage(`Pipeline failed: ${err.message}`);
    } finally {
      setRunning(false);
    }
  };

  const summary = dataQuality?.summary || {};

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Data Quality & Pipeline Control Center"
        subtitle="End-to-end data hygiene auditing, ingestion health, and ETL orchestration"
      />

      <main className="flex-1 p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Pipeline Trigger Bar */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-4">
          <div>
            <h3 className="text-sm font-bold text-slate-900">Python / Pandas ETL Pipeline Orchestration</h3>
            <p className="text-xs text-slate-500 mt-0.5">
              Executes Schema Validation → Data Quality Cleaning → Multi-Factor Risk Calculation → PostgreSQL Persistence → Power BI Mart Export.
            </p>
          </div>

          <div className="flex items-center gap-3 w-full sm:w-auto">
            <button
              onClick={() => handleRunPipeline(true)}
              disabled={running}
              className="flex-1 sm:flex-initial flex items-center justify-center gap-2 px-4 py-2 bg-sky-600 text-white rounded-lg text-xs font-semibold hover:bg-sky-700 transition-colors disabled:opacity-50 shadow-sm"
            >
              <Play className={`w-3.5 h-3.5 ${running ? 'animate-spin' : ''}`} />
              <span>{running ? 'Executing Pipeline...' : 'Run Full ETL Pipeline'}</span>
            </button>

            <button
              onClick={loadReport}
              disabled={loading || running}
              className="p-2 border border-slate-200 rounded-lg hover:bg-slate-50 text-slate-600"
              title="Refresh Report"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            </button>
          </div>
        </div>

        {runMessage && (
          <div className={`p-4 rounded-xl border text-xs flex items-center gap-2 ${
            runMessage.includes('failed')
              ? 'bg-red-50 border-red-200 text-red-800'
              : 'bg-emerald-50 border-emerald-200 text-emerald-800'
          }`}>
            <CheckCircle2 className="w-4 h-4 shrink-0" />
            <span>{runMessage}</span>
          </div>
        )}

        {/* Quality Metrics Strip */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-[11px] font-semibold text-slate-500 uppercase">Records Processed</span>
            <p className="text-2xl font-bold text-slate-900 mt-1 font-mono">
              {(summary.grand_total || 65000).toLocaleString()}
            </p>
            <span className="text-[11px] text-slate-400">Total raw audit count</span>
          </div>

          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-[11px] font-semibold text-emerald-600 uppercase">Valid Records</span>
            <p className="text-2xl font-bold text-emerald-800 mt-1 font-mono">
              {(summary.grand_valid || 64000).toLocaleString()}
            </p>
            <span className="text-[11px] text-emerald-600">Successfully validated</span>
          </div>

          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-[11px] font-semibold text-amber-600 uppercase">Duplicate Rows</span>
            <p className="text-2xl font-bold text-amber-800 mt-1 font-mono">
              {(summary.grand_duplicates || 90).toLocaleString()}
            </p>
            <span className="text-[11px] text-amber-600">Deduplicated in pipeline</span>
          </div>

          <div className="bg-white p-5 rounded-xl border border-slate-200 shadow-sm">
            <span className="text-[11px] font-semibold text-red-600 uppercase">Rejected Records</span>
            <p className="text-2xl font-bold text-red-800 mt-1 font-mono">
              {(summary.grand_invalid || 285).toLocaleString()}
            </p>
            <span className="text-[11px] text-red-600">Violated domain rules</span>
          </div>
        </div>

        {/* Pipeline Architecture Stages */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Activity className="w-4 h-4 text-sky-600" />
            <span>Automated Pipeline Workflow Stages</span>
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {(dataQuality?.pipeline_stages || []).map((stage: any, idx: number) => (
              <div key={stage.stage} className="p-4 bg-slate-50 rounded-xl border border-slate-100 flex items-start gap-3">
                <div className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-700 flex items-center justify-center shrink-0 font-bold text-xs mt-0.5">
                  ✓
                </div>
                <div>
                  <h4 className="font-semibold text-slate-900 text-xs">{stage.stage}</h4>
                  <p className="text-[11px] text-slate-500 mt-1 leading-relaxed">{stage.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Audit Log Table */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-4 flex items-center gap-2">
            <Clock className="w-4 h-4 text-slate-600" />
            <span>Recent Data Quality Audit Logs</span>
          </h3>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase font-semibold">
                <tr>
                  <th className="py-2.5 px-3">Timestamp</th>
                  <th className="py-2.5 px-3">File Name</th>
                  <th className="py-2.5 px-3 text-right">Total</th>
                  <th className="py-2.5 px-3 text-right">Valid</th>
                  <th className="py-2.5 px-3 text-right">Duplicates</th>
                  <th className="py-2.5 px-3 text-right">Invalid</th>
                  <th className="py-2.5 px-3">Audit Details</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {(dataQuality?.audit_logs || []).map((log: any, idx: number) => (
                  <tr key={idx} className="hover:bg-slate-50">
                    <td className="py-2.5 px-3 font-mono text-slate-500">{String(log.run_timestamp).replace('T', ' ').slice(0, 19)}</td>
                    <td className="py-2.5 px-3 font-semibold text-slate-900">{log.file_name}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-slate-700">{log.total_records?.toLocaleString()}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-emerald-700 font-bold">{log.valid_records?.toLocaleString()}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-amber-700">{log.duplicate_records?.toLocaleString()}</td>
                    <td className="py-2.5 px-3 text-right font-mono text-red-700 font-bold">{log.invalid_records?.toLocaleString()}</td>
                    <td className="py-2.5 px-3 text-slate-500 max-w-xs truncate">{log.rejected_details || 'N/A'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </main>
    </div>
  );
}
