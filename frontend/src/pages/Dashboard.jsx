import React, { useState, useEffect } from 'react';
import { Activity, DollarSign, BrainCircuit, Wallet } from 'lucide-react';
import { api } from '../services/api';
import { MetricCard } from '../components/MetricCard';
import { MarketChart } from '../components/MarketChart';
import { AIModelsPanel } from '../components/AIModelsPanel';

export function Dashboard() {
    const [portfolio, setPortfolio] = useState(null);
    const [models, setModels] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        async function fetchData() {
            try {
                const [portRes, modRes] = await Promise.all([
                    api.get('/portfolio'),
                    api.get('/ai-models')
                ]);
                setPortfolio(portRes.data);
                setModels(modRes.data);
            } catch (error) {
                console.error("Erro ao buscar dados:", error);
            } finally {
                setLoading(false);
            }
        }
        fetchData();
        const interval = setInterval(fetchData, 15000);
        return () => clearInterval(interval);
    }, []);

    if (loading) {
        return (
            <div className="flex h-screen items-center justify-center bg-slate-900">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
            </div>
        );
    }

    const equity = portfolio?.equity || 0;
    const positions = portfolio?.active_positions || [];
    const totalUnrealizedPL = positions.reduce((acc, pos) => acc + pos.unrealized_pl, 0);

    return (
        <div className="p-6 md:p-8 max-w-[1600px] mx-auto min-h-screen">

            <header className="mb-8 flex items-center justify-between">
                <div>
                    <h1 className="text-3xl font-black text-white tracking-tight flex items-center gap-3">
                        <Activity className="text-blue-500" size={32} />
                        Synca <span className="text-blue-500 font-light">Quant</span>
                    </h1>
                    <p className="text-slate-400 mt-1 font-medium">Painel de Controle Institucional</p>
                </div>
                <div className="flex items-center gap-2 bg-emerald-500/10 text-emerald-400 px-4 py-2 rounded-full border border-emerald-500/20 shadow-[0_0_15px_rgba(16,185,129,0.1)]">
                    <span className="relative flex h-2 w-2">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500"></span>
                    </span>
                    <span className="text-sm font-bold">Sistema Online</span>
                </div>
            </header>

            {/* Grid de Métricas Principais */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
                <MetricCard title="Patrimônio Total" value={`$${equity.toLocaleString('en-US', { minimumFractionDigits: 2 })}`} icon={Wallet} />
                <MetricCard title="Poder de Compra" value={`$${(portfolio?.buying_power || 0).toLocaleString('en-US', { minimumFractionDigits: 2 })}`} icon={DollarSign} />
                <MetricCard title="Lucro/Prejuízo Aberto" value={`$${totalUnrealizedPL.toFixed(2)}`} icon={Activity} trend={totalUnrealizedPL > 0 ? 1 : (totalUnrealizedPL < 0 ? -1 : 0)} />
                <MetricCard title="Modelos em Execução" value={models?.total_models || 0} icon={BrainCircuit} />
            </div>

            {/* Main Grid: Radares (Esquerda) e Painel IA (Direita) */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 mb-6">

                {/* Grid de Gráficos Específicos */}
                <div className="lg:col-span-9">
                    <div className="flex items-center justify-between mb-4">
                        <h2 className="text-xl font-bold text-white">Radares de Alta Frequência</h2>
                    </div>
                    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                        <MarketChart symbol="BTC/USD" />
                        <MarketChart symbol="ETH/USD" />
                        <MarketChart symbol="SOL/USD" />
                        <MarketChart symbol="DOGE/USD" />
                        <MarketChart symbol="LINK/USD" />
                    </div>
                </div>

                {/* Painel IA Lateral */}
                <div className="lg:col-span-3">
                    <AIModelsPanel models={models} />
                </div>

            </div>

            {/* Tabela de Posições */}
            <div className="bg-slate-800 border border-slate-700 rounded-xl overflow-hidden shadow-lg">
                <div className="p-5 border-b border-slate-700 flex justify-between items-center bg-slate-800/50">
                    <h2 className="text-lg font-bold text-white">Posições Ativas na Alpaca</h2>
                </div>
                <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse">
                        <thead className="bg-slate-900/80 text-slate-400 text-xs uppercase tracking-wider">
                            <tr>
                                <th className="px-6 py-4 font-semibold">Ativo</th>
                                <th className="px-6 py-4 font-semibold">Quantidade</th>
                                <th className="px-6 py-4 font-semibold">Preço Médio</th>
                                <th className="px-6 py-4 font-semibold">Preço Atual</th>
                                <th className="px-6 py-4 font-semibold text-right">P&L ($)</th>
                            </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-700/50">
                            {positions.length === 0 ? (
                                <tr>
                                    <td colSpan="5" className="px-6 py-12 text-center text-slate-500 font-medium">
                                        O motor quantitativo não identificou entradas seguras. Aguardando sinal do super-ensemble.
                                    </td>
                                </tr>
                            ) : (
                                positions.map((pos) => (
                                    <tr key={pos.symbol} className="hover:bg-slate-700/30 transition-colors">
                                        <td className="px-6 py-4 font-bold text-white flex items-center gap-2">
                                            <div className="w-2 h-2 rounded-full bg-blue-500"></div>
                                            {pos.symbol}
                                        </td>
                                        <td className="px-6 py-4 text-slate-300 font-medium">{pos.qty}</td>
                                        <td className="px-6 py-4 text-slate-300 font-mono">${pos.entry_price.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
                                        <td className="px-6 py-4 text-slate-300 font-mono">${pos.current_price.toLocaleString('en-US', { minimumFractionDigits: 2 })}</td>
                                        <td className={`px-6 py-4 text-right font-bold font-mono ${pos.unrealized_pl >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                                            {pos.unrealized_pl >= 0 ? '+' : ''}${pos.unrealized_pl.toFixed(2)}
                                        </td>
                                    </tr>
                                ))
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
}