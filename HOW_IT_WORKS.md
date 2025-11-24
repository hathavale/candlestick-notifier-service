# How the Candlestick Notifier Service Works

## Overview

The Candlestick Notifier Service is an automated stock market analysis and notification system that:
1. Monitors stock symbols at regular intervals
2. Performs technical analysis using candlestick patterns and indicators
3. Sends Telegram notifications when trading signals are detected

## Architecture Components

### 1. **FastAPI Web Application** (main.py)
- REST API server that handles all HTTP requests
- Serves a web UI for managing notifications
- Coordinates between all services
- Manages application lifecycle (startup/shutdown)

### 2. **Web Interface** (app/static/)
- HTML/CSS/JavaScript frontend
- Allows users to:
  - Create/edit/delete notifications
  - Configure analysis parameters
  - Test notifications immediately
  - View live market analysis
  - Monitor notification status

### 3. **Notification Scheduler** (app/services/scheduler.py)
- Uses APScheduler (Advanced Python Scheduler)
- Manages scheduled jobs for each notification
- Supports two schedule types:
  - **Interval**: Run every X minutes (e.g., every 5 minutes)
  - **Cron**: Unix cron expressions (e.g., "*/15 * * * *" for every 15 mins)
- Executes analysis and sends notifications automatically

### 4. **Candlestick Analyzer** (app/services/candlestick_analyzer.py)
- Fetches market data from Alpha Vantage API
- Detects candlestick patterns:
  - Bullish/Bearish Engulfing
  - Hammer
  - Doji
- Calculates technical indicators using the `ta` library:
  - **RSI** (Relative Strength Index): 14-period momentum indicator
  - **MACD** (Moving Average Convergence Divergence): Trend-following indicator
  - **SMA** (Simple Moving Average): 20 & 50-period averages
  - **Bollinger Bands**: Volatility indicator
  - **ATR** (Average True Range): Volatility measure
  - **Volume Analysis**: Compares current volume to average
- Calculates a signal score and determines direction (BULLISH/BEARISH/NEUTRAL)

### 5. **Telegram Service** (app/services/telegram_service.py)
- Sends formatted notifications to Telegram
- Formats analysis results into readable messages with:
  - Signal direction and score
  - Current price
  - Detected patterns
  - Indicator values
  - Status indicators (emojis)

### 6. **PostgreSQL Database** (Neon Cloud)
- Stores notification configurations
- Tracks notification execution history
- Schema includes:
  - Symbol, interval, schedule settings
  - Indicator flags (which indicators to use)
  - Filters (minimum score, directions)
  - Status tracking (last run, errors)

## Application Flow

### Startup Flow

```
1. FastAPI app initializes
2. Database tables are created (if needed)
3. Scheduler starts
4. Active notifications are loaded from database
5. Jobs are scheduled based on notification settings
6. Web UI becomes available at http://localhost:8000
```

### Creating a Notification

```
User → Web UI → API Routes → Database
                         ↓
                    Scheduler → Schedule Job
```

**Steps:**
1. User fills out form with:
   - Name: "AAPL 5-minute monitor"
   - Symbol: AAPL
   - Interval: 5m (5-minute candles)
   - Schedule: Every 5 minutes
   - Chat ID: Telegram chat to receive notifications
   - Indicators: Select which to use (RSI, MACD, etc.)
   - Filters: Minimum score, directions to notify
2. API creates database record
3. Scheduler adds a new job
4. Job executes automatically at specified intervals

### Scheduled Execution Flow

```
⏰ Time Trigger
    ↓
📋 Scheduler: Fetch notification config
    ↓
📊 Analyzer: Fetch market data from Alpha Vantage API
    ↓
🔍 Analyzer: Detect candlestick patterns
    ↓
📈 Analyzer: Calculate technical indicators
    ↓
🎯 Analyzer: Calculate signal score & direction
    ↓
✅ Scheduler: Check filters (direction, score)
    ↓
    ├─ Filters Pass → 📱 Send Telegram notification
    └─ Filters Fail → ⏭️ Skip notification
    ↓
💾 Update database with execution status
```

### Signal Scoring System

The system calculates an overall score based on multiple factors:

**Pattern Signals** (-4 to +4 each):
- Bullish patterns add positive points
- Bearish patterns add negative points

**RSI Signals**:
- RSI > 70: -2 (overbought, bearish)
- RSI < 30: +2 (oversold, bullish)
- RSI > 60: +1 (bullish momentum)
- RSI < 40: -1 (bearish momentum)

**MACD Signals**:
- MACD > Signal: +2 (bullish crossover)
- MACD < Signal: -2 (bearish crossover)

**SMA Signals**:
- SMA(20) > SMA(50): +1 (golden cross territory)
- SMA(20) < SMA(50): -1 (death cross territory)

**Bollinger Bands**:
- Price > Upper Band: -1 (overbought)
- Price < Lower Band: +1 (oversold)

**Volume**:
- Volume > 1.5x Average: +1 (confirms trend)

**Final Direction**:
- Score > 2: **BULLISH** 🟢
- Score < -2: **BEARISH** 🔴
- Otherwise: **NEUTRAL** ⚪

### Filtering

Notifications are only sent if:
1. **Direction Filter**: Result direction is in the allowed list
   - Example: Only notify on BULLISH signals
2. **Minimum Score**: Absolute score meets minimum threshold
   - Example: Only notify if |score| >= 3

This prevents notification spam and focuses on significant signals.

## Manual Operations

### Test Notification
- User clicks "Test Now" button
- Executes notification immediately (bypasses schedule)
- Returns result in real-time

### Toggle Active/Inactive
- Pause notifications without deleting
- Inactive notifications are not scheduled
- Can be reactivated later

### Live Analysis
- Analyze any symbol on-demand
- No notification sent
- View results immediately in UI
- Useful for exploring new symbols

### Update Settings
- Modify any notification parameter
- Scheduler automatically reschedules the job
- Changes take effect on next run

## Data Flow

### Input Data
1. **User Configuration**: Symbol, interval, schedule, indicators, filters
2. **Market Data**: OHLCV (Open, High, Low, Close, Volume) from Alpha Vantage API

### Processing
1. **Pattern Detection**: Analyze candlestick formations
2. **Indicator Calculation**: Compute technical indicators
3. **Score Calculation**: Aggregate signals into overall score
4. **Filter Application**: Check if notification should be sent

### Output
1. **Telegram Message**: Formatted analysis with emojis and structure
2. **Database Update**: Record execution status and timestamp
3. **Web UI**: Real-time status updates

## Example Notification Message

```
🟢 AAPL - BULLISH

📊 Signal Score: 5
💰 Price: $178.45
🕐 Time: 2025-11-23 14:30:00

📈 Patterns Detected:
  • Engulfing: Bullish
  • Hammer: Bullish

📉 Key Indicators:
  • RSI: 42.50 (Neutral)
  • MACD: 0.0234 (Bullish)
  • SMA(20): $175.30
  • SMA(50): $172.80 (Bullish)
  • BB Upper: $180.50
  • BB Lower: $172.40
  • ATR: 2.1500
```

## Key Features

1. **Multi-Symbol Monitoring**: Track unlimited symbols simultaneously
2. **Flexible Scheduling**: Interval or cron-based execution
3. **Configurable Analysis**: Enable/disable specific indicators
4. **Smart Filtering**: Reduce noise with score and direction filters
5. **Real-time Testing**: Test notifications without waiting
6. **Status Tracking**: Monitor execution history and errors
7. **Cloud Database**: PostgreSQL hosted on Neon (always accessible)
8. **Pure Python**: No compilation required (uses `ta` library)

## Technical Stack

- **Backend**: FastAPI (Python 3.11)
- **Scheduler**: APScheduler
- **Database**: PostgreSQL (Neon Cloud) + SQLAlchemy ORM
- **Market Data**: Alpha Vantage API
- **Technical Analysis**: ta library (pure Python)
- **Notifications**: python-telegram-bot
- **Frontend**: Vanilla HTML/CSS/JavaScript

## Diagrams

Two PlantUML diagrams are included:

1. **app-flow.puml**: Component architecture and data flow
2. **notification-flow.puml**: Detailed sequence diagram of notification lifecycle

To view these diagrams:
- Use a PlantUML viewer/plugin in VS Code
- Or paste the content into https://www.planttext.com/

## Summary

The Candlestick Notifier Service is a fully automated trading signal system that:
- Continuously monitors stock symbols
- Performs sophisticated technical analysis
- Intelligently filters signals
- Delivers timely notifications via Telegram
- Provides a user-friendly web interface for management
- Operates reliably with cloud infrastructure

It's designed for traders who want automated, data-driven alerts without manual chart watching.
