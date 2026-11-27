import React from 'react';
import type { LucideIcon } from 'lucide-react';

interface KpiCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: LucideIcon;
  trend?: string;
  color?: 'cyan' | 'emerald' | 'orange' | 'purple';
}

export const KpiCard: React.FC<KpiCardProps> = ({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  color = 'cyan',
}) => {
  const colorMap = {
    cyan: 'from-cyan-500/20 to-cyan-600/5 text-cyan-600 dark:text-cyan-400 border-cyan-500/20',
    emerald: 'from-emerald-500/20 to-emerald-600/5 text-emerald-600 dark:text-emerald-400 border-emerald-500/20',
    orange: 'from-orange-500/20 to-orange-600/5 text-orange-600 dark:text-orange-400 border-orange-500/20',
    purple: 'from-purple-500/20 to-purple-600/5 text-purple-600 dark:text-purple-400 border-purple-500/20',
  };

  return (
    <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 relative overflow-hidden group hover:border-cyan-500/40 transition-all duration-300 shadow-sm shadow-slate-200/50 dark:shadow-none">
      <div className="flex items-center justify-between mb-3">
        <span className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">{title}</span>
        <div className={`p-2.5 rounded-xl bg-gradient-to-br border ${colorMap[color]}`}>
          <Icon className="w-5 h-5" />
        </div>
      </div>
      <div className="flex items-baseline gap-2">
        <span className="text-2xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">{value}</span>
        {trend && <span className="text-xs font-bold text-emerald-600 dark:text-emerald-400">{trend}</span>}
      </div>
      {subtitle && <p className="text-xs text-slate-500 dark:text-slate-400 font-medium mt-1.5">{subtitle}</p>}
    </div>
  );
};
