# Quick Start Guide

## Setup (5 minutes)

```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate virtual environment
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables in .env file
# Update TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, and DATABASE_URL

# 5. Run the application
python main.py
```

## Access Points

- **Web UI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Stop the Application

Press `Ctrl+C` in the terminal

## Key Changes Made

1. **Removed Docker**: No longer using Docker/docker-compose
2. **Switched to PostgreSQL**: Using Neon-hosted PostgreSQL instead of SQLite
3. **Alpha Vantage API**: Using Alpha Vantage for market data instead of Yahoo Finance
4. **Updated Technical Analysis**: Using pure Python `ta` library instead of TA-Lib (no compilation needed)
5. **Virtual Environment**: Using Python venv for dependency isolation

## Configuration

All configuration is in the `.env` file:

```env
TELEGRAM_BOT_TOKEN="your_token"
TELEGRAM_CHAT_ID="your_chat_id"
ALPHA_VANTAGE_API_KEY="your_api_key"  # Get free at alphavantage.co
DATABASE_URL=postgresql://user:pass@host/db
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

**Get Alpha Vantage API Key**: https://www.alphavantage.co/support/#api-key (Free, no credit card needed)

For detailed deployment instructions, see [DEPLOY.md](DEPLOY.md)
