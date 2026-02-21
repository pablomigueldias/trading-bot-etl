import React from 'react';

export function MetricCard({ title, value, icon: Icon, trend }) {
  const isPositive = trend >= 0;
  
  return (
    <div className="bg-slate-800 border border-slate-700 rounded-xl p-6 shadow-lg flex items-center justify-between">
      <div>
        <p className="text-slate-400 text-sm font-medium mb-1">{title}</p>
        <h3 className="text-2xl font-bold text-white">{value}</h3>
        {trend !== undefined && (
          <p className={`text-sm mt-2 font-medium ${isPositive ? 'text-emerald-400' : 'text-rose-400'}`}>
            {isPositive ? '↑' : '↓'} {Math.abs(trend).toFixed(2)}%
          </p>
        )}
      </div>
      <div className="p-4 bg-slate-900/50 rounded-lg text-blue-400">
        <Icon size={24} />
      </div>
    </div>
  );
}