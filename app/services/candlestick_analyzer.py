"""Candlestick pattern analysis service."""
import pandas as pd
from alpha_vantage.timeseries import TimeSeries
from ta.trend import MACD, SMAIndicator
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands, AverageTrueRange
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
from app.core.config import settings


class CandlestickAnalyzer:
    """
    Analyzes candlestick patterns and technical indicators.
    Replicates functionality from the live signal tab.
    """

    PATTERNS = [
        'CDLENGULFING',
        'CDLMORNINGSTAR',
        'CDLEVENINGSTAR',
        'CDLHAMMER',
        'CDLDOJI',
        'CDLHARAMI',
        'CDLPIERCING',
        'CDLDARKCLOUDCOVER',
        'CDL3WHITESOLDIERS',
        'CDL3BLACKCROWS'
    ]

    def __init__(self):
        """Initialize the analyzer with Alpha Vantage API."""
        self.api_key = settings.alpha_vantage_api_key
        if not self.api_key:
            print("Warning: Alpha Vantage API key not configured")
        self.ts = TimeSeries(key=self.api_key, output_format='pandas') if self.api_key else None
        
        # Mapping of interval formats
        self.interval_map = {
            '1m': '1min',
            '5m': '5min',
            '15m': '15min',
            '30m': '30min',
            '60m': '60min',
            '1h': '60min',
            '1d': 'daily'
        }

    def fetch_market_data(
        self,
        symbol: str,
        interval: str = "5m",
        period: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch market data using Alpha Vantage API.

        Args:
            symbol: Stock ticker symbol
            interval: Data interval (1m, 5m, 15m, 30m, 60m, 1d)
            period: Period to fetch (not used with Alpha Vantage - returns latest data)

        Returns:
            DataFrame with OHLCV data
        """
        if not self.ts:
            print("Alpha Vantage API not initialized")
            return None
            
        try:
            # Map interval to Alpha Vantage format
            av_interval = self.interval_map.get(interval, '5min')
            
            # Fetch data based on interval
            if av_interval == 'daily':
                data, meta_data = self.ts.get_daily(symbol=symbol, outputsize='compact')
            else:
                data, meta_data = self.ts.get_intraday(
                    symbol=symbol, 
                    interval=av_interval, 
                    outputsize='compact'  # Returns last 100 data points
                )

            if data is None or data.empty:
                print(f"No data returned for {symbol}")
                return None

            # Alpha Vantage returns columns: '1. open', '2. high', '3. low', '4. close', '5. volume'
            # Rename to standard OHLCV format
            df = data.rename(columns={
                '1. open': 'Open',
                '2. high': 'High',
                '3. low': 'Low',
                '4. close': 'Close',
                '5. volume': 'Volume'
            })
            
            # Convert to numeric types
            for col in ['Open', 'High', 'Low', 'Close', 'Volume']:
                df[col] = pd.to_numeric(df[col], errors='coerce')
            
            # Sort by index (datetime) in ascending order
            df = df.sort_index()
            
            # Ensure we have the required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in df.columns for col in required_cols):
                print(f"Missing required columns for {symbol}")
                return None

            # Remove any NaN values
            df = df.dropna()

            if df.empty:
                print(f"No valid data after processing for {symbol}")
                return None

            return df

        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None

    def detect_patterns(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Detect candlestick patterns using simple pattern recognition.

        Args:
            df: DataFrame with OHLC data

        Returns:
            Dictionary of pattern names and their signals
        """
        patterns_found = {}

        try:
            # Get the last few candles for pattern detection
            if len(df) < 3:
                return patterns_found
            
            last_candles = df.tail(3)
            
            # Simple pattern detection (bullish = 100, bearish = -100)
            # Engulfing pattern
            if self._is_bullish_engulfing(last_candles):
                patterns_found['CDLENGULFING'] = 100
            elif self._is_bearish_engulfing(last_candles):
                patterns_found['CDLENGULFING'] = -100
            
            # Hammer
            if self._is_hammer(last_candles.iloc[-1]):
                patterns_found['CDLHAMMER'] = 100
            
            # Doji
            if self._is_doji(last_candles.iloc[-1]):
                patterns_found['CDLDOJI'] = 0  # Neutral
                
        except Exception as e:
            print(f"Error detecting patterns: {e}")

        return patterns_found
    
    def _is_bullish_engulfing(self, candles: pd.DataFrame) -> bool:
        """Check for bullish engulfing pattern."""
        if len(candles) < 2:
            return False
        prev = candles.iloc[-2]
        curr = candles.iloc[-1]
        return (prev['Close'] < prev['Open'] and  # Previous red
                curr['Close'] > curr['Open'] and  # Current green
                curr['Open'] < prev['Close'] and  # Engulfs previous
                curr['Close'] > prev['Open'])
    
    def _is_bearish_engulfing(self, candles: pd.DataFrame) -> bool:
        """Check for bearish engulfing pattern."""
        if len(candles) < 2:
            return False
        prev = candles.iloc[-2]
        curr = candles.iloc[-1]
        return (prev['Close'] > prev['Open'] and  # Previous green
                curr['Close'] < curr['Open'] and  # Current red
                curr['Open'] > prev['Close'] and  # Engulfs previous
                curr['Close'] < prev['Open'])
    
    def _is_hammer(self, candle: pd.Series) -> bool:
        """Check for hammer pattern."""
        body = abs(candle['Close'] - candle['Open'])
        lower_shadow = min(candle['Open'], candle['Close']) - candle['Low']
        upper_shadow = candle['High'] - max(candle['Open'], candle['Close'])
        return (lower_shadow > body * 2 and upper_shadow < body * 0.3)
    
    def _is_doji(self, candle: pd.Series) -> bool:
        """Check for doji pattern."""
        body = abs(candle['Close'] - candle['Open'])
        total_range = candle['High'] - candle['Low']
        return body < total_range * 0.1 if total_range > 0 else False

    def calculate_indicators(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate technical indicators using ta library.

        Args:
            df: DataFrame with OHLC data

        Returns:
            Dictionary of indicator names and values
        """
        indicators = {}

        try:
            # RSI (14 period)
            rsi_indicator = RSIIndicator(close=df['Close'], window=14)
            rsi_values = rsi_indicator.rsi()
            indicators['RSI'] = float(rsi_values.iloc[-1]) if len(rsi_values) > 0 and not pd.isna(rsi_values.iloc[-1]) else 0.0

            # MACD
            macd_indicator = MACD(close=df['Close'], window_slow=26, window_fast=12, window_sign=9)
            macd_values = macd_indicator.macd()
            signal_values = macd_indicator.macd_signal()
            hist_values = macd_indicator.macd_diff()
            
            indicators['MACD'] = float(macd_values.iloc[-1]) if len(macd_values) > 0 and not pd.isna(macd_values.iloc[-1]) else 0.0
            indicators['MACD_Signal'] = float(signal_values.iloc[-1]) if len(signal_values) > 0 and not pd.isna(signal_values.iloc[-1]) else 0.0
            indicators['MACD_Hist'] = float(hist_values.iloc[-1]) if len(hist_values) > 0 and not pd.isna(hist_values.iloc[-1]) else 0.0

            # SMAs
            sma_20_indicator = SMAIndicator(close=df['Close'], window=20)
            sma_50_indicator = SMAIndicator(close=df['Close'], window=50)
            sma_20_values = sma_20_indicator.sma_indicator()
            sma_50_values = sma_50_indicator.sma_indicator()
            
            indicators['SMA_20'] = float(sma_20_values.iloc[-1]) if len(sma_20_values) > 0 and not pd.isna(sma_20_values.iloc[-1]) else 0.0
            indicators['SMA_50'] = float(sma_50_values.iloc[-1]) if len(sma_50_values) > 0 and not pd.isna(sma_50_values.iloc[-1]) else 0.0

            # Bollinger Bands
            bb_indicator = BollingerBands(close=df['Close'], window=20, window_dev=2)
            upper_values = bb_indicator.bollinger_hband()
            middle_values = bb_indicator.bollinger_mavg()
            lower_values = bb_indicator.bollinger_lband()
            
            indicators['BB_Upper'] = float(upper_values.iloc[-1]) if len(upper_values) > 0 and not pd.isna(upper_values.iloc[-1]) else 0.0
            indicators['BB_Middle'] = float(middle_values.iloc[-1]) if len(middle_values) > 0 and not pd.isna(middle_values.iloc[-1]) else 0.0
            indicators['BB_Lower'] = float(lower_values.iloc[-1]) if len(lower_values) > 0 and not pd.isna(lower_values.iloc[-1]) else 0.0

            # ATR (Average True Range)
            atr_indicator = AverageTrueRange(high=df['High'], low=df['Low'], close=df['Close'], window=14)
            atr_values = atr_indicator.average_true_range()
            indicators['ATR'] = float(atr_values.iloc[-1]) if len(atr_values) > 0 and not pd.isna(atr_values.iloc[-1]) else 0.0

            # Volume indicators
            indicators['Volume'] = float(df['Volume'].iloc[-1]) if len(df['Volume']) > 0 else 0.0

            # Volume SMA
            if len(df) >= 20:
                volume_sma = df['Volume'].rolling(window=20).mean()
                indicators['Volume_SMA'] = float(volume_sma.iloc[-1]) if not pd.isna(volume_sma.iloc[-1]) else 0.0
            else:
                indicators['Volume_SMA'] = 0.0

        except Exception as e:
            print(f"Error calculating indicators: {e}")

        return indicators

    def calculate_signal_score(
        self,
        patterns: Dict[str, int],
        indicators: Dict[str, float],
        use_rsi: bool = True,
        use_macd: bool = True,
        use_sma: bool = True,
        use_bb: bool = True,
        use_volume: bool = True,
        use_atr: bool = True
    ) -> Tuple[int, str]:
        """
        Calculate overall signal score based on patterns and indicators.

        Args:
            patterns: Detected candlestick patterns
            indicators: Calculated technical indicators
            use_*: Flags to enable/disable specific indicators

        Returns:
            Tuple of (score, direction) where direction is BULLISH, BEARISH, or NEUTRAL
        """
        score = 0

        # Pattern signals (each can contribute -4 to +4)
        for pattern, signal in patterns.items():
            if signal > 0:
                score += min(signal // 25, 4)  # Bullish
            elif signal < 0:
                score += max(signal // 25, -4)  # Bearish

        # RSI signals
        if use_rsi and 'RSI' in indicators:
            rsi = indicators['RSI']
            if rsi > 70:
                score -= 2  # Overbought (bearish)
            elif rsi < 30:
                score += 2  # Oversold (bullish)
            elif rsi > 60:
                score += 1  # Bullish momentum
            elif rsi < 40:
                score -= 1  # Bearish momentum

        # MACD signals
        if use_macd and all(k in indicators for k in ['MACD', 'MACD_Signal']):
            if indicators['MACD'] > indicators['MACD_Signal']:
                score += 2  # Bullish crossover
            else:
                score -= 2  # Bearish crossover

        # SMA signals
        if use_sma and 'SMA_20' in indicators and 'SMA_50' in indicators:
            if indicators['SMA_20'] > indicators['SMA_50']:
                score += 1  # Golden cross territory
            else:
                score -= 1  # Death cross territory

        # Bollinger Bands signals
        if use_bb and all(k in indicators for k in ['BB_Upper', 'BB_Lower']):
            close = indicators.get('Close', 0)
            if close > indicators['BB_Upper']:
                score -= 1  # Overbought
            elif close < indicators['BB_Lower']:
                score += 1  # Oversold

        # Volume signals
        if use_volume and 'Volume' in indicators and 'Volume_SMA' in indicators:
            if indicators['Volume'] > indicators['Volume_SMA'] * 1.5:
                score += 1  # High volume confirms trend

        # Determine direction
        if score > 2:
            direction = "BULLISH"
        elif score < -2:
            direction = "BEARISH"
        else:
            direction = "NEUTRAL"

        return score, direction

    def analyze(
        self,
        symbol: str,
        interval: str = "5m",
        period: str = "1d",
        **indicator_flags
    ) -> Dict:
        """
        Perform complete analysis on a symbol.

        Args:
            symbol: Stock ticker symbol
            interval: Data interval (1m, 5m, 15m, 30m, 60m, 1d)
            period: Data period (not used with Alpha Vantage)
            **indicator_flags: Boolean flags for enabling indicators

        Returns:
            Dictionary with analysis results
        """
        # Fetch data
        df = self.fetch_market_data(symbol, interval, period)

        if df is None or len(df) < 50:  # Need enough data for indicators
            return {
                "success": False,
                "error": "Insufficient data or invalid symbol",
                "symbol": symbol
            }

        # Detect patterns
        patterns = self.detect_patterns(df)

        # Calculate indicators
        indicators = self.calculate_indicators(df)

        # Add current price data
        latest = df.iloc[-1]
        indicators['Close'] = float(latest['Close'])
        indicators['Open'] = float(latest['Open'])
        indicators['High'] = float(latest['High'])
        indicators['Low'] = float(latest['Low'])

        # Calculate signal
        score, direction = self.calculate_signal_score(patterns, indicators, **indicator_flags)

        # Format timestamp
        timestamp = df.index[-1].strftime("%Y-%m-%d %H:%M:%S") if hasattr(df.index[-1], 'strftime') else str(df.index[-1])

        return {
            "success": True,
            "symbol": symbol,
            "timestamp": timestamp,
            "direction": direction,
            "score": score,
            "patterns": patterns,
            "indicators": indicators,
            "current_price": float(latest['Close'])
        }
