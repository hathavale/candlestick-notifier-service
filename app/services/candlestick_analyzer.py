"""Candlestick pattern analysis service."""
import pandas as pd
import yfinance as yf
import talib
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta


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
        """Initialize the analyzer."""
        pass

    def fetch_market_data(
        self,
        symbol: str,
        interval: str = "1m",
        period: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        Fetch market data using yfinance.

        Args:
            symbol: Stock ticker symbol
            interval: Data interval (1m, 5m, 15m, 60m, 1d)
            period: Period to fetch (1d, 5d, 1mo)

        Returns:
            DataFrame with OHLCV data
        """
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval=interval)

            if df.empty:
                return None

            # Ensure we have the required columns
            required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
            if not all(col in df.columns for col in required_cols):
                return None

            return df

        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return None

    def detect_patterns(self, df: pd.DataFrame) -> Dict[str, int]:
        """
        Detect candlestick patterns using TA-Lib.

        Args:
            df: DataFrame with OHLC data

        Returns:
            Dictionary of pattern names and their signals
        """
        patterns_found = {}

        open_prices = df['Open'].values
        high_prices = df['High'].values
        low_prices = df['Low'].values
        close_prices = df['Close'].values

        for pattern in self.PATTERNS:
            try:
                pattern_func = getattr(talib, pattern)
                result = pattern_func(open_prices, high_prices, low_prices, close_prices)

                # Get the latest signal (last value in the array)
                latest_signal = result[-1]

                if latest_signal != 0:
                    patterns_found[pattern] = int(latest_signal)
            except Exception as e:
                print(f"Error detecting pattern {pattern}: {e}")

        return patterns_found

    def calculate_indicators(self, df: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate technical indicators.

        Args:
            df: DataFrame with OHLC data

        Returns:
            Dictionary of indicator names and values
        """
        indicators = {}

        try:
            close = df['Close'].values
            high = df['High'].values
            low = df['Low'].values
            volume = df['Volume'].values

            # RSI (14 period)
            rsi = talib.RSI(close, timeperiod=14)
            indicators['RSI'] = float(rsi[-1]) if len(rsi) > 0 and not pd.isna(rsi[-1]) else 0.0

            # MACD
            macd, signal, hist = talib.MACD(close, fastperiod=12, slowperiod=26, signalperiod=9)
            indicators['MACD'] = float(macd[-1]) if len(macd) > 0 and not pd.isna(macd[-1]) else 0.0
            indicators['MACD_Signal'] = float(signal[-1]) if len(signal) > 0 and not pd.isna(signal[-1]) else 0.0
            indicators['MACD_Hist'] = float(hist[-1]) if len(hist) > 0 and not pd.isna(hist[-1]) else 0.0

            # SMAs
            sma_20 = talib.SMA(close, timeperiod=20)
            sma_50 = talib.SMA(close, timeperiod=50)
            indicators['SMA_20'] = float(sma_20[-1]) if len(sma_20) > 0 and not pd.isna(sma_20[-1]) else 0.0
            indicators['SMA_50'] = float(sma_50[-1]) if len(sma_50) > 0 and not pd.isna(sma_50[-1]) else 0.0

            # Bollinger Bands
            upper, middle, lower = talib.BBANDS(close, timeperiod=20, nbdevup=2, nbdevdn=2)
            indicators['BB_Upper'] = float(upper[-1]) if len(upper) > 0 and not pd.isna(upper[-1]) else 0.0
            indicators['BB_Middle'] = float(middle[-1]) if len(middle) > 0 and not pd.isna(middle[-1]) else 0.0
            indicators['BB_Lower'] = float(lower[-1]) if len(lower) > 0 and not pd.isna(lower[-1]) else 0.0

            # ATR (Average True Range)
            atr = talib.ATR(high, low, close, timeperiod=14)
            indicators['ATR'] = float(atr[-1]) if len(atr) > 0 and not pd.isna(atr[-1]) else 0.0

            # Volume indicators
            indicators['Volume'] = float(volume[-1]) if len(volume) > 0 else 0.0

            # Volume SMA
            if len(volume) >= 20:
                vol_sma = talib.SMA(volume, timeperiod=20)
                indicators['Volume_SMA'] = float(vol_sma[-1]) if not pd.isna(vol_sma[-1]) else 0.0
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
        interval: str = "1m",
        period: str = "1d",
        **indicator_flags
    ) -> Dict:
        """
        Perform complete analysis on a symbol.

        Args:
            symbol: Stock ticker symbol
            interval: Data interval
            period: Data period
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
