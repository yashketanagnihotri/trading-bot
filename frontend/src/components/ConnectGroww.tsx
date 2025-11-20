'use client';
import { useState } from 'react';
import { api } from '@/lib/api';

export default function ConnectGroww({ onConnect }: { onConnect: () => void }) {
    const [token, setToken] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleConnect = async () => {
        setLoading(true);
        setError('');
        try {
            await api.login(token);
            onConnect();
        } catch (err) {
            setError('Failed to connect. Please check your access token.');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="flex flex-col items-center justify-center min-h-screen bg-gray-900 text-white">
            <div className="p-8 bg-gray-800 rounded-lg shadow-xl w-96">
                <h1 className="text-2xl font-bold mb-6 text-center text-green-400">Groww Trading Bot</h1>
                <div className="mb-4">
                    <label className="block text-sm font-medium mb-2">Access Token</label>
                    <input
                        type="password"
                        value={token}
                        onChange={(e) => setToken(e.target.value)}
                        className="w-full p-2 rounded bg-gray-700 border border-gray-600 focus:border-green-500 focus:outline-none"
                        placeholder="Enter Groww Access Token"
                    />
                </div>
                {error && <p className="text-red-500 text-sm mb-4">{error}</p>}
                <button
                    onClick={handleConnect}
                    disabled={loading}
                    className="w-full bg-green-600 hover:bg-green-700 text-white font-bold py-2 px-4 rounded transition duration-200"
                >
                    {loading ? 'Connecting...' : 'Connect Groww'}
                </button>
            </div>
        </div>
    );
}
