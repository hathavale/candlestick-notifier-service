# Deployment Guide - Candlestick Notifier Service

This guide explains how to build and deploy the Candlestick Notifier Service without Docker.

## Prerequisites

- Python 3.11 or higher
- PostgreSQL database (using Neon)
- Telegram Bot Token and Chat ID
- macOS (Homebrew) or Linux

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd candlestick-notifier-service
```

## Step 2: Install TA-Lib (macOS only - if needed for other tools)

```bash
brew install ta-lib
```

**Note**: The application now uses the pure Python `ta` library for technical analysis, so TA-Lib installation is optional.

## Step 3: Set Up Python Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows
```

## Step 4: Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## Step 5: Configure Environment Variables

Create or update the `.env` file with your configuration:

```env
# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN="your_bot_token_here"
TELEGRAM_CHAT_ID="your_chat_id_here"

# Alpha Vantage API (REQUIRED - for market data)
# Get your free API key at: https://www.alphavantage.co/support/#api-key
ALPHA_VANTAGE_API_KEY="your_api_key_here"

# Database - PostgreSQL (Neon)
DATABASE_URL=postgresql://username:password@host:port/database?sslmode=require

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=True
```

## Step 6: Initialize the Database

The database tables will be created automatically when you first run the application. The app uses PostgreSQL hosted on Neon.

## Step 7: Run the Application

### Development Mode

```bash
# Make sure virtual environment is activated
source venv/bin/activate

# Run the application
python main.py
```

The application will:
- Start the FastAPI web server on `http://localhost:8000`
- Initialize the Telegram bot
- Start the scheduler for periodic analysis
- Create necessary database tables

### Production Mode (using uvicorn directly)

```bash
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Background Process (using nohup)

```bash
source venv/bin/activate
nohup python main.py > app.log 2>&1 &
```

### Using a Process Manager (Recommended for Production)

#### Using systemd (Linux)

Create a service file `/etc/systemd/system/candlestick-notifier.service`:

```ini
[Unit]
Description=Candlestick Notifier Service
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/candlestick-notifier-service
Environment="PATH=/path/to/candlestick-notifier-service/venv/bin"
ExecStart=/path/to/candlestick-notifier-service/venv/bin/python main.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start the service:

```bash
sudo systemctl enable candlestick-notifier
sudo systemctl start candlestick-notifier
sudo systemctl status candlestick-notifier
```

#### Using PM2 (Node.js process manager)

```bash
# Install PM2 globally
npm install -g pm2

# Start the application
pm2 start main.py --name candlestick-notifier --interpreter venv/bin/python

# Save the process list
pm2 save

# Setup startup script
pm2 startup
```

## Step 8: Access the Application

- **Web Interface**: `http://localhost:8000`
- **API Documentation**: `http://localhost:8000/docs`
- **Health Check**: `http://localhost:8000/health`

## Step 9: Monitor the Application

### View Logs

```bash
# If running in foreground
# Logs will appear in the terminal

# If using nohup
tail -f app.log

# If using systemd
sudo journalctl -u candlestick-notifier -f

# If using PM2
pm2 logs candlestick-notifier
```

### Stop the Application

```bash
# If running in foreground
# Press Ctrl+C

# If running in background
pkill -f "python main.py"

# If using systemd
sudo systemctl stop candlestick-notifier

# If using PM2
pm2 stop candlestick-notifier
```

## Deployment Checklist

- [ ] PostgreSQL database is accessible
- [ ] Alpha Vantage API key obtained and configured
- [ ] Environment variables are configured in `.env`
- [ ] Virtual environment is created and activated
- [ ] All dependencies are installed
- [ ] Telegram bot token is valid
- [ ] Application starts without errors
- [ ] Database tables are created
- [ ] Telegram notifications are working
- [ ] API endpoints are accessible
- [ ] Test market data fetching with a sample symbol

## Troubleshooting

### Database Connection Issues

- Verify PostgreSQL connection string in `.env`
- Check if database server is accessible
- Ensure SSL mode is correctly configured

### Telegram Bot Issues

- Verify bot token is correct
- Check chat ID is valid
- Ensure bot has permission to send messages

### Import Errors

- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Port Already in Use

- Change the PORT in `.env` file
- Or kill the process using the port: `lsof -ti:8000 | xargs kill -9`

## Production Considerations

1. **Security**
   - Use strong database passwords
   - Keep `.env` file secure and never commit it
   - Use HTTPS in production
   - Implement rate limiting

2. **Performance**
   - Use multiple uvicorn workers
   - Enable database connection pooling
   - Monitor memory usage

3. **Monitoring**
   - Set up application monitoring (e.g., Prometheus, Grafana)
   - Configure log aggregation
   - Set up alerts for errors

4. **Backups**
   - Regular database backups
   - Version control for code

## Support

For issues or questions, please refer to the README.md or open an issue in the repository.
