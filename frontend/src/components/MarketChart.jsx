import React, { useState, useEffect } from 'react';
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { api } from '../services/api';

// Agora o componente recebe o 'symbol' (Ex: "BTC/USD")
export function MarketChart({ symbol }) {
    const [data, setData] = useState([]);

    useEffect(() => {
        async function fetchMarketData() {
            try {
                // Pede para a API apenas os dados desta moeda específica!
                // Como 'symbol' tem barra (BTC/USD), usamos encodeURIComponent para a URL não quebrar
                const safeSymbol = encodeURIComponent(symbol);
                const response = await api.get(`/market-data?instrument=${safeSymbol}&limit=20`);

                const formattedData = response.data.data.reverse().map(item => ({
                    time: new Date(item.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
                    price: item.close,
                }));
                setData(formattedData);
            } catch (error) {
                console.error(`Erro ao buscar dados do gráfico para ${symbol}`, error);
            }
        }

        fetchMarketData();
        const interval = setInterval(fetchMarketData, 15000);
        return () => clearInterval(interval);
    }, [symbol]);

    // Se não tem dados ainda, mostra um loading suave
    if (data.length === 0) {
        return (
            <div className="bg-slate-800 border border-slate-700 rounded-xl p-4 shadow-lg h-[250px] flex items-center justify-center">
                <span className="text-slate-500 animate-pulse">Sincronizando {symbol}...</span>
            </div>
        );
    }

    // Pega o preço atual (último do array) para mostrar no topo do gráfico
    const currentPrice = data[data.length - 1]?.price || 0;

    return (
        <div className="bg-slate-800 border border-slate-700 rounded-xl p-4 shadow-lg flex flex-col hover:border-blue-500/50 transition-colors">
            <div className="flex justify-between items-center mb-4">
                <h2 className="text-sm font-bold text-slate-300">{symbol}</h2>
                <span className="text-lg font-mono font-bold text-white">
                    ${currentPrice.toLocaleString('en-US', { minimumFractionDigits: 2 })}
                </span>
            </div>

            {/* ⚠️ FIX NUCLEAR: min-w-0 na div e height={160} cravado no Recharts */}
            <div className="w-full min-w-0 flex-1">
                <ResponsiveContainer width="100%" height={160}>
                    <AreaChart data={data} margin={{ top: 5, right: 0, left: -20, bottom: 0 }}>
                        <defs>
                            <linearGradient id={`colorPrice-${symbol}`} x1="0" y1="0" x2="0" y2="1">
                                <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.4} />
                                <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
                            </linearGradient>
                        </defs>
                        <YAxis domain={['auto', 'auto']} hide={true} />
                        <Tooltip
                            contentStyle={{ backgroundColor: '#1e293b', borderColor: '#334155', color: '#f8fafc', borderRadius: '8px', fontSize: '12px' }}
                            itemStyle={{ color: '#60a5fa' }}
                            labelStyle={{ color: '#94a3b8', marginBottom: '4px' }}
                        />
                        <Area type="monotone" dataKey="price" stroke="#3b82f6" strokeWidth={2} fillOpacity={1} fill={`url(#colorPrice-${symbol})`} />
                    </AreaChart>
                </ResponsiveContainer>
            </div>
        </div>
    );
}