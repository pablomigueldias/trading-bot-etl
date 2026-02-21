import React from 'react';
import { BrainCircuit } from 'lucide-react';

export function AIModelsPanel({ models }) {
  const modelList = models?.models || [];

  return (
    <div className="bg-slate-800 border border-slate-700 rounded-xl p-6 shadow-lg h-full">
      <div className="flex items-center gap-3 mb-6">
        <div className="p-2 bg-blue-500/20 text-blue-400 rounded-lg">
          <BrainCircuit size={24} />
        </div>
        <h2 className="text-xl font-bold text-white">Frota de IAs</h2>
      </div>
      
      <div className="space-y-4">
        {modelList.length === 0 ? (
          <p className="text-slate-500 text-sm">Nenhuma IA treinada detectada.</p>
        ) : (
          modelList.map((model, idx) => (
            <div key={idx} className="flex items-center justify-between p-3 bg-slate-900/50 rounded-lg border border-slate-700/50">
              <div className="flex items-center gap-3">
                <span className="relative flex h-3 w-3">
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                  <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
                </span>
                <span className="font-bold text-slate-200">{model.asset}</span>
              </div>
              <span className="text-xs font-medium text-emerald-400 bg-emerald-400/10 px-2 py-1 rounded-full">
                Vigiando
              </span>
            </div>
          ))
        )}
      </div>
    </div>
  );
}