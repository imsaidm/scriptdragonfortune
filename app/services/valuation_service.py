from datetime import datetime, timedelta
from typing import Dict, Any
from sqlalchemy import desc, and_, func
from app.models.market import Candle
from app.models.oi import OI, FuturesMarket
from app.utils.db import db
from app.utils.helpers import DataProcessor
import numpy as np


class ValuationService:
    """Service for calculating BTC valuation metrics (MVRV & Z-Score)."""

    def __init__(self):
        self.processor = DataProcessor()

    def calculate_mvrv(self) -> Dict[str, Any]:
        """
        Calculate MVRV (Market Value to Realized Value) ratio.
        Using market cap / open interest as proxy for MVRV.
        """
        try:
            # Get latest candle data for price
            latest_candle = (
                db.session.query(Candle)
                .filter(Candle.symbol.in_(["BTC", "BTCUSDT", "BTC/USDT"]))
                .order_by(desc(Candle.timestamp))
                .first()
            )

            # Get futures market data for OI
            futures_data = (
                db.session.query(FuturesMarket)
                .filter(FuturesMarket.symbol.in_(["BTC", "BTCUSDT"]))
                .first()
            )

            if not latest_candle or not futures_data:
                return self._empty_mvrv()

            # Calculate market cap (price * circulating supply estimate)
            btc_price = self.processor.safe_float(latest_candle.close)
            circulating_supply = 19500000  # Approximate BTC circulating supply
            market_cap_usd = btc_price * circulating_supply

            # Get open interest value
            open_interest_usd = self.processor.safe_float(
                futures_data.open_interest_usd
            )

            # Calculate MVRV proxy (market cap / open interest)
            mvrv = market_cap_usd / open_interest_usd if open_interest_usd > 0 else 0

            # Get 24h changes
            oi_change_24h = self.processor.safe_float(
                futures_data.open_interest_change_percent_24h
            )
            volume_change_24h = self.processor.safe_float(
                futures_data.volume_change_usd_24h
            )

            # Determine market condition and signal
            market_condition = self._get_mvrv_condition(mvrv)
            signal = self._get_mvrv_signal(mvrv, oi_change_24h)

            return {
                "current_value": round(mvrv, 4),
                "market_cap_usd": round(market_cap_usd, 2),
                "open_interest_usd": round(open_interest_usd, 2),
                "volume_change_24h": round(volume_change_24h, 2),
                "oi_change_24h": round(oi_change_24h, 2),
                "market_condition": market_condition,
                "signal": signal,
                "note": self._get_mvrv_note(mvrv),
                "thresholds": {
                    "extremely_overheated": 30,
                    "overheated": 20,
                    "neutral": 10,
                    "undervalued": 5,
                },
            }
        except Exception as e:
            print(f"Error calculating MVRV: {str(e)}")
            return self._empty_mvrv()

    def calculate_zscore(self, days: int = 30) -> Dict[str, Any]:
        """
        Calculate Z-Score for BTC price.
        Measures how many standard deviations current price is from the mean.
        """
        try:
            # Get historical price data from candles
            days_ago = datetime.now() - timedelta(days=days)
            timestamp_start = int(days_ago.timestamp() * 1000)

            price_data = (
                db.session.query(Candle.close)
                .filter(
                    and_(
                        Candle.symbol.in_(["BTC", "BTCUSDT", "BTC/USDT"]),
                        Candle.timestamp >= timestamp_start,
                    )
                )
                .order_by(Candle.timestamp)
                .all()
            )

            if not price_data or len(price_data) < 2:
                return self._empty_zscore()

            # Extract prices and clean data
            prices = [self.processor.safe_float(p[0]) for p in price_data if p[0]]
            prices = [p for p in prices if p > 0]

            if not prices:
                return self._empty_zscore()

            # Calculate statistics
            current_price = prices[-1]
            mean_price = np.mean(prices)
            std_dev = np.std(prices)
            min_price = np.min(prices)
            max_price = np.max(prices)

            # Calculate Z-Score
            zscore = (current_price - mean_price) / std_dev if std_dev > 0 else 0

            # Calculate percentile rank
            percentile_rank = (
                sum(1 for p in prices if p <= current_price) / len(prices)
            ) * 100

            # Determine market condition and signal
            market_condition = self._get_zscore_condition(zscore)
            signal = self._get_zscore_signal(zscore)

            return {
                "current_value": round(zscore, 4),
                "current_price": round(current_price, 2),
                "mean_price": round(mean_price, 2),
                "std_deviation": round(std_dev, 2),
                "min_price": round(min_price, 2),
                "max_price": round(max_price, 2),
                "period_days": days,
                "percentile_rank": round(percentile_rank, 2),
                "market_condition": market_condition,
                "signal": signal,
                "thresholds": {
                    "extremely_overbought": 3,
                    "overbought": 2,
                    "neutral_high": 1,
                    "neutral_low": -1,
                    "oversold": -2,
                    "extremely_oversold": -3,
                },
            }
        except Exception as e:
            print(f"Error calculating Z-Score: {str(e)}")
            return self._empty_zscore()

    def get_latest_timestamp(self) -> str:
        """Get the latest data timestamp."""
        try:
            latest = (
                db.session.query(Candle.timestamp)
                .order_by(desc(Candle.timestamp))
                .first()
            )

            if latest and latest[0]:
                return self.processor.timestamp_to_iso(latest[0])
            return datetime.now().isoformat()
        except Exception:
            return datetime.now().isoformat()

    # Helper methods
    def _get_mvrv_condition(self, mvrv: float) -> str:
        """Determine market condition based on MVRV."""
        if mvrv >= 30:
            return "Extremely Overheated"
        elif mvrv >= 20:
            return "Overheated"
        elif mvrv >= 10:
            return "Neutral to Warm"
        elif mvrv >= 5:
            return "Cool"
        else:
            return "Undervalued"

    def _get_mvrv_signal(self, mvrv: float, oi_change: float) -> str:
        """Generate trading signal based on MVRV and OI change."""
        if mvrv >= 30:
            return "Strong Sell - Market extremely overheated"
        elif mvrv >= 20:
            return "Sell - Consider taking profits"
        elif mvrv <= 5:
            return "Strong Buy - Market undervalued"
        elif mvrv <= 10:
            return "Buy - Good accumulation zone"
        else:
            if oi_change > 5:
                return "Neutral Bullish - OI increasing"
            elif oi_change < -5:
                return "Neutral Bearish - OI decreasing"
            else:
                return "Neutral - Wait for clearer signal"

    def _get_mvrv_note(self, mvrv: float) -> str:
        """Get explanatory note for MVRV value."""
        if mvrv >= 30:
            return "Market is extremely overheated. High risk of correction."
        elif mvrv >= 20:
            return "Market showing signs of overheating. Consider risk management."
        elif mvrv <= 5:
            return "Market appears undervalued. Potential accumulation opportunity."
        elif mvrv <= 10:
            return "Market in healthy accumulation zone."
        else:
            return "Market in neutral territory. Monitor for directional moves."

    def _get_zscore_condition(self, zscore: float) -> str:
        """Determine market condition based on Z-Score."""
        if zscore >= 3:
            return "Extremely Overbought"
        elif zscore >= 2:
            return "Overbought"
        elif zscore >= 1:
            return "Above Average"
        elif zscore >= -1:
            return "Normal Range"
        elif zscore >= -2:
            return "Below Average"
        elif zscore >= -3:
            return "Oversold"
        else:
            return "Extremely Oversold"

    def _get_zscore_signal(self, zscore: float) -> str:
        """Generate trading signal based on Z-Score."""
        if zscore >= 3:
            return "Strong Sell - Extremely overbought"
        elif zscore >= 2:
            return "Sell - Overbought conditions"
        elif zscore >= 1:
            return "Mild Sell - Above average prices"
        elif zscore >= -1:
            return "Neutral - Within normal range"
        elif zscore >= -2:
            return "Mild Buy - Below average prices"
        elif zscore >= -3:
            return "Buy - Oversold conditions"
        else:
            return "Strong Buy - Extremely oversold"

    def _empty_mvrv(self) -> Dict[str, Any]:
        """Return empty MVRV response."""
        return {
            "current_value": 0,
            "market_cap_usd": 0,
            "open_interest_usd": 0,
            "volume_change_24h": 0,
            "oi_change_24h": 0,
            "market_condition": "No Data",
            "signal": "No Data",
            "note": "Insufficient data for MVRV calculation",
            "thresholds": {
                "extremely_overheated": 30,
                "overheated": 20,
                "neutral": 10,
                "undervalued": 5,
            },
        }

    def _empty_zscore(self) -> Dict[str, Any]:
        """Return empty Z-Score response."""
        return {
            "current_value": 0,
            "current_price": 0,
            "mean_price": 0,
            "std_deviation": 0,
            "min_price": 0,
            "max_price": 0,
            "period_days": 0,
            "percentile_rank": 0,
            "market_condition": "No Data",
            "signal": "No Data",
            "thresholds": {
                "extremely_overbought": 3,
                "overbought": 2,
                "neutral_high": 1,
                "neutral_low": -1,
                "oversold": -2,
                "extremely_oversold": -3,
            },
        }
