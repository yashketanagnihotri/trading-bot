'use client';
import { useEffect, useState } from 'react';
import ConnectGroww from '@/components/ConnectGroww';
import Dashboard from '@/components/Dashboard';
import { api } from '@/lib/api';

export default function Home() {
    const [isConnected, setIsConnected] = useState(false);
    const [checkingAuth, setCheckingAuth] = useState(true);

    useEffect(() => {
        checkAuth();
    }, []);

    const checkAuth = async () => {
        try {
            const status = await api.getStatus();
            if (status.is_authenticated) {
                setIsConnected(true);
            }
        } catch (error) {
            console.error("Auth check failed", error);
        } finally {
            setCheckingAuth(false);
        }
    };

    if (checkingAuth) {
        return <div className="min-h-screen bg-gray-900 text-white flex items-center justify-center">Loading...</div>;
    }

    return (
        <main>
            {isConnected ? (
                <Dashboard />
            ) : (
                <ConnectGroww onConnect={() => setIsConnected(true)} />
            )}
        </main>
    );
}
