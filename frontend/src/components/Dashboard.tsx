'use client';
import { useEffect, useState } from 'react';
import { api } from '@/lib/api';

export default function Dashboard() {
    const [status, setStatus] = useState<any>(null);
    const [positions, setPositions] = useState<any[]>([]);
    const [news, setNews] = useState<any>(null);
    const [isStarting, setIsStarting] = useState(false);

    useEffect(() => {
        fetchData();
        const interval = setInterval(fetchData, 3000);
        return () => clearInterval(interval);
    }, []);

    useEffect(() => {
        fetchNews();
        const newsInterval = setInterval(fetchNews, 900000); // 15 minutes
        return () => clearInterval(newsInterval);
    }, []);

    const fetchData = async () => {
        try {
            const [statusData, positionsData] = await Promise.all([
                api.getStatus(),
                api.getPositions()
            ]);
            setStatus(statusData);
            setPositions(positionsData);
        } catch (error) {
            console.error('Error fetching data:', error);
        }
    };

    const fetchNews = async () => {
        try {
            const newsData = await api.getNews();
            setNews(newsData);
        } catch (error) {
            console.error('Error fetching news:', error);
        }
    };

    const handleStartStop = async () => {
        setIsStarting(true);
        try {
            if (status?.is_running) {
                await api.stopTrading();
            } else {
                const result = await api.startTrading();
                // Check if there's an error
                if (result.status === 'error') {
                    alert(`❌ ${result.message}`);
                }
            }
            await fetchData();
        } catch (error) {
            console.error('Error toggling trading:', error);
            alert('Failed to start/stop trading. Please check console for details.');
        } finally {
            setIsStarting(false);
        }
    };

    const isRunning = status?.is_running || false;
    const balance = status?.balance || 0;

    return (
        <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
            {/* Animated background gradient orbs */}
            <div className="fixed inset-0 overflow-hidden pointer-events-none">
                <div className="absolute -top-40 -right-40 w-80 h-80 bg-purple-500/20 rounded-full blur-3xl animate-pulse"></div>
                <div className="absolute top-1/2 -left-40 w-96 h-96 bg-blue-500/20 rounded-full blur-3xl animate-pulse delay-1000"></div>
                <div className="absolute -bottom-40 right-1/3 w-80 h-80 bg-emerald-500/20 rounded-full blur-3xl animate-pulse delay-2000"></div>
            </div>

            <div className="relative z-10 max-w-7xl mx-auto px-6 py-8">
                {/* Header */}
                <div className="mb-8">
                    <div className="flex items-center justify-between">
                        <div>
                            <h1 className="text-5xl font-bold bg-gradient-to-r from-white via-purple-200 to-blue-200 bg-clip-text text-transparent mb-2">
                                Groww Trading Bot
                            </h1>
                            <p className="text-slate-400 text-sm">Multi-Factor Momentum Strategy • Options Trading</p>
                        </div>
                        <button
                            onClick={handleStartStop}
                            disabled={isStarting}
                            className={`
                                relative px-8 py-4 rounded-2xl font-semibold text-white
                                transition-all duration-300 transform hover:scale-105
                                disabled:opacity-50 disabled:cursor-not-allowed
                                ${isRunning
                                    ? 'bg-gradient-to-r from-red-500 to-rose-600 hover:from-red-600 hover:to-rose-700 shadow-lg shadow-red-500/50'
                                    : 'bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 shadow-lg shadow-emerald-500/50'
                                }
                            `}
                        >
                            <span className="relative z-10 flex items-center gap-2">
                                {isRunning ? (
                                    <>
                                        <span className="w-2 h-2 bg-white rounded-full animate-pulse"></span>
                                        STOP TRADING
                                    </>
                                ) : (
                                    <>
                                        <span className="w-2 h-2 bg-white rounded-full"></span>
                                        START TRADING
                                    </>
                                )}
                            </span>
                        </button>
                    </div>
                </div>

                {/* Stats Cards */}
                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
                    {/* Balance Card */}
                    <div className="group relative bg-gradient-to-br from-slate-800/50 to-slate-900/50 backdrop-blur-xl rounded-3xl p-6 border border-slate-700/50 hover:border-purple-500/50 transition-all duration-300 hover:shadow-2xl hover:shadow-purple-500/20">
                        <div className="absolute inset-0 bg-gradient-to-br from-purple-500/10 to-transparent rounded-3xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                        <div className="relative z-10">
                            <div className="flex items-center justify-between mb-4">
                                <p className="text-slate-400 text-sm font-medium">Account Balance</p>
                                <div className="w-10 h-10 bg-gradient-to-br from-purple-500 to-purple-600 rounded-xl flex items-center justify-center">
                                    <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                                    </svg>
                                </div>
                            </div>
                            <p className="text-4xl font-bold text-white mb-1">₹{balance.toFixed(2)}</p>
                            <p className="text-emerald-400 text-sm font-medium">Available Funds</p>
                        </div>
                    </div>

                    {/* Status Card */}
                    <div className="group relative bg-gradient-to-br from-slate-800/50 to-slate-900/50 backdrop-blur-xl rounded-3xl p-6 border border-slate-700/50 hover:border-blue-500/50 transition-all duration-300 hover:shadow-2xl hover:shadow-blue-500/20">
                        <div className="absolute inset-0 bg-gradient-to-br from-blue-500/10 to-transparent rounded-3xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                        <div className="relative z-10">
                            <div className="flex items-center justify-between mb-4">
                                <p className="text-slate-400 text-sm font-medium">Bot Status</p>
                                <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${isRunning ? 'bg-gradient-to-br from-emerald-500 to-emerald-600' : 'bg-gradient-to-br from-slate-600 to-slate-700'}`}>
                                    <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                                    </svg>
                                </div>
                            </div>
                            <p className="text-4xl font-bold text-white mb-1">{status?.status || 'LOADING'}</p>
                            <div className="flex items-center gap-2">
                                <span className={`w-2 h-2 rounded-full ${isRunning ? 'bg-emerald-400 animate-pulse' : 'bg-slate-500'}`}></span>
                                <p className={`text-sm font-medium ${isRunning ? 'text-emerald-400' : 'text-slate-400'}`}>
                                    {isRunning ? 'Active' : 'Inactive'}
                                </p>
                            </div>
                        </div>
                    </div>

                    {/* Strategy Card */}
                    <div className="group relative bg-gradient-to-br from-slate-800/50 to-slate-900/50 backdrop-blur-xl rounded-3xl p-6 border border-slate-700/50 hover:border-emerald-500/50 transition-all duration-300 hover:shadow-2xl hover:shadow-emerald-500/20">
                        <div className="absolute inset-0 bg-gradient-to-br from-emerald-500/10 to-transparent rounded-3xl opacity-0 group-hover:opacity-100 transition-opacity duration-300"></div>
                        <div className="relative z-10">
                            <div className="flex items-center justify-between mb-4">
                                <p className="text-slate-400 text-sm font-medium">Strategy Mode</p>
                                <div className="w-10 h-10 bg-gradient-to-br from-emerald-500 to-emerald-600 rounded-xl flex items-center justify-center">
                                    <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
                                    </svg>
                                </div>
                            </div>
                            <p className="text-2xl font-bold text-white mb-1">Momentum</p>
                            <p className="text-slate-400 text-sm">RSI+ADX</p>
                        </div>
                    </div>
                </div>

                {/* Positions Table */}
                <div className="relative bg-gradient-to-br from-slate-800/50 to-slate-900/50 backdrop-blur-xl rounded-3xl border border-slate-700/50 overflow-hidden">
                    <div className="p-6 border-b border-slate-700/50">
                        <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                            <span className="w-1 h-8 bg-gradient-to-b from-purple-500 to-blue-500 rounded-full"></span>
                            Open Positions
                        </h2>
                    </div>
                    <div className="overflow-x-auto">
                        <table className="w-full">
                            <thead>
                                <tr className="border-b border-slate-700/50">
                                    <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Symbol</th>
                                    <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Qty</th>
                                    <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">Avg Price</th>
                                    <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">LTP</th>
                                    <th className="px-6 py-4 text-left text-xs font-semibold text-slate-400 uppercase tracking-wider">P&L</th>
                                </tr>
                            </thead>
                            <tbody>
                                {(!Array.isArray(positions) || positions.length === 0) ? (
                                    <tr>
                                        <td colSpan={5} className="px-6 py-16 text-center">
                                            <div className="flex flex-col items-center gap-4">
                                                <div className="w-16 h-16 bg-gradient-to-br from-slate-700 to-slate-800 rounded-2xl flex items-center justify-center">
                                                    <svg className="w-8 h-8 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 13V6a2 2 0 00-2-2H6a2 2 0 00-2 2v7m16 0v5a2 2 0 01-2 2H6a2 2 0 01-2-2v-5m16 0h-2.586a1 1 0 00-.707.293l-2.414 2.414a1 1 0 01-.707.293h-3.172a1 1 0 01-.707-.293l-2.414-2.414A1 1 0 006.586 13H4" />
                                                    </svg>
                                                </div>
                                                <p className="text-slate-500 font-medium">No active positions</p>
                                            </div>
                                        </td>
                                    </tr>
                                ) : (
                                    positions.map((pos: any, idx: number) => (
                                        <tr key={idx} className="border-b border-slate-700/30 hover:bg-slate-800/30 transition-colors">
                                            <td className="px-6 py-4">
                                                <span className="font-semibold text-white">{pos.symbol}</span>
                                            </td>
                                            <td className="px-6 py-4 text-slate-300">{pos.quantity}</td>
                                            <td className="px-6 py-4 text-slate-300">₹{pos.avg_price}</td>
                                            <td className="px-6 py-4 text-slate-300">₹{pos.ltp}</td>
                                            <td className="px-6 py-4">
                                                <span className={`font-semibold ${pos.pnl >= 0 ? 'text-emerald-400' : 'text-red-400'}`}>
                                                    {pos.pnl >= 0 ? '+' : ''}₹{pos.pnl}
                                                </span>
                                            </td>
                                        </tr>
                                    ))
                                )}
                            </tbody>
                        </table>
                    </div>
                </div>

                {/* News Panel - Always Visible */}
                <div className="relative bg-gradient-to-br from-slate-800/50 to-slate-900/50 backdrop-blur-xl rounded-3xl border border-slate-700/50 overflow-hidden mt-8">
                    <div className="p-6 border-b border-slate-700/50">
                        <div className="flex items-center justify-between">
                            <h2 className="text-2xl font-bold text-white flex items-center gap-3">
                                <span className="w-1 h-8 bg-gradient-to-b from-blue-500 to-purple-500 rounded-full"></span>
                                Market News & Sentiment
                            </h2>
                            {news?.trading_paused && (
                                <div className="flex items-center gap-2 px-4 py-2 bg-red-500/20 border border-red-500/50 rounded-xl">
                                    <span className="w-2 h-2 bg-red-500 rounded-full animate-pulse"></span>
                                    <span className="text-red-400 text-sm font-semibold">Trading Paused</span>
                                </div>
                            )}
                        </div>
                        {news?.pause_reason && (
                            <p className="text-amber-400 text-sm mt-2">⚠️ {news.pause_reason}</p>
                        )}
                    </div>
                    <div className="p-6 space-y-3 max-h-96 overflow-y-auto">
                        {!news || !news.latest_news || news.latest_news.length === 0 ? (
                            <div className="flex flex-col items-center gap-4 py-12">
                                <div className="w-16 h-16 bg-gradient-to-br from-slate-700 to-slate-800 rounded-2xl flex items-center justify-center">
                                    <svg className="w-8 h-8 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 20H5a2 2 0 01-2-2V6a2 2 0 012-2h10a2 2 0 012 2v1m2 13a2 2 0 01-2-2V7m2 13a2 2 0 002-2V9a2 2 0 00-2-2h-2m-4-3H9M7 16h6M7 8h6v4H7V8z" />
                                    </svg>
                                </div>
                                <p className="text-slate-500 font-medium">Loading news...</p>
                            </div>
                        ) : (
                            news.latest_news.slice(0, 10).map((item: any, idx: number) => (
                                <div
                                    key={idx}
                                    className={`
                                        p-4 rounded-xl border transition-all duration-200 hover:scale-[1.02]
                                        ${item.sentiment === 'positive' ? 'bg-emerald-500/10 border-emerald-500/30' :
                                            item.sentiment === 'negative' ? 'bg-red-500/10 border-red-500/30' :
                                                'bg-slate-700/30 border-slate-600/30'}
                                    `}
                                >
                                    <div className="flex items-start justify-between gap-4">
                                        <div className="flex-1">
                                            <div className="flex items-center gap-2 mb-2">
                                                <span className={`
                                                    px-2 py-1 rounded-lg text-xs font-semibold
                                                    ${item.impact === 'HIGH' ? 'bg-red-500/20 text-red-400' :
                                                        item.impact === 'MEDIUM' ? 'bg-amber-500/20 text-amber-400' :
                                                            'bg-slate-500/20 text-slate-400'}
                                                `}>
                                                    {item.impact}
                                                </span>
                                                <span className="text-slate-500 text-xs">{item.source}</span>
                                            </div>
                                            <p className="text-white text-sm font-medium leading-relaxed">
                                                {item.headline}
                                            </p>
                                        </div>
                                        <div className={`
                                            w-3 h-3 rounded-full flex-shrink-0 mt-1
                                            ${item.sentiment === 'positive' ? 'bg-emerald-400' :
                                                item.sentiment === 'negative' ? 'bg-red-400' :
                                                    'bg-slate-400'}
                                        `}></div>
                                    </div>
                                </div>
                            ))
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
