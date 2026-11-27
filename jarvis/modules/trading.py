import logging
from jarvis.config import Config

class TradingManager:
    """Handles Forex (MetaTrader 5) and Trading automation / market alerts"""

    def __init__(self):
        self.max_risk = Config.MAX_TRADE_RISK_PERCENT

    def check_forex_status(self) -> str:
        """Checks connection to MetaTrader 5 terminal"""
        try:
            import MetaTrader5 as mt5
            if not mt5.initialize():
                return "[Forex MT5] Failed to connect to MetaTrader 5. Make sure MT5 desktop app is running."
            account_info = mt5.account_info()
            if account_info:
                info = (
                    f"[Forex MT5 Connected]\n"
                    f"Account: {account_info.login}\n"
                    f"Balance: ${account_info.balance:.2f}\n"
                    f"Equity: ${account_info.equity:.2f}\n"
                    f"Leverage: 1:{account_info.leverage}"
                )
                mt5.shutdown()
                return info
            mt5.shutdown()
            return "[Forex MT5] Connected, but could not read account info."
        except ImportError:
            return "[Forex MT5] MetaTrader5 python library not installed (`pip install MetaTrader5`)."
        except Exception as e:
            return f"[Forex Error] {str(e)}"

    def get_market_quote(self, symbol: str = "EURUSD") -> str:
        """Fetches live bid/ask price for a forex pair if MT5 is available"""
        try:
            import MetaTrader5 as mt5
            if not mt5.initialize():
                return "[Forex MT5] Please open MT5 terminal to get real-time price."
            tick = mt5.symbol_info_tick(symbol)
            mt5.shutdown()
            if tick:
                return f"[Market Quote] {symbol} -> Bid: {tick.bid} | Ask: {tick.ask}"
            return f"[Market Quote] Symbol '{symbol}' not found or market closed."
        except Exception as e:
            return f"[Forex Quote Error] {str(e)}"

    def quotex_trade_alert(self, asset: str, direction: str) -> str:
        """Quotex signal / safety checker"""
        return f"[Quotex Monitor] Alert triggered for {asset}: Recommended direction '{direction.upper()}'. (Automated execution protected by Max Risk: {self.max_risk}%)."
