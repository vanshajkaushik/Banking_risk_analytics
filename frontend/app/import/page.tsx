'use client';
import React, { useState } from 'react';
import { Header } from '@/components/Header';
import { validateImportFile, confirmImport } from '@/lib/api';
import { ImportValidationResult } from '@/lib/types';
import {
  UploadCloud, CheckCircle2, AlertCircle, FileText,
  AlertTriangle, ArrowRight, Database, RefreshCw
} from 'lucide-react';

export default function ImportPage() {
  const [file, setFile] = useState<File | null>(null);
  const [validating, setValidating] = useState(false);
  const [committing, setCommitting] = useState(false);
  const [result, setResult] = useState<ImportValidationResult | null>(null);
  const [commitMessage, setCommitMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setResult(null);
      setCommitMessage(null);
      setError(null);
    }
  };

  const handleValidate = async () => {
    if (!file) return;
    setValidating(true);
    setError(null);
    try {
      const res = await validateImportFile(file);
      setResult(res);
    } catch (err: any) {
      setError(err.message || 'Validation failed.');
    } finally {
      setValidating(false);
    }
  };

  const handleConfirm = async () => {
    if (!result || !result.preview_valid_sample) return;
    setCommitting(true);
    setError(null);
    try {
      const res = await confirmImport(
        result.file_name,
        result.detected_entity,
        result.preview_valid_sample
      );
      setCommitMessage(res.message);
    } catch (err: any) {
      setError(err.message || 'Failed to commit records to database.');
    } finally {
      setCommitting(false);
    }
  };

  return (
    <div className="flex-1 flex flex-col h-screen overflow-y-auto">
      <Header
        title="Import Banking Data"
        subtitle="Automated schema detection, multi-tier data quality validation, and database ingestion"
      />

      <main className="flex-1 p-8 space-y-6 max-w-7xl mx-auto w-full">
        {/* Upload Box */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 className="text-sm font-bold text-slate-900 mb-2">Upload Banking CSV or Excel File</h3>
          <p className="text-xs text-slate-500 mb-4">
            Upload raw records for Customers, Loans, Deposits, Credit Cards, or Transactions. The engine performs schema recognition and domain hygiene audits.
          </p>

          <div className="flex flex-col sm:flex-row items-center gap-4">
            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={handleFileChange}
              className="text-xs text-slate-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-sky-50 file:text-sky-700 hover:file:bg-sky-100"
            />

            <button
              onClick={handleValidate}
              disabled={!file || validating}
              className="flex items-center gap-2 px-4 py-2 bg-sky-600 text-white rounded-lg text-xs font-semibold hover:bg-sky-700 transition-colors disabled:opacity-50 shadow-sm"
            >
              <UploadCloud className={`w-4 h-4 ${validating ? 'animate-spin' : ''}`} />
              <span>{validating ? 'Inspecting & Auditing...' : 'Validate & Audit File'}</span>
            </button>
          </div>

          {error && (
            <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg text-xs text-red-700 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-red-600 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {commitMessage && (
            <div className="mt-4 p-3 bg-emerald-50 border border-emerald-200 rounded-lg text-xs text-emerald-800 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0" />
              <span>{commitMessage}</span>
            </div>
          )}
        </div>

        {/* Validation Audit Summary */}
        {result && (
          <div className="space-y-6">
            <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
              <div className="flex items-center justify-between pb-4 border-b border-slate-100">
                <div>
                  <span className="text-[11px] text-slate-400 uppercase font-medium">Detected Entity Type</span>
                  <h4 className="text-base font-bold text-slate-900 capitalize mt-0.5">
                    {result.detected_entity} Records
                  </h4>
                </div>
                <div className="text-right">
                  <span className="text-[11px] text-slate-400 uppercase font-medium">Source File</span>
                  <p className="text-xs font-mono font-medium text-slate-700 mt-0.5">{result.file_name}</p>
                </div>
              </div>

              {/* Counts Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6">
                <div className="p-4 bg-slate-50 rounded-xl border border-slate-100">
                  <span className="text-xs text-slate-500 font-medium">Rows Received</span>
                  <p className="text-2xl font-bold text-slate-900 mt-1">{result.total_rows.toLocaleString()}</p>
                </div>

                <div className="p-4 bg-emerald-50 rounded-xl border border-emerald-100">
                  <span className="text-xs text-emerald-700 font-medium">Valid Records</span>
                  <p className="text-2xl font-bold text-emerald-800 mt-1">{result.valid_rows.toLocaleString()}</p>
                </div>

                <div className="p-4 bg-amber-50 rounded-xl border border-amber-100">
                  <span className="text-xs text-amber-700 font-medium">Duplicate Rows</span>
                  <p className="text-2xl font-bold text-amber-800 mt-1">{result.duplicate_rows.toLocaleString()}</p>
                </div>

                <div className="p-4 bg-red-50 rounded-xl border border-red-100">
                  <span className="text-xs text-red-700 font-medium">Invalid Records</span>
                  <p className="text-2xl font-bold text-red-800 mt-1">{result.invalid_rows.toLocaleString()}</p>
                </div>
              </div>

              {/* Ready to process & commit action */}
              <div className="mt-6 pt-4 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-4">
                <div>
                  <p className="text-sm font-semibold text-slate-900">
                    Ready to Process: <span className="text-emerald-600">{result.valid_rows.toLocaleString()}</span> valid records
                  </p>
                  <p className="text-xs text-slate-500">
                    Rejected records ({result.invalid_rows + result.duplicate_rows}) will be logged to the audit report and excluded from insertion.
                  </p>
                </div>

                <button
                  onClick={handleConfirm}
                  disabled={!result.can_commit || committing}
                  className="flex items-center gap-2 px-5 py-2.5 bg-emerald-600 text-white rounded-lg text-xs font-semibold hover:bg-emerald-700 transition-colors disabled:opacity-50 shadow-sm"
                >
                  <Database className={`w-4 h-4 ${committing ? 'animate-spin' : ''}`} />
                  <span>{committing ? 'Inserting into Database...' : 'Confirm & Ingest Valid Data'}</span>
                </button>
              </div>
            </div>

            {/* Rejection Audit Details */}
            {result.errors_sample && result.errors_sample.length > 0 && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                <div className="flex items-center justify-between mb-4">
                  <h4 className="text-sm font-bold text-red-800 flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4 text-red-600" />
                    <span>Row-Level Rejection Audit ({result.errors_sample.length} reasons shown)</span>
                  </h4>
                  <span className="text-xs text-slate-400">Strict banking domain boundaries</span>
                </div>

                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-red-50/50 border-b border-red-100 text-red-800 uppercase font-semibold">
                      <tr>
                        <th className="py-2.5 px-3">Row #</th>
                        <th className="py-2.5 px-3">Field</th>
                        <th className="py-2.5 px-3">Encountered Value</th>
                        <th className="py-2.5 px-3">Exact Rejection Reason</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {result.errors_sample.map((err, idx) => (
                        <tr key={idx} className="hover:bg-slate-50">
                          <td className="py-2.5 px-3 font-mono font-bold text-slate-700">Row {err.row_number}</td>
                          <td className="py-2.5 px-3 font-mono text-slate-800">{err.field}</td>
                          <td className="py-2.5 px-3 font-mono text-red-700 bg-red-50/30 rounded max-w-[150px] truncate">
                            {err.value}
                          </td>
                          <td className="py-2.5 px-3 text-slate-700">{err.reason}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}

            {/* Preview of Valid Records */}
            {result.preview_valid_sample && result.preview_valid_sample.length > 0 && (
              <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
                <h4 className="text-sm font-bold text-slate-900 mb-3 flex items-center gap-2">
                  <FileText className="w-4 h-4 text-sky-600" />
                  <span>Valid Records Preview (First 10 Clean Rows)</span>
                </h4>

                <div className="overflow-x-auto max-h-72 border border-slate-200 rounded-lg">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-50 border-b border-slate-200 text-slate-600 uppercase font-semibold sticky top-0">
                      <tr>
                        {Object.keys(result.preview_valid_sample[0] || {}).map((col) => (
                          <th key={col} className="py-2 px-3 whitespace-nowrap">{col}</th>
                        ))}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {result.preview_valid_sample.map((row, idx) => (
                        <tr key={idx} className="hover:bg-slate-50">
                          {Object.values(row).map((val: any, cidx) => (
                            <td key={cidx} className="py-2 px-3 font-mono text-slate-700 whitespace-nowrap">
                              {String(val ?? '')}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  );
}
