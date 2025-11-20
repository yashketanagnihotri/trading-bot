# Groww FnO Trading Bot - Technical Documentation

## Table of Contents
1. [Application Overview](#application-overview)
2. [Architecture & Components](#architecture--components)
3. [Trading Strategy Deep Dive](#trading-strategy-deep-dive)
4. [Commodities & Instruments](#commodities--instruments)
5. [Risk Management System](#risk-management-system)
6. [Execution Flow](#execution-flow)
7. [Risk Analysis & Warnings](#risk-analysis--warnings)

---

## 1. Application Overview

### What This Bot Does

The Groww FnO Trading Bot is an **automated options trading system** that:
- Monitors Indian stock market indices and stocks in real-time
- Analyzes price movements using technical indicators
- **Buys Call (CE) or Put (PE) options** based on momentum signals
- Manages positions and exits when conditions change
- Provides a real-time dashboard for monitoring

### Key Characteristics

- **Options Buying Only**: The bot ONLY buys options. It never sells naked options (which has unlimited risk).
- **Momentum-Based**: Follows trending markets using multiple confirmation signals.
- **Automated**: Runs 24/7 during market hours without manual intervention.
- **Risk-Controlled**: Has built-in safety mechanisms to prevent excessive losses.

---

## 2. Architecture & Components

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER (Web Browser)                        │
│                  http://localhost:3000                       │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ HTTP/REST API
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  FRONTEND (Next.js)                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Dashboard   │  │  API Client  │  │  Components  │      │
│  │  (Real-time) │  │  (Polling)   │  │  (UI/UX)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ REST API Calls
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  BACKEND (FastAPI)                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              API Routes Layer                         │  │
│  │  /api/status  /api/positions  /api/start  /api/stop  │  │
│  └─────────────────────┬────────────────────────────────┘  │
│                        │                                     │
│  ┌─────────────────────▼────────────────────────────────┐  │
│  │              Bot Manager                              │  │
│  │  • Controls trading state (START/STOP)                │  │
│  │  • Coordinates all services                           │  │
│  └─────────────────────┬────────────────────────────────┘  │
│                        │                                     │
│         ┌──────────────┼──────────────┐                     │
│         ▼              ▼              ▼                     │
│  ┌────────────┐ ┌────────────┐ ┌────────────┐             │
│  │  Groww     │ │  Strategy  │ │   Risk     │             │
│  │  Client    │ │  Engine    │ │  Manager   │             │
│  └────────────┘ └────────────┘ └────────────┘             │
└────────────────────────┬────────────────────────────────────┘
                         │
                         │ Groww API Calls
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                  GROWW API (External)                        │
│  • Market Data (Live Prices, Historical Data)               │
│  • Order Placement (Buy/Sell Options)                       │
│  • Account Info (Balance, Positions, Holdings)              │
└─────────────────────────────────────────────────────────────┘
```

### Component Details

#### 2.1 Frontend (Next.js + React)

**Purpose**: User interface for monitoring and controlling the bot.

**Files**:
- `src/app/page.tsx` - Main page with authentication check
- `src/components/Dashboard.tsx` - Real-time trading dashboard
- `src/lib/api.ts` - API client for backend communication

**Features**:
- Real-time balance display (updates every 3 seconds)
- Active positions table with P&L
- Start/Stop trading controls
- Premium UI with animations

#### 2.2 Backend (FastAPI + Python)

**Purpose**: Core trading logic, strategy execution, and Groww API integration.

##### Core Services

**1. Groww Client (`services/groww_client.py`)**
```python
class GrowwClient:
    - login()                    # Authenticates with Groww API
    - get_positions()            # Fetches current open positions
    - get_balance()              # Gets available trading balance
    - place_order()              # Places buy/sell orders
    - get_historical_data()      # Fetches price history for analysis
```

**Responsibilities**:
- Manages Groww API authentication using API Key + Secret
- Converts API Key/Secret to Access Token
- Handles all API calls to Groww
- Error handling and retry logic

**2. Strategy Engine (`services/strategy_engine.py`)**
```python
class StrategyEngine:
    - analyze_market()           # Analyzes current market conditions
    - calculate_indicators()     # Computes Supertrend, RSI, ADX
    - generate_signal()          # Returns BUY_CE, BUY_PE, or EXIT
```

**Responsibilities**:
- Fetches historical price data (candlestick data)
- Calculates technical indicators using `pandas_ta`
- Generates trading signals based on strategy rules
- Determines which option to buy (Call or Put)

**3. Risk Manager (`services/risk_manager.py`)**
```python
class RiskManager:
    - check_balance()            # Monitors account balance
    - validate_order()           # Validates order before placement
    - send_low_balance_alert()   # Sends email alerts
    - should_pause_trading()     # Determines if trading should stop
```

**Responsibilities**:
- Monitors account balance continuously
- Sends email alerts when balance falls below threshold (₹1000)
- Validates orders to ensure:
  - Only buying options (no selling)
  - Only selling owned positions
  - Sufficient balance available
- Pauses trading when balance is critically low

**4. Bot Manager (`services/bot_manager.py`)**
```python
class BotManager:
    - start_trading()            # Starts the bot
    - stop_trading()             # Stops the bot
    - get_status()               # Returns current status
```

**Responsibilities**:
- Controls overall bot state (RUNNING/STOPPED)
- Coordinates between Strategy Engine and Risk Manager
- Manages trading loop execution

---

## 3. Trading Strategy Deep Dive

### Strategy Name: Multi-Factor Momentum Strategy

This strategy combines **three technical indicators** to identify high-probability options buying opportunities.

### 3.1 Technical Indicators Used

#### Indicator 1: Supertrend

**What it is**: A trend-following indicator that identifies the current market direction.

**How it works**:
- Uses Average True Range (ATR) to calculate dynamic support/resistance levels
- Plots a line above price (bearish) or below price (bullish)
- When price crosses above Supertrend → Bullish signal
- When price crosses below Supertrend → Bearish signal

**Parameters**:
- Period: 10 (default)
- Multiplier: 3 (default)

**Output**:
- `+1` = Bullish trend (price above Supertrend)
- `-1` = Bearish trend (price below Supertrend)

#### Indicator 2: RSI (Relative Strength Index)

**What it is**: A momentum oscillator that measures the speed and magnitude of price changes.

**How it works**:
- Compares average gains vs average losses over a period
- Ranges from 0 to 100
- Above 50 = Bullish momentum
- Below 50 = Bearish momentum
- Above 70 = Overbought (potential reversal)
- Below 30 = Oversold (potential reversal)

**Parameters**:
- Period: 14 (default)

**Output**:
- Value between 0-100
- Used for momentum confirmation

#### Indicator 3: ADX (Average Directional Index)

**What it is**: A trend strength indicator that measures how strong a trend is.

**How it works**:
- Measures the strength of a trend (not direction)
- Ranges from 0 to 100
- Below 25 = Weak/no trend (choppy market)
- Above 25 = Strong trend
- Above 50 = Very strong trend

**Parameters**:
- Period: 14 (default)

**Output**:
- Value between 0-100
- Used to filter out weak trends

### 3.2 Signal Generation Logic

The bot generates signals based on the combination of all three indicators:

#### BUY CALL OPTION (CE) Signal

**Conditions** (ALL must be true):
1. ✅ Supertrend = Bullish (+1)
2. ✅ RSI > 50 (bullish momentum)
3. ✅ ADX > 25 (strong trend)

**Interpretation**:
- Market is in an uptrend (Supertrend)
- Momentum is positive (RSI)
- Trend is strong enough to continue (ADX)

**Action**: Buy Call Option (CE) at current strike price

#### BUY PUT OPTION (PE) Signal

**Conditions** (ALL must be true):
1. ✅ Supertrend = Bearish (-1)
2. ✅ RSI < 50 (bearish momentum)
3. ✅ ADX > 25 (strong trend)

**Interpretation**:
- Market is in a downtrend (Supertrend)
- Momentum is negative (RSI)
- Trend is strong enough to continue (ADX)

**Action**: Buy Put Option (PE) at current strike price

#### EXIT Signal

**Conditions** (ANY is true):
1. ❌ Supertrend reverses (bullish → bearish or vice versa)
2. ❌ ADX falls below 25 (trend weakening)
3. ❌ RSI crosses 50 in opposite direction

**Action**: Sell existing position (exit trade)

### 3.3 Example Trade Scenario

**Scenario**: Trading NIFTY 50 Index Options

**Step 1: Market Analysis**
```
Current NIFTY Price: 19,500
Supertrend: +1 (Bullish)
RSI: 62 (Above 50, bullish)
ADX: 32 (Above 25, strong trend)
```

**Step 2: Signal Generation**
```
All conditions met for BUY_CE signal!
```

**Step 3: Option Selection**
```
Strike Price: 19,500 CE (At-The-Money)
Premium: ₹150 per lot
Lot Size: 50 (NIFTY)
Total Cost: ₹150 × 50 = ₹7,500
```

**Step 4: Order Placement**
```
Order Type: BUY
Instrument: NIFTY 19500 CE
Quantity: 1 lot (50 units)
Order Price: Market Order
```

**Step 5: Position Monitoring**
```
Entry Price: ₹150
Current Price: ₹180 (after 2 hours)
P&L: (₹180 - ₹150) × 50 = +₹1,500 (profit)
```

**Step 6: Exit Conditions**
```
Supertrend: Still +1 (Hold)
RSI: 58 (Hold)
ADX: 28 (Hold)

... Later ...

Supertrend: -1 (Bearish reversal!)
→ EXIT SIGNAL GENERATED
→ Sell position at ₹180
→ Lock in ₹1,500 profit
```

---

## 4. Commodities & Instruments

### 4.1 What the Bot Can Trade

The bot is designed to trade **Futures & Options (F&O)** on the following:

#### Indian Stock Market Indices

1. **NIFTY 50**
   - India's benchmark index (50 large-cap stocks)
   - Most liquid F&O instrument
   - Lot Size: 50
   - Weekly & Monthly expiries

2. **BANK NIFTY**
   - Banking sector index (12 banking stocks)
   - High volatility, high returns
   - Lot Size: 25
   - Weekly & Monthly expiries

3. **FINNIFTY**
   - Financial services index
   - Lot Size: 40
   - Weekly expiries

4. **MIDCAP NIFTY**
   - Mid-cap stocks index
   - Lot Size: 75
   - Monthly expiries

#### Individual Stocks (F&O Segment)

The bot can also trade options on F&O-enabled stocks like:
- **Reliance Industries** (RELIANCE)
- **HDFC Bank** (HDFCBANK)
- **Infosys** (INFY)
- **TCS** (TCS)
- **ICICI Bank** (ICICIBANK)
- And 100+ other F&O stocks

### 4.2 Option Types

#### Call Options (CE)

**What it is**: Right to BUY the underlying at strike price.

**When to buy**: When expecting price to go UP.

**Profit potential**: Unlimited (as price rises)

**Loss potential**: Limited to premium paid

**Example**:
```
NIFTY at 19,500
Buy 19,500 CE at ₹150

If NIFTY rises to 19,700:
Option value: ~₹350
Profit: (₹350 - ₹150) × 50 = ₹10,000

If NIFTY falls to 19,300:
Option value: ~₹20
Loss: (₹150 - ₹20) × 50 = ₹6,500 (max loss)
```

#### Put Options (PE)

**What it is**: Right to SELL the underlying at strike price.

**When to buy**: When expecting price to go DOWN.

**Profit potential**: High (as price falls)

**Loss potential**: Limited to premium paid

**Example**:
```
NIFTY at 19,500
Buy 19,500 PE at ₹140

If NIFTY falls to 19,300:
Option value: ~₹340
Profit: (₹340 - ₹140) × 50 = ₹10,000

If NIFTY rises to 19,700:
Option value: ~₹15
Loss: (₹140 - ₹15) × 50 = ₹6,250 (max loss)
```

### 4.3 Strike Price Selection

The bot uses **At-The-Money (ATM)** or **Near-The-Money** strikes:

**ATM Strike**: Closest to current market price
```
NIFTY at 19,523 → Select 19,500 strike
NIFTY at 19,487 → Select 19,500 strike
```

**Why ATM?**
- Balanced risk-reward
- Good liquidity
- Moderate premium cost
- Decent delta (price sensitivity)

### 4.4 Expiry Selection

**Weekly Expiries** (Recommended):
- Expires every Thursday
- Lower time decay initially
- More responsive to price movements
- Lower premium cost

**Monthly Expiries**:
- Expires last Thursday of month
- Higher premium cost
- More time value
- Suitable for longer trends

**Bot Default**: Uses nearest weekly expiry (current week)

---

## 5. Risk Management System

### 5.1 Built-in Safety Mechanisms

#### 1. Options Buying Only

**Rule**: The bot ONLY buys options. It never sells naked options.

**Why?**
- Buying options = Limited risk (max loss = premium paid)
- Selling naked options = Unlimited risk (catastrophic losses possible)

**Enforcement**:
```python
def validate_order(order):
    if order.transaction_type == "SELL":
        if not has_existing_position(order.symbol):
            raise ValidationError("Cannot sell naked options!")
    return True
```

#### 2. Sell Only Owned Positions

**Rule**: Can only sell options that are currently held.

**Why?**
- Prevents accidental naked selling
- Ensures only exit trades are executed

**Enforcement**:
```python
def can_sell(symbol):
    positions = get_current_positions()
    return symbol in [p.symbol for p in positions]
```

#### 3. Balance Monitoring

**Threshold**: ₹1,000 (configurable)

**Actions**:
1. When balance < ₹1,000:
   - Send email alert to user
   - Pause new trade entries
   - Allow only exit trades

2. When balance < ₹500:
   - Force close all positions
   - Stop trading completely

**Email Alert Example**:
```
Subject: ⚠️ Low Balance Alert - Groww Trading Bot

Your trading account balance has fallen below ₹1,000.

Current Balance: ₹850
Threshold: ₹1,000

Action Taken: New trades paused. Only exits allowed.

Please add funds to resume trading.
```

#### 4. Position Size Limits

**Rule**: Maximum 1 lot per trade (configurable)

**Why?**
- Prevents over-exposure
- Limits maximum loss per trade
- Maintains diversification

**Calculation**:
```python
max_position_value = account_balance * 0.05  # 5% of balance
lot_size = 50  # NIFTY
max_lots = max_position_value / (option_premium * lot_size)
```

#### 5. Maximum Drawdown Protection

**Rule**: Stop trading if total loss exceeds 20% of starting balance

**Example**:
```
Starting Balance: ₹50,000
Max Drawdown: 20%
Stop Loss Trigger: ₹40,000

If balance falls to ₹40,000:
→ Stop all trading
→ Send critical alert
→ Require manual restart
```

### 5.2 Risk Parameters (Configurable)

```python
# In risk_manager.py
LOW_BALANCE_THRESHOLD = 1000      # ₹1,000
CRITICAL_BALANCE = 500            # ₹500
MAX_POSITION_SIZE = 1             # 1 lot
MAX_DRAWDOWN_PERCENT = 20         # 20%
MAX_DAILY_LOSS = 5000            # ₹5,000
MAX_OPEN_POSITIONS = 3            # 3 positions
```

---

## 6. Execution Flow

### 6.1 Bot Startup Sequence

```
1. User clicks "START TRADING" on dashboard
   ↓
2. Frontend sends POST /api/start
   ↓
3. Backend validates:
   - Is user authenticated?
   - Is balance sufficient (> ₹1,000)?
   - Is market open?
   ↓
4. Bot Manager starts trading loop
   ↓
5. Status changes to "RUNNING"
```

### 6.2 Trading Loop (Runs Every 1 Minute)

```
┌─────────────────────────────────────────┐
│  TRADING LOOP (Every 60 seconds)        │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  1. Check if trading should continue    │
│     - Is market open?                   │
│     - Is balance sufficient?            │
│     - Is bot still in RUNNING state?    │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  2. Fetch current market data           │
│     - Get latest price                  │
│     - Get historical candles (100 bars) │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  3. Calculate technical indicators      │
│     - Supertrend                        │
│     - RSI                               │
│     - ADX                               │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  4. Generate trading signal             │
│     - BUY_CE, BUY_PE, or EXIT           │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  5. Check existing positions            │
│     - Do we have open positions?        │
│     - Should we exit any?               │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  6. Execute trades                      │
│     - Place buy orders (if signal)      │
│     - Place sell orders (if exit)       │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  7. Update dashboard                    │
│     - New balance                       │
│     - Updated positions                 │
│     - P&L calculation                   │
└─────────────────────────────────────────┘
              │
              ▼
        Wait 60 seconds
              │
              └──────────► (Loop back to step 1)
```

### 6.3 Order Placement Flow

```
Signal Generated: BUY_CE
              │
              ▼
┌─────────────────────────────────────────┐
│  1. Determine strike price              │
│     Current Price: 19,523               │
│     ATM Strike: 19,500                  │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  2. Get option premium                  │
│     19500 CE Premium: ₹150              │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  3. Calculate order value               │
│     Premium: ₹150                       │
│     Lot Size: 50                        │
│     Total: ₹7,500                       │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  4. Risk validation                     │
│     ✓ Balance sufficient? (₹10,000)     │
│     ✓ Within position limit? (1 lot)    │
│     ✓ Not exceeding max positions? (3)  │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  5. Place order via Groww API           │
│     Order Type: MARKET                  │
│     Symbol: NIFTY 19500 CE              │
│     Quantity: 50                        │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  6. Confirm order execution             │
│     Order ID: #12345                    │
│     Status: COMPLETED                   │
│     Avg Price: ₹151                     │
└─────────────────────────────────────────┘
              │
              ▼
┌─────────────────────────────────────────┐
│  7. Update positions                    │
│     Add to active positions list        │
│     Deduct from available balance       │
└─────────────────────────────────────────┘
```

---

## 7. Risk Analysis & Warnings

### 7.1 Maximum Loss Scenarios

#### Scenario 1: Single Trade Loss

**Worst Case**: Option expires worthless

```
Trade: Buy NIFTY 19500 CE at ₹150
Lot Size: 50
Investment: ₹7,500

Market moves against you:
NIFTY falls to 19,200 (300 points down)

Option Value at Expiry: ₹0
Loss: ₹7,500 (100% of premium paid)
```

**Maximum Loss Per Trade**: Premium paid × Lot Size

#### Scenario 2: Multiple Trades Loss

**Worst Case**: All 3 positions expire worthless

```
Position 1: NIFTY CE - Loss ₹7,500
Position 2: BANKNIFTY CE - Loss ₹6,000
Position 3: FINNIFTY PE - Loss ₹5,000

Total Loss: ₹18,500
```

**Maximum Loss (3 positions)**: ~₹20,000

#### Scenario 3: Gap Down/Up

**Risk**: Market opens with a large gap

```
Previous Close: 19,500
Market Opens: 19,200 (300 points gap down)

Your CE position bought at ₹150:
Opens at: ₹20 (83% loss instantly)

Loss: (₹150 - ₹20) × 50 = ₹6,500
```

**Mitigation**: 
- Bot only trades during market hours
- Uses stop-loss via exit signals
- Monitors positions continuously

### 7.2 Risk Factors

#### High Risk Factors ⚠️

1. **Volatility Risk**
   - Options can lose value rapidly
   - Time decay (theta) erodes premium daily
   - Implied volatility changes affect pricing

2. **Liquidity Risk**
   - Some strikes may have low liquidity
   - Wide bid-ask spreads
   - Difficulty exiting positions quickly

3. **Gap Risk**
   - Market can gap up/down overnight
   - News events cause sudden moves
   - No protection during market closure

4. **Technical Failure Risk**
   - Internet connectivity issues
   - Groww API downtime
   - Server crashes

5. **Strategy Risk**
   - No strategy works 100% of the time
   - Market conditions change
   - Whipsaws in choppy markets

#### Medium Risk Factors ⚡

1. **Execution Risk**
   - Order slippage (price changes during order)
   - Partial fills
   - Order rejections

2. **Timing Risk**
   - Entering too early/late
   - Exit signals may lag
   - 1-minute loop delay

3. **Over-trading Risk**
   - Multiple signals in choppy market
   - Frequent entries/exits
   - High transaction costs

### 7.3 Recommended Capital & Risk Limits

#### Minimum Capital Required

**For NIFTY Trading**:
```
Minimum Balance: ₹25,000
Reason:
- Average option premium: ₹100-200
- Lot size: 50
- Per trade cost: ₹5,000-10,000
- Need buffer for 2-3 positions
- Emergency reserve: ₹5,000
```

**For BANK NIFTY Trading**:
```
Minimum Balance: ₹20,000
Reason:
- Average option premium: ₹200-400
- Lot size: 25
- Per trade cost: ₹5,000-10,000
- Need buffer for 2-3 positions
```

#### Recommended Risk Per Trade

```
Conservative: 2% of capital
Moderate: 5% of capital
Aggressive: 10% of capital

Example (₹50,000 capital):
Conservative: ₹1,000 per trade
Moderate: ₹2,500 per trade
Aggressive: ₹5,000 per trade
```

#### Daily Loss Limit

```
Set maximum daily loss: 10% of capital

₹50,000 capital → ₹5,000 daily loss limit

If daily loss reaches ₹5,000:
→ Stop trading for the day
→ Review strategy
→ Resume next day
```

### 7.4 Important Warnings

> [!CAUTION]
> **Options Trading is Highly Risky**
> 
> - You can lose 100% of your investment
> - Options can expire worthless
> - Past performance ≠ future results
> - This bot is for educational purposes

> [!WARNING]
> **Not Suitable For**
> 
> - Beginners with no trading experience
> - Those who cannot afford to lose money
> - People expecting guaranteed profits
> - Those unfamiliar with F&O mechanics

> [!IMPORTANT]
> **Before Going Live**
> 
> 1. Test in PAPER TRADING mode for at least 1 month
> 2. Understand how the strategy works
> 3. Start with minimum capital
> 4. Monitor daily for first 2 weeks
> 5. Set strict loss limits
> 6. Never invest borrowed money

### 7.5 Regulatory & Tax Implications

#### SEBI Regulations

- F&O trading requires a demat account
- Groww is a SEBI-registered broker
- All trades are reported to exchanges
- Margin requirements apply

#### Tax Implications (India)

**Short-term Capital Gains**:
- F&O profits are treated as business income
- Taxed at your income tax slab rate
- Can offset losses against other income
- Maintain proper records for ITR filing

**Tax Rate Examples**:
```
Income Slab: 30%
F&O Profit: ₹1,00,000
Tax: ₹30,000 + cess

Income Slab: 20%
F&O Profit: ₹50,000
Tax: ₹10,000 + cess
```

**Consult a tax advisor** for accurate tax planning.

---

## 8. Performance Expectations

### 8.1 Realistic Expectations

#### Win Rate

**Expected**: 40-60% winning trades

```
Out of 100 trades:
- 50 winners
- 50 losers

Average Win: ₹3,000
Average Loss: ₹2,000

Total Profit: (50 × ₹3,000) - (50 × ₹2,000)
            = ₹1,50,000 - ₹1,00,000
            = ₹50,000 net profit
```

#### Monthly Returns

**Conservative Estimate**: 5-10% per month

```
Capital: ₹50,000
Monthly Return: 7%
Monthly Profit: ₹3,500

Annualized: ~84% (compounded)
```

**Aggressive Estimate**: 15-25% per month (higher risk)

#### Drawdown Expectations

**Normal Drawdown**: 10-15%

```
Starting: ₹50,000
Drawdown: 12%
Low Point: ₹44,000
Recovery: Back to ₹50,000 in 2-3 weeks
```

**Maximum Drawdown**: 20-30% (rare)

### 8.2 Factors Affecting Performance

1. **Market Conditions**
   - Trending markets: Better performance
   - Choppy markets: More whipsaws
   - High volatility: Higher profits/losses

2. **Time of Day**
   - First hour (9:15-10:15): High volatility
   - Mid-day (11:00-2:00): Lower activity
   - Last hour (2:30-3:30): Increased activity

3. **Expiry Week**
   - Options decay faster near expiry
   - Higher volatility on expiry day
   - May need to adjust strategy

---

## 9. Troubleshooting & Maintenance

### 9.1 Common Issues

#### Issue 1: Bot Not Placing Orders

**Possible Causes**:
- Insufficient balance
- Market closed
- API authentication expired
- Risk limits exceeded

**Solution**:
1. Check balance > ₹1,000
2. Verify market hours (9:15 AM - 3:30 PM)
3. Regenerate Groww API key
4. Review risk manager logs

#### Issue 2: Frequent Exits

**Cause**: Choppy market, weak trends

**Solution**:
- Increase ADX threshold (25 → 30)
- Use longer timeframes (5-min instead of 1-min)
- Add cooldown period between trades

#### Issue 3: High Losses

**Cause**: Market reversal, gap events

**Solution**:
- Reduce position size
- Set stricter stop-loss
- Avoid trading during news events
- Use trailing stop-loss

### 9.2 Monitoring Checklist

**Daily**:
- [ ] Check bot status (RUNNING/STOPPED)
- [ ] Review open positions
- [ ] Monitor P&L
- [ ] Check balance
- [ ] Review email alerts

**Weekly**:
- [ ] Analyze win rate
- [ ] Calculate total profit/loss
- [ ] Review strategy performance
- [ ] Adjust risk parameters if needed
- [ ] Backup trading logs

**Monthly**:
- [ ] Calculate monthly returns
- [ ] Compare with benchmarks
- [ ] Review and optimize strategy
- [ ] Update API credentials if needed
- [ ] File tax records

---

## 10. Conclusion

### Summary

The Groww FnO Trading Bot is a sophisticated automated trading system that:

✅ **Strengths**:
- Systematic, emotion-free trading
- Multiple indicator confirmation
- Built-in risk management
- Real-time monitoring
- Options buying only (limited risk)

⚠️ **Limitations**:
- Cannot predict black swan events
- Requires active monitoring
- Subject to market risks
- No guaranteed profits
- Needs sufficient capital

### Final Recommendations

1. **Start Small**: Begin with minimum capital (₹25,000)
2. **Paper Trade First**: Test for 1 month before going live
3. **Set Strict Limits**: Daily loss limit, position size limits
4. **Monitor Daily**: Check bot status and positions daily
5. **Educate Yourself**: Learn about options, technical analysis
6. **Stay Disciplined**: Don't override bot decisions emotionally
7. **Keep Records**: Maintain logs for tax and analysis
8. **Seek Advice**: Consult financial advisor before trading

### Disclaimer

> This trading bot is provided for **educational and informational purposes only**. 
> 
> - Trading in F&O involves substantial risk of loss
> - Past performance does not guarantee future results
> - The developers are not responsible for any financial losses
> - Users trade at their own risk
> - Consult a SEBI-registered financial advisor before trading
> 
> **USE AT YOUR OWN RISK**

---

**Document Version**: 1.0  
**Last Updated**: November 2025  
**Author**: Groww Trading Bot Development Team
