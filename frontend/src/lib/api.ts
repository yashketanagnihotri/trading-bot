const API_BASE_URL = 'http://localhost:8000/api';

export const api = {
    async login(accessToken: string) {
        const response = await fetch(`${API_BASE_URL}/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ access_token: accessToken }),
        });
        if (!response.ok) throw new Error('Login failed');
        return response.json();
    },

    async getStatus() {
        const response = await fetch(`${API_BASE_URL}/status`);
        return response.json();
    },

    async getPositions() {
        const response = await fetch(`${API_BASE_URL}/positions`);
        return response.json();
    },

    async startTrading() {
        const response = await fetch(`${API_BASE_URL}/start`, { method: 'POST' });
        return response.json();
    },

    async stopTrading() {
        const response = await fetch(`${API_BASE_URL}/stop`, { method: 'POST' });
        return response.json();
    },

    async getNews() {
        const response = await fetch(`${API_BASE_URL}/news`);
        return response.json();
    },
};
