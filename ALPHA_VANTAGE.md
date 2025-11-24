# Alpha Vantage API Integration

## Overview

The Candlestick Notifier Service now uses **Alpha Vantage API** for fetching real-time and historical stock market data instead of Yahoo Finance.

## Why Alpha Vantage?

✅ **Reliable**: Professional-grade financial data API  
✅ **Free Tier**: 25 requests/day, 5 requests/minute  
✅ **Comprehensive**: Intraday and daily data with technical indicators  
✅ **Well-documented**: Clear API documentation and Python library  
✅ **No Authentication Issues**: Simple API key-based authentication  

## Getting Your API Key

1. Visit: https://www.alphavantage.co/support/#api-key
2. Fill in your email (no credit card required)
3. Receive your API key instantly
4. Add it to your `.env` file:

```env
ALPHA_VANTAGE_API_KEY=YOUR_API_KEY_HERE
```

## API Limits

### Free Tier
- **25 API requests per day**
- **5 API requests per minute**
- Perfect for personal use and small-scale monitoring

### Premium Tier (Optional)
- Higher rate limits available
- Visit: https://www.alphavantage.co/premium/

## Supported Intervals

The service automatically maps your interval preferences to Alpha Vantage format:

| Your Config | Alpha Vantage | Description |
|-------------|---------------|-------------|
| `1m`        | `1min`        | 1-minute bars |
| `5m`        | `5min`        | 5-minute bars |
| `15m`       | `15min`       | 15-minute bars |
| `30m`       | `30min`       | 30-minute bars |
| `60m`       | `60min`       | 60-minute bars |
| `1d`        | `daily`       | Daily bars |

## Data Returned

Alpha Vantage provides:
- **OHLCV Data**: Open, High, Low, Close, Volume
- **100 most recent data points** (compact output)
- **Real-time intraday data** (with small delay)
- **Historical daily data**

## Rate Limit Management

The service is designed to work within free tier limits:

1. **Configure Wisely**: 
   - Don't set notifications more frequently than every 5 minutes
   - Monitor multiple symbols carefully (each uses one API call)
   
2. **Example Safe Setup**:
   ```
   3 symbols × 5-minute intervals = 12 requests/hour
   = ~24 requests in a 2-hour trading session
   = Within 25 requests/day limit ✅
   ```

3. **Recommended Settings**:
   - **Day Trading**: 5-minute intervals, max 3-5 symbols
   - **Swing Trading**: 15-minute or 60-minute intervals, up to 10 symbols
   - **Long-term**: Daily intervals, unlimited symbols

## API Call Flow

```
1. User creates notification for AAPL, 5-minute interval
2. Scheduler triggers every 5 minutes
3. Service calls Alpha Vantage: GET /query?function=TIME_SERIES_INTRADAY&symbol=AAPL&interval=5min
4. Receives 100 most recent 5-minute candles
5. Performs technical analysis
6. Sends Telegram notification if filters pass
```

## Error Handling

The service handles common Alpha Vantage errors:

- **API Key Invalid**: Check your `.env` file
- **Rate Limit Exceeded**: Reduce notification frequency
- **Symbol Not Found**: Verify ticker symbol is correct
- **No Data**: Symbol may not have recent trading activity

## Testing Your Setup

1. **Test API Key**:
   ```bash
   curl 'https://www.alphavantage.co/query?function=TIME_SERIES_INTRADAY&symbol=IBM&interval=5min&apikey=YOUR_API_KEY'
   ```

2. **Test in Application**:
   - Create a notification with 5-minute interval
   - Click "Test Now" to trigger immediate analysis
   - Check logs for any errors

## Migration from Yahoo Finance

### What Changed

| Aspect | Yahoo Finance (Old) | Alpha Vantage (New) |
|--------|-------------------|-------------------|
| Library | yfinance | alpha-vantage |
| Authentication | None | API Key required |
| Rate Limits | Unreliable | Clear limits |
| Data Quality | Good but inconsistent | Professional-grade |
| Setup | None | API key needed |

### What Stayed the Same

✅ All candlestick pattern detection  
✅ All technical indicators (RSI, MACD, SMA, BB, ATR)  
✅ Signal scoring system  
✅ Telegram notifications  
✅ Web UI and API  
✅ Database schema  

## Best Practices

1. **API Key Security**:
   - Never commit `.env` file to git
   - Keep your API key private
   - Rotate keys periodically

2. **Optimize Usage**:
   - Use longer intervals (15m, 60m) when possible
   - Group notifications at similar times
   - Use daily intervals for swing trading

3. **Monitor Usage**:
   - Track your daily request count
   - Alpha Vantage dashboard shows usage stats
   - Adjust notification frequency if approaching limits

4. **Backup Plan**:
   - Have multiple API keys for different environments
   - Consider upgrading if you need higher limits

## Troubleshooting

### "Alpha Vantage API not initialized"
- Check that `ALPHA_VANTAGE_API_KEY` is set in `.env`
- Restart the application after adding the key

### "Error fetching data for SYMBOL"
- Verify the symbol exists and is correct
- Check Alpha Vantage status page
- Review API key validity

### "No data returned for SYMBOL"
- Symbol might not have recent trading
- Try a different symbol (e.g., AAPL, MSFT, GOOGL)
- Check if market is open

### Rate Limit Errors
- Wait until the next day (free tier resets daily)
- Reduce notification frequency
- Consider premium tier

## Resources

- **Alpha Vantage Documentation**: https://www.alphavantage.co/documentation/
- **API Support**: https://www.alphavantage.co/support/
- **Python Library**: https://github.com/RomelTorres/alpha_vantage
- **Status Page**: Check for service updates

## Example Configuration

```env
# .env file
ALPHA_VANTAGE_API_KEY=YOUR_KEY_HERE
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
DATABASE_URL=postgresql://user:pass@host/db
```

## Summary

Alpha Vantage provides a reliable, professional-grade data source for the Candlestick Notifier Service. With proper configuration and mindful usage of the free tier limits, you can monitor multiple stocks and receive timely trading signals via Telegram.

**Get started today**: https://www.alphavantage.co/support/#api-key
