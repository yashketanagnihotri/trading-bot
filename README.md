# Groww FnO Trading Bot

An automated trading bot for Groww's Futures & Options platform, featuring a Multi-Factor Momentum Strategy and real-time dashboard.

## Features

- 🤖 **Automated Trading**: Multi-Factor Momentum Strategy (Supertrend + RSI + ADX)
- 📊 **Real-time Dashboard**: Beautiful Next.js UI with live updates
- 🛡️ **Risk Management**: Low balance alerts and trading pause
- 🔐 **Secure**: API Key/Secret authentication with Groww
- 💎 **Premium UI**: Glassmorphism, gradients, and smooth animations

## Tech Stack

### Backend
- **FastAPI** - High-performance Python web framework
- **Groww API** - Official Groww trading API integration
- **pandas-ta** - Technical analysis indicators

### Frontend
- **Next.js 16** - React framework with Turbopack
- **Tailwind CSS v3** - Utility-first CSS framework
- **TypeScript** - Type-safe JavaScript

## Setup

### Prerequisites
- Python 3.9+
- Node.js 18+
- Groww Trading API subscription

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your Groww API credentials
```

5. Run the backend:
```bash
uvicorn main:app --reload
```

Backend will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

Frontend will be available at `http://localhost:3000`

## Configuration

Update `backend/.env` with your credentials:

```env
GROWW_API_KEY=your_api_key_here
GROWW_API_SECRET=your_secret_here
EMAIL_SENDER=your_email@gmail.com
EMAIL_RECEIVER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
TRADING_MODE=PAPER  # or LIVE
```

## Usage

1. Start both backend and frontend servers
2. Open `http://localhost:3000` in your browser
3. The bot will auto-login using credentials from `.env`
4. Click "START TRADING" to begin automated trading
5. Monitor positions and P&L in real-time

## Strategy

The bot uses a **Multi-Factor Momentum Strategy**:

- **Supertrend**: Identifies trend direction
- **RSI**: Confirms momentum (>50 for bullish, <50 for bearish)
- **ADX**: Validates trend strength (>25)

### Buy Signals
- **Call Option (CE)**: Supertrend Bullish + RSI > 50 + ADX > 25
- **Put Option (PE)**: Supertrend Bearish + RSI < 50 + ADX > 25

## Risk Management

- ✅ **Options Buying Only**: No naked selling
- ✅ **Sell Only Owned Positions**: Prevents unauthorized trades
- ✅ **Low Balance Alerts**: Email notifications when funds are low
- ✅ **Auto Pause**: Trading stops when balance threshold is reached

## Project Structure

```
groww_trading_bot/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── core/
│   │   └── config.py        # Configuration management
│   ├── services/
│   │   ├── groww_client.py  # Groww API wrapper
│   │   ├── strategy_engine.py
│   │   ├── risk_manager.py
│   │   └── bot_manager.py
│   ├── api/
│   │   └── routes.py        # API endpoints
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx     # Main page
│   │   │   └── layout.tsx   # Root layout
│   │   ├── components/
│   │   │   ├── Dashboard.tsx
│   │   │   └── ConnectGroww.tsx
│   │   └── lib/
│   │       └── api.ts       # API client
│   └── package.json
└── README.md
```

## API Endpoints

- `GET /api/status` - Get bot status and balance
- `GET /api/positions` - Get active positions
- `POST /api/start` - Start trading
- `POST /api/stop` - Stop trading
- `POST /api/login` - Manual login (optional)

## Screenshots

![Dashboard](docs/dashboard.png)

## License

MIT

## Disclaimer

⚠️ **Trading involves risk**. This bot is for educational purposes. Use at your own risk. Always test in paper trading mode before going live.

## Support

For issues or questions, please open an issue on GitHub.
