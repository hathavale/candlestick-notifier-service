"""Telegram notification service."""
import asyncio
from typing import Dict, Optional
from telegram import Bot
from telegram.error import TelegramError
from app.core.config import settings


class TelegramService:
    """Service for sending Telegram notifications."""

    def __init__(self, bot_token: Optional[str] = None):
        """
        Initialize Telegram service.

        Args:
            bot_token: Telegram bot token (uses settings if not provided)
        """
        self.bot_token = bot_token or settings.telegram_bot_token
        self.bot = Bot(token=self.bot_token) if self.bot_token else None

    async def send_message(self, chat_id: str, message: str, parse_mode: str = "HTML") -> bool:
        """
        Send a message to a Telegram chat.

        Args:
            chat_id: Telegram chat ID
            message: Message text
            parse_mode: Message parse mode (HTML or Markdown)

        Returns:
            True if successful, False otherwise
        """
        if not self.bot:
            print("Telegram bot not configured")
            return False

        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode=parse_mode
            )
            return True
        except TelegramError as e:
            print(f"Error sending Telegram message: {e}")
            return False

    def format_analysis_message(self, analysis: Dict) -> str:
        """
        Format analysis results into a Telegram message.

        Args:
            analysis: Analysis results dictionary

        Returns:
            Formatted HTML message
        """
        if not analysis.get('success'):
            return f"❌ <b>Analysis Failed</b>\n\n{analysis.get('error', 'Unknown error')}"

        symbol = analysis['symbol']
        direction = analysis['direction']
        score = analysis['score']
        timestamp = analysis['timestamp']
        current_price = analysis['current_price']
        patterns = analysis.get('patterns', {})
        indicators = analysis.get('indicators', {})

        # Direction emoji
        direction_emoji = {
            'BULLISH': '🟢',
            'BEARISH': '🔴',
            'NEUTRAL': '⚪'
        }
        emoji = direction_emoji.get(direction, '⚪')

        # Build message
        message = f"{emoji} <b>{symbol} - {direction}</b>\n\n"
        message += f"📊 <b>Signal Score:</b> {score}\n"
        message += f"💰 <b>Price:</b> ${current_price:.2f}\n"
        message += f"🕐 <b>Time:</b> {timestamp}\n\n"

        # Patterns
        if patterns:
            message += "<b>📈 Patterns Detected:</b>\n"
            for pattern, signal in patterns.items():
                pattern_name = pattern.replace('CDL', '').replace('3', 'Three ')
                signal_type = "Bullish" if signal > 0 else "Bearish"
                message += f"  • {pattern_name}: {signal_type}\n"
            message += "\n"

        # Key indicators
        message += "<b>📉 Key Indicators:</b>\n"
        if 'RSI' in indicators:
            rsi = indicators['RSI']
            rsi_status = "Overbought" if rsi > 70 else "Oversold" if rsi < 30 else "Neutral"
            message += f"  • RSI: {rsi:.2f} ({rsi_status})\n"

        if 'MACD' in indicators and 'MACD_Signal' in indicators:
            macd = indicators['MACD']
            signal_line = indicators['MACD_Signal']
            macd_status = "Bullish" if macd > signal_line else "Bearish"
            message += f"  • MACD: {macd:.4f} ({macd_status})\n"

        if 'SMA_20' in indicators and 'SMA_50' in indicators:
            sma20 = indicators['SMA_20']
            sma50 = indicators['SMA_50']
            sma_status = "Bullish" if sma20 > sma50 else "Bearish"
            message += f"  • SMA(20): ${sma20:.2f}\n"
            message += f"  • SMA(50): ${sma50:.2f} ({sma_status})\n"

        if 'BB_Upper' in indicators and 'BB_Lower' in indicators:
            bb_upper = indicators['BB_Upper']
            bb_lower = indicators['BB_Lower']
            message += f"  • BB Upper: ${bb_upper:.2f}\n"
            message += f"  • BB Lower: ${bb_lower:.2f}\n"

        if 'ATR' in indicators:
            atr = indicators['ATR']
            message += f"  • ATR: {atr:.4f}\n"

        return message

    async def send_analysis(self, chat_id: str, analysis: Dict) -> bool:
        """
        Send formatted analysis to Telegram.

        Args:
            chat_id: Telegram chat ID
            analysis: Analysis results

        Returns:
            True if successful
        """
        message = self.format_analysis_message(analysis)
        return await self.send_message(chat_id, message)


# Singleton instance
_telegram_service = None


def get_telegram_service() -> TelegramService:
    """Get singleton Telegram service instance."""
    global _telegram_service
    if _telegram_service is None:
        _telegram_service = TelegramService()
    return _telegram_service
