'use client';
import React from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  LayoutDashboard, Users, Landmark, PiggyBank,
  CreditCard, UploadCloud, PlusCircle, CheckCircle2,
  Activity, BarChart3, ShieldAlert
} from 'lucide-react';

const NAV_ITEMS = [
  { href: '/', label: 'Overview', icon: LayoutDashboard },
  { href: '/customers', label: 'Customers', icon: Users },
  { href: '/loans', label: 'Loan Portfolio', icon: Landmark },
  { href: '/deposits', label: 'Deposits', icon: PiggyBank },
  { href: '/credit-cards', label: 'Credit Cards', icon: CreditCard },
  { href: '/import', label: 'Import Data', icon: UploadCloud },
  { href: '/manual', label: 'Add Record', icon: PlusCircle },
  { href: '/quality', label: 'Data Quality & Pipeline', icon: CheckCircle2 },
  { href: '/powerbi', label: 'Power BI Showcase', icon: BarChart3 },
];

export const Sidebar: React.FC = () => {
  const pathname = usePathname();

  return (
    <aside className="w-64 bg-slate-900 text-slate-300 min-h-screen flex flex-col border-r border-slate-800 shrink-0">
      {/* Brand Header */}
      <div className="h-16 flex items-center px-6 border-b border-slate-800 gap-3">
        <div className="w-8 h-8 rounded-lg bg-sky-500 flex items-center justify-center text-white font-bold text-sm shadow-sm">
          BR
        </div>
        <div>
          <h1 className="font-semibold text-white text-sm tracking-tight leading-none">
            Banking Risk
          </h1>
          <p className="text-[11px] text-slate-400 mt-0.5">Financial Intelligence</p>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <div className="px-3 pb-2 text-[10px] font-semibold tracking-wider text-slate-400 uppercase">
          Core Analytics
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href || (item.href !== '/' && pathname.startsWith(item.href));

          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                isActive
                  ? 'bg-sky-600/20 text-sky-400 font-semibold'
                  : 'text-slate-300 hover:bg-slate-800 hover:text-white'
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? 'text-sky-400' : 'text-slate-400'}`} />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {/* Internal System Tag */}
      <div className="p-4 border-t border-slate-800 text-[11px] text-slate-400">
        <div className="flex items-center gap-2 mb-1.5 text-slate-300 font-medium">
          <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
          <span>Analytics Engine Online</span>
        </div>
        <p className="text-[10px] leading-tight text-slate-400">
          Internal Risk & Business Intelligence Platform
        </p>
      </div>
    </aside>
  );
};
