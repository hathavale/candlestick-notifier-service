# Candlestick Notifier Service

A comprehensive service that detects candlestick patterns and technical indicators, then sends scheduled notifications to Telegram channels.

## Features

- **Real-time Candlestick Pattern Detection**: Identifies candlestick patterns (Engulfing, Hammer, Doji, etc.)
- **Technical Indicators**: RSI, MACD, SMA, Bollinger Bands, ATR, and more
- **Market Data**: Powered by Alpha Vantage API for reliable stock data
- **Telegram Notifications**: Automated alerts sent to Telegram channels
- **Scheduled Notifications**: Configure periodic checks (every 1, 5, 15, 30, 60 minutes or daily)
- **Web UI**: Easy-to-use interface for creating and managing notifications
- **REST API**: Full API for programmatic access
- **PostgreSQL Database**: Cloud-hosted on Neon for reliable storage

## Quick Start

### Prerequisites

- Python 3.11+
- Alpha Vantage API Key (free at https://www.alphavantage.co/support/#api-key)
- Telegram Bot Token
- PostgreSQL database (Neon recommended)

### Installation

1. **Set up Python virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On macOS/Linux
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Get Alpha Vantage API Key:**
   - Visit https://www.alphavantage.co/support/#api-key
   - Get your free API key (no credit card required)
   - Free tier: 25 requests/day, 5 requests/minute

4. **Configure environment:**
   ```bash
   cp .env.example .env
   # Edit .env with your Telegram bot token and chat ID
   ```

4. **Run the service:**
   ```bash
   python main.py
   ```

5. **Access the UI:**
   Open http://localhost:8000 in your browser

## Telegram Bot Setup

1. Create a bot via [@BotFather](https://t.me/botfather)
2. Get your bot token
3. Get your chat ID by messaging [@userinfobot](https://t.me/userinfobot)
4. Add credentials to `.env` file

## API Endpoints

- `GET /` - Web UI
- `GET /api/notifications` - List all notifications
- `POST /api/notifications` - Create new notification
- `PUT /api/notifications/{id}` - Update notification
- `DELETE /api/notifications/{id}` - Delete notification
- `POST /api/notifications/{id}/test` - Test notification immediately
- `GET /api/analyze/{symbol}` - Get live signal analysis

## Architecture

```
candlestick-notifier-service/
├── app/
│   ├── api/           # FastAPI routes
│   ├── core/          # Core business logic
│   ├── models/        # Database models
│   ├── schemas/       # Pydantic schemas
│   ├── services/      # Service layer
│   └── static/        # Frontend UI
├── main.py            # Application entry point
├── requirements.txt   # Python dependencies
└── .env              # Configuration
```

## License

MIT
