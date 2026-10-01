'use client';
import React from 'react';
import { Database, ShieldCheck, Bell } from 'lucide-react';

interface HeaderProps {
  title: string;
  subtitle?: string;
  actions?: React.ReactNode;
}

export const Header: React.FC<HeaderProps> = ({ title, subtitle, actions }) => {
  return (
    <header className="h-16 bg-white border-b border-slate-200 px-8 flex items-center justify-between shrink-0">
      <div>
        <h2 className="text-lg font-bold text-slate-900 tracking-tight">{title}</h2>
        {subtitle && <p className="text-xs text-slate-500">{subtitle}</p>}
      </div>
      <div className="flex items-center gap-4">
        {actions}
        <div className="flex items-center gap-2 text-xs text-slate-500 border border-slate-200 rounded-lg px-3 py-1.5 bg-slate-50">
          <Database className="w-3.5 h-3.5 text-sky-600" />
          <span>PostgreSQL / SQLite Storage</span>
        </div>
        <div className="flex items-center gap-2 text-xs text-slate-500 border border-slate-200 rounded-lg px-3 py-1.5 bg-slate-50">
          <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
          <span>Risk Preprocessing Active</span>
        </div>
      </div>
    </header>
  );
};
