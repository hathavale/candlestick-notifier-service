# Setup Guide

This guide will help you set up and run the Candlestick Notifier Service.

## Prerequisites

- Python 3.9 or higher
- pip (Python package installer)
- A Telegram account and bot token
- (Optional) Docker and Docker Compose

## Method 1: Local Installation

### Step 1: Install TA-Lib

TA-Lib is required for candlestick pattern detection and technical analysis.

#### Ubuntu/Debian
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
rm -rf ta-lib ta-lib-0.4.0-src.tar.gz
```

#### macOS
```bash
brew install ta-lib
```

#### Windows
Download and install from: http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-msvc.zip

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` and add your configuration:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
ALPHA_VANTAGE_API_KEY=your_api_key_here  # Optional
DATABASE_URL=sqlite:///./notifications.db
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

### Step 4: Run the Service

```bash
python main.py
```

The service will be available at: http://localhost:8000

## Method 2: Docker Installation

### Step 1: Configure Environment

Create a `.env` file:

```bash
cp .env.example .env
```

Edit with your credentials.

### Step 2: Build and Run with Docker Compose

```bash
docker-compose up -d
```

The service will be available at: http://localhost:8000

To view logs:
```bash
docker-compose logs -f
```

To stop:
```bash
docker-compose down
```

## Telegram Bot Setup

### 1. Create a Bot

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token (format: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 2. Get Your Chat ID

**For Personal Chat:**
1. Search for [@userinfobot](https://t.me/userinfobot) on Telegram
2. Start the bot with `/start`
3. Copy your chat ID

**For Group/Channel:**
1. Add your bot to the group/channel
2. Send a message in the group
3. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. Look for `"chat":{"id":` in the response
5. Copy the chat ID (will be negative for groups/channels)

### 3. Test Your Bot

You can test if your bot is configured correctly by using the "Test" button in the web UI after creating a notification.

## Configuration Options

### Schedule Types

**Interval (Minutes):**
- Enter a number (e.g., `5` for every 5 minutes)
- Min: 1 minute
- Common values: 1, 5, 15, 30, 60

**Cron Expression:**
- Use standard cron syntax
- Examples:
  - `*/5 * * * *` - Every 5 minutes
  - `0 9 * * 1-5` - 9 AM on weekdays
  - `0 */4 * * *` - Every 4 hours

### Data Intervals

- **1m** - 1 minute candles (use for day trading)
- **5m** - 5 minute candles (good balance)
- **15m** - 15 minute candles (swing trading)
- **60m** - 1 hour candles (longer timeframes)
- **1d** - Daily candles (long-term)

### Technical Indicators

- **RSI** - Relative Strength Index (overbought/oversold)
- **MACD** - Moving Average Convergence Divergence (trend)
- **SMA** - Simple Moving Averages (20 and 50 period)
- **BB** - Bollinger Bands (volatility)
- **Volume** - Trading volume analysis
- **ATR** - Average True Range (volatility)

### Filters

**Minimum Score:**
- Set to only receive notifications when signal strength is high
- Example: Set to `3` to only get strong signals

**Directions:**
- Choose which signal types to receive
- BULLISH - Upward signals
- BEARISH - Downward signals
- NEUTRAL - Weak/mixed signals

## Usage Examples

### Example 1: Day Trading Setup

```
Name: TSLA Quick Alerts
Symbol: TSLA
Interval: 1m
Schedule: Every 1 minute
Indicators: All enabled
Min Score: 4
Directions: BULLISH, BEARISH
```

### Example 2: Swing Trading Setup

```
Name: AAPL Swing Signals
Symbol: AAPL
Interval: 60m
Schedule: Every 60 minutes
Indicators: All enabled
Min Score: 3
Directions: BULLISH, BEARISH
```

### Example 3: Multiple Symbols

Create separate notifications for each symbol you want to track:
- AAPL - Apple
- TSLA - Tesla
- SPY - S&P 500 ETF
- NVDA - NVIDIA

## Troubleshooting

### Issue: "Insufficient data or invalid symbol"

**Solution:**
- Verify the symbol is correct (e.g., AAPL, not APPLE)
- Try a longer time period
- Use 5m or 15m intervals instead of 1m

### Issue: Telegram messages not sending

**Solution:**
- Verify your bot token is correct
- Ensure chat ID is correct (negative for groups)
- Check that bot has permission to send messages
- Test with the "Test" button in the UI

### Issue: TA-Lib import error

**Solution:**
- Ensure TA-Lib is properly installed
- On Linux: `sudo ldconfig` after installation
- Try reinstalling: `pip uninstall TA-Lib && pip install TA-Lib`

### Issue: Database errors

**Solution:**
- Delete `notifications.db` and restart
- Check file permissions
- Ensure SQLite is available

## API Documentation

Once running, visit:
- **Interactive API docs:** http://localhost:8000/docs
- **Alternative API docs:** http://localhost:8000/redoc

## Support

For issues and questions:
- Check the [README.md](README.md)
- Review this setup guide
- Check application logs

## Security Notes

- Keep your `.env` file secure (never commit to git)
- Use environment variables in production
- Protect your Telegram bot token
- Consider using a reverse proxy with HTTPS in production
