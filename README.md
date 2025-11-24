# Candlestick Notifier Service

A comprehensive service that detects candlestick patterns and technical indicators, then sends scheduled notifications to Telegram channels.

## Features

- **Real-time Candlestick Pattern Detection**: Identifies 10+ candlestick patterns using TA-Lib
- **Technical Indicators**: RSI, MACD, SMA, Bollinger Bands, and more
- **Telegram Notifications**: Automated alerts sent to Telegram channels
- **Scheduled Notifications**: Configure periodic checks (every 1, 5, 15, 60 minutes)
- **Web UI**: Easy-to-use interface for creating and managing notifications
- **REST API**: Full API for programmatic access

## Quick Start

### Prerequisites

- Python 3.9+
- TA-Lib installed (see installation guide below)
- Telegram Bot Token

### Installation

1. **Install TA-Lib** (required for pattern detection):

   **Ubuntu/Debian:**
   ```bash
   sudo apt-get update
   sudo apt-get install -y build-essential wget
   wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
   tar -xzf ta-lib-0.4.0-src.tar.gz
   cd ta-lib/
   ./configure --prefix=/usr
   make
   sudo make install
   cd ..
   ```

   **macOS:**
   ```bash
   brew install ta-lib
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment:**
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
