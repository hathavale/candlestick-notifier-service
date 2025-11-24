# Usage Examples

## Example Notification Setups

### 1. Aggressive Day Trading Alert

Monitor TSLA every minute for strong signals:

```json
{
  "name": "TSLA Aggressive Day Trading",
  "symbol": "TSLA",
  "interval": "1m",
  "chat_id": "YOUR_CHAT_ID",
  "schedule_type": "interval",
  "schedule_value": "1",
  "use_rsi": true,
  "use_macd": true,
  "use_sma": true,
  "use_bb": true,
  "use_volume": true,
  "use_atr": true,
  "min_score": 5,
  "directions": ["BULLISH", "BEARISH"],
  "active": true
}
```

**Notification Example:**
```
🟢 TSLA - BULLISH

📊 Signal Score: 6
💰 Price: $245.32
🕐 Time: 2024-11-23 14:35:00

📈 Patterns Detected:
  • ENGULFING: Bullish
  • HAMMER: Bullish
  • MORNINGSTAR: Bullish

📉 Key Indicators:
  • RSI: 42.15 (Neutral)
  • MACD: 0.0234 (Bullish)
  • SMA(20): $243.50
  • SMA(50): $240.10 (Bullish)
  • BB Upper: $248.20
  • BB Lower: $242.10
  • ATR: 2.3456
```

### 2. Conservative Swing Trading Alert

Monitor AAPL hourly for moderate signals:

```json
{
  "name": "AAPL Swing Trading",
  "symbol": "AAPL",
  "interval": "60m",
  "chat_id": "YOUR_CHAT_ID",
  "schedule_type": "interval",
  "schedule_value": "60",
  "use_rsi": true,
  "use_macd": true,
  "use_sma": true,
  "use_bb": false,
  "use_volume": true,
  "use_atr": false,
  "min_score": 3,
  "directions": ["BULLISH"],
  "active": true
}
```

### 3. Market Open Scanner

Scan SPY at market open using cron:

```json
{
  "name": "SPY Market Open",
  "symbol": "SPY",
  "interval": "5m",
  "chat_id": "YOUR_CHAT_ID",
  "schedule_type": "cron",
  "schedule_value": "30 9 * * 1-5",
  "use_rsi": true,
  "use_macd": true,
  "use_sma": true,
  "use_bb": true,
  "use_volume": true,
  "use_atr": true,
  "min_score": null,
  "directions": ["BULLISH", "BEARISH", "NEUTRAL"],
  "active": true
}
```

**Schedule Explanation:**
- `30 9 * * 1-5` = 9:30 AM on weekdays (market open)

### 4. Multiple Symbols Portfolio Monitoring

Create separate notifications for each:

**Tech Portfolio:**
- AAPL (Apple) - Every 15 minutes
- MSFT (Microsoft) - Every 15 minutes
- GOOGL (Google) - Every 15 minutes
- NVDA (NVIDIA) - Every 15 minutes
- TSLA (Tesla) - Every 5 minutes (more volatile)

**Crypto Portfolio:**
- BTC-USD (Bitcoin) - Every 5 minutes
- ETH-USD (Ethereum) - Every 5 minutes

### 5. End of Day Summary

Daily summary at market close:

```json
{
  "name": "Daily Market Summary",
  "symbol": "SPY",
  "interval": "1d",
  "chat_id": "YOUR_CHAT_ID",
  "schedule_type": "cron",
  "schedule_value": "0 16 * * 1-5",
  "use_rsi": true,
  "use_macd": true,
  "use_sma": true,
  "use_bb": true,
  "use_volume": true,
  "use_atr": true,
  "min_score": null,
  "directions": ["BULLISH", "BEARISH", "NEUTRAL"],
  "active": true
}
```

## API Usage Examples

### Get Live Analysis

```bash
curl "http://localhost:8000/api/analyze/AAPL?interval=5m"
```

Response:
```json
{
  "success": true,
  "symbol": "AAPL",
  "timestamp": "2024-11-23 14:35:00",
  "direction": "BULLISH",
  "score": 4,
  "patterns": {
    "CDLENGULFING": 100,
    "CDLHAMMER": 100
  },
  "indicators": {
    "RSI": 58.32,
    "MACD": 0.0145,
    "MACD_Signal": 0.0120,
    "MACD_Hist": 0.0025,
    "SMA_20": 178.50,
    "SMA_50": 176.20,
    "BB_Upper": 180.50,
    "BB_Middle": 178.50,
    "BB_Lower": 176.50,
    "ATR": 1.2345,
    "Volume": 1250000,
    "Volume_SMA": 1000000,
    "Close": 179.25,
    "Open": 178.50,
    "High": 179.80,
    "Low": 178.20
  },
  "current_price": 179.25
}
```

### Create Notification via API

```bash
curl -X POST "http://localhost:8000/api/notifications" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "AAPL Quick Alerts",
    "symbol": "AAPL",
    "interval": "5m",
    "chat_id": "YOUR_CHAT_ID",
    "schedule_type": "interval",
    "schedule_value": "5",
    "use_rsi": true,
    "use_macd": true,
    "use_sma": true,
    "use_bb": true,
    "use_volume": true,
    "use_atr": true,
    "min_score": 3,
    "directions": ["BULLISH", "BEARISH"],
    "active": true
  }'
```

### List All Notifications

```bash
curl "http://localhost:8000/api/notifications"
```

### Update Notification

```bash
curl -X PUT "http://localhost:8000/api/notifications/1" \
  -H "Content-Type: application/json" \
  -d '{
    "min_score": 5,
    "active": false
  }'
```

### Test Notification Immediately

```bash
curl -X POST "http://localhost:8000/api/notifications/1/test"
```

### Delete Notification

```bash
curl -X DELETE "http://localhost:8000/api/notifications/1"
```

## Cron Schedule Examples

### Common Patterns

```
*/5 * * * *        Every 5 minutes
0 * * * *          Every hour
0 9 * * 1-5        9 AM on weekdays
30 9 * * 1-5       9:30 AM on weekdays (market open)
0 16 * * 1-5       4:00 PM on weekdays (market close)
0 9,12,15 * * *    9 AM, 12 PM, 3 PM daily
*/15 9-16 * * 1-5  Every 15 min during market hours
```

### Format Explanation

```
* * * * *
│ │ │ │ │
│ │ │ │ └─── Day of week (0-7, 0=Sunday)
│ │ │ └───── Month (1-12)
│ │ └─────── Day of month (1-31)
│ └───────── Hour (0-23)
└─────────── Minute (0-59)
```

## Python Script Example

### Automated Setup Script

```python
import requests

API_BASE = "http://localhost:8000/api"
CHAT_ID = "YOUR_CHAT_ID"

# Symbols to monitor
SYMBOLS = {
    "AAPL": {"interval": "5m", "schedule": "5"},
    "TSLA": {"interval": "1m", "schedule": "1"},
    "MSFT": {"interval": "15m", "schedule": "15"},
    "SPY": {"interval": "5m", "schedule": "5"},
}

# Create notifications for all symbols
for symbol, config in SYMBOLS.items():
    notification = {
        "name": f"{symbol} Auto Alert",
        "symbol": symbol,
        "interval": config["interval"],
        "chat_id": CHAT_ID,
        "schedule_type": "interval",
        "schedule_value": config["schedule"],
        "use_rsi": True,
        "use_macd": True,
        "use_sma": True,
        "use_bb": True,
        "use_volume": True,
        "use_atr": True,
        "min_score": 3,
        "directions": ["BULLISH", "BEARISH"],
        "active": True
    }

    response = requests.post(f"{API_BASE}/notifications", json=notification)
    if response.ok:
        print(f"✓ Created notification for {symbol}")
    else:
        print(f"✗ Failed to create notification for {symbol}")
```

## Integration Examples

### Webhook Integration

You can integrate with other services using webhooks:

```python
# Add to app/services/webhook_service.py
import requests

def send_to_webhook(url: str, analysis: dict):
    """Send analysis to external webhook."""
    payload = {
        "symbol": analysis["symbol"],
        "direction": analysis["direction"],
        "score": analysis["score"],
        "price": analysis["current_price"],
        "timestamp": analysis["timestamp"]
    }

    requests.post(url, json=payload)
```

### Discord Integration

Modify the Telegram service to also send to Discord:

```python
from discord_webhook import DiscordWebhook

webhook = DiscordWebhook(url='YOUR_DISCORD_WEBHOOK_URL')
webhook.set_content(message)
webhook.execute()
```

## Best Practices

1. **Start Conservative:** Begin with higher `min_score` values (4-5) and adjust down
2. **Test First:** Use the "Test" button before activating notifications
3. **Monitor Multiple Timeframes:** Use different intervals for different strategies
4. **Filter Noise:** Use direction filters to only get signals you care about
5. **Adjust Schedules:** Don't over-notify - every 5-15 minutes is usually sufficient
6. **Use Cron for Specific Times:** Market open/close are good times for snapshots
