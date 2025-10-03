import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from sqlalchemy import desc, and_
from app.models.lsr import GlobalAccountRatio, TopAccountRatio
from app.utils.db import db
from app.utils.helpers import DataProcessor, ResponseFormatter


class HolderDistributionService:
    """Service for analyzing holder distribution (LTH vs STH)."""

    def __init__(self):
        self.processor = DataProcessor()
        self.formatter = ResponseFormatter()

    def get_holder_distribution(self) -> Dict[str, Any]:
        """
        Get Long-Term Holder (LTH) vs Short-Term Holder (STH) distribution.
        Using Long/Short ratio data as proxy for holder behavior.
        """
        try:
            # Get latest global account ratio data for BTC
            latest_global = (
                db.session.query(GlobalAccountRatio)
                .filter(
                    and_(
                        GlobalAccountRatio.symbol.like("%BTC%"),
                        GlobalAccountRatio.timeframe == "24h",
                    )
                )
                .order_by(desc(GlobalAccountRatio.time))
                .first()
            )

            # Get latest top account ratio data
            latest_top = (
                db.session.query(TopAccountRatio)
                .filter(
                    and_(
                        TopAccountRatio.symbol.like("%BTC%"),
                        TopAccountRatio.timeframe == "24h",
                    )
                )
                .order_by(desc(TopAccountRatio.time))
                .first()
            )

            # Calculate distribution metrics
            global_data = self._process_global_ratio(latest_global)
            top_data = self._process_top_ratio(latest_top)

            # Analyze market sentiment
            sentiment = self._analyze_sentiment(global_data, top_data)

            # Get timestamps for both data sources
            timestamps = {
                "global": self._get_timestamp(latest_global),
                "top": self._get_timestamp(latest_top),
                "latest": self._get_latest_timestamp(latest_global, latest_top),
            }

            return {
                "global_accounts": global_data,
                "top_accounts": top_data,
                "sentiment_analysis": sentiment,
                "timestamps": timestamps,
            }

        except Exception as e:
            raise Exception(f"Error getting holder distribution: {str(e)}")

    def get_holder_trends(
        self, days: int = 30, timeframe: str = "24h"
    ) -> Dict[str, Any]:
        """
        Get historical trends of holder distribution.

        Args:
            days: Number of days to look back (default: 30)
            timeframe: Timeframe for data ('24h', '4h', '1h')
        """
        try:
            # Validate parameters
            if days <= 0 or days > 365:
                raise ValueError("Days must be between 1 and 365")

            valid_timeframes = ["1h", "4h", "24h"]
            if timeframe not in valid_timeframes:
                raise ValueError(
                    f"Timeframe must be one of: {', '.join(valid_timeframes)}"
                )

            # Calculate timestamp for days ago
            days_ago = datetime.now() - timedelta(days=days)
            timestamp_start = int(days_ago.timestamp() * 1000)

            # Query historical global ratios
            historical_data = (
                db.session.query(
                    GlobalAccountRatio.time,
                    GlobalAccountRatio.global_account_long_percent,
                    GlobalAccountRatio.global_account_short_percent,
                    GlobalAccountRatio.global_account_long_short_ratio,
                )
                .filter(
                    and_(
                        GlobalAccountRatio.symbol.like("%BTC%"),
                        GlobalAccountRatio.timeframe == timeframe,
                        GlobalAccountRatio.time >= timestamp_start,
                    )
                )
                .order_by(GlobalAccountRatio.time)
                .all()
            )

            if not historical_data:
                return self._empty_trends_response(days, timeframe)

            # Process trends using DataProcessor
            timestamps = []
            long_percentages = []
            short_percentages = []
            ratios = []

            for data in historical_data:
                if data[0]:  # Check if timestamp exists
                    timestamps.append(self.processor.timestamp_to_iso(data[0]))
                    long_percentages.append(self.processor.safe_float(data[1]))
                    short_percentages.append(self.processor.safe_float(data[2]))
                    ratios.append(self.processor.safe_float(data[3]))

            # Use DataProcessor for statistics and trend
            statistics = self.processor.calculate_statistics(ratios)
            trend_direction = self.processor.calculate_trend(ratios)

            return {
                "parameters": {"days": days, "timeframe": timeframe},
                "timestamps": timestamps,
                "long_holder_percentages": long_percentages,
                "short_holder_percentages": short_percentages,
                "long_short_ratios": ratios,
                "trend_analysis": {
                    "direction": trend_direction,
                    "current_ratio": ratios[-1] if ratios else 0,
                    "average_ratio": statistics["mean"],
                    "volatility": statistics["std"],
                    "min_ratio": statistics["min"],
                    "max_ratio": statistics["max"],
                    "data_points": statistics["count"],
                },
                "period": {
                    "start": timestamps[0] if timestamps else None,
                    "end": timestamps[-1] if timestamps else None,
                },
            }

        except ValueError as ve:
            raise Exception(f"Invalid parameters: {str(ve)}")
        except Exception as e:
            raise Exception(f"Error getting holder trends: {str(e)}")

    # Helper methods
    def _process_global_ratio(self, data) -> Dict[str, Any]:
        """Process global account ratio data."""
        if not data:
            return {
                "long_percent": 0,
                "short_percent": 0,
                "ratio": 0,
                "dominance": "No Data",
                "exchange": "N/A",
            }

        long_pct = self.processor.safe_float(data.global_account_long_percent)
        short_pct = self.processor.safe_float(data.global_account_short_percent)
        ratio = self.processor.safe_float(data.global_account_long_short_ratio)

        return {
            "long_percent": round(long_pct, 2),
            "short_percent": round(short_pct, 2),
            "ratio": round(ratio, 4),
            "dominance": self._get_dominance_level(ratio),
            "exchange": data.exchange if data and data.exchange else "N/A",
        }

    def _process_top_ratio(self, data) -> Dict[str, Any]:
        """Process top account ratio data."""
        if not data:
            return {
                "long_percent": 0,
                "short_percent": 0,
                "ratio": 0,
                "whale_sentiment": "No Data",
                "exchange": "N/A",
            }

        long_pct = self.processor.safe_float(data.top_account_long_percent)
        short_pct = self.processor.safe_float(data.top_account_short_percent)
        ratio = self.processor.safe_float(data.top_account_long_short_ratio)

        return {
            "long_percent": round(long_pct, 2),
            "short_percent": round(short_pct, 2),
            "ratio": round(ratio, 4),
            "whale_sentiment": self._get_whale_sentiment(ratio),
            "exchange": data.exchange if data and data.exchange else "N/A",
        }

    def _analyze_sentiment(self, global_data: Dict, top_data: Dict) -> Dict[str, Any]:
        """Analyze overall market sentiment based on holder distribution."""
        global_ratio = global_data.get("ratio", 0)
        top_ratio = top_data.get("ratio", 0)

        # Skip analysis if no data
        if global_ratio == 0 and top_ratio == 0:
            return {
                "overall_sentiment": "No Data",
                "confidence": "None",
                "retail_whale_divergence": 0,
                "interpretation": "Insufficient data for analysis",
            }

        # Calculate divergence
        divergence = abs(global_ratio - top_ratio)

        # Determine sentiment
        sentiment, confidence = self._determine_sentiment(
            global_ratio, top_ratio, divergence
        )

        return {
            "overall_sentiment": sentiment,
            "confidence": confidence,
            "retail_whale_divergence": round(divergence, 4),
            "interpretation": self._get_interpretation(global_ratio, top_ratio),
        }

    def _determine_sentiment(
        self, global_ratio: float, top_ratio: float, divergence: float
    ) -> tuple:
        """Determine overall sentiment and confidence level."""
        sentiment_rules = [
            (lambda g, t, d: g > 1.3 and t > 1.3, ("Strong Bullish Consensus", "High")),
            (lambda g, t, d: g < 0.7 and t < 0.7, ("Strong Bearish Consensus", "High")),
            (lambda g, t, d: d > 0.5, ("Market Divergence", "Low")),
            (lambda g, t, d: g > 1.0 and t > 1.0, ("Bullish Bias", "Medium")),
            (lambda g, t, d: g < 1.0 and t < 1.0, ("Bearish Bias", "Medium")),
        ]

        for condition, result in sentiment_rules:
            if condition(global_ratio, top_ratio, divergence):
                return result

        return ("Mixed Sentiment", "Medium")

    def _get_dominance_level(self, ratio: float) -> str:
        """Get dominance level based on ratio."""
        levels = [
            (1.5, "Strong Long Dominance"),
            (1.2, "Long Dominance"),
            (0.8, "Neutral"),
            (0.5, "Short Dominance"),
            (0, "Strong Short Dominance"),
        ]

        if ratio == 0:
            return "No Data"

        for threshold, level in levels:
            if ratio > threshold:
                return level
        return "Strong Short Dominance"

    def _get_whale_sentiment(self, ratio: float) -> str:
        """Get whale sentiment based on ratio."""
        sentiments = [
            (1.5, "Whales Bullish"),
            (1.2, "Whales Slightly Bullish"),
            (0.8, "Whales Neutral"),
            (0.5, "Whales Slightly Bearish"),
            (0, "Whales Bearish"),
        ]

        if ratio == 0:
            return "No Data"

        for threshold, sentiment in sentiments:
            if ratio > threshold:
                return sentiment
        return "Whales Bearish"

    def _get_interpretation(self, global_ratio: float, top_ratio: float) -> str:
        """Get human-readable interpretation of the data."""
        interpretations = [
            (lambda g, t: g == 0 and t == 0, "No data available for interpretation"),
            (
                lambda g, t: g > t + 0.3,
                "Retail traders are more bullish than whales - potential top signal",
            ),
            (
                lambda g, t: t > g + 0.3,
                "Whales are more bullish than retail - smart money accumulating",
            ),
            (
                lambda g, t: g > 1.5 and t > 1.5,
                "Both retail and whales are heavily long - market euphoria",
            ),
            (
                lambda g, t: g < 0.5 and t < 0.5,
                "Both retail and whales are heavily short - market capitulation",
            ),
        ]

        for condition, interpretation in interpretations:
            if condition(global_ratio, top_ratio):
                return interpretation

        return "Balanced market with no clear directional bias"

    def _get_timestamp(self, data) -> Optional[str]:
        """Convert timestamp to ISO format with proper error handling."""
        if not data or not hasattr(data, "time") or not data.time:
            return None
        return self.processor.timestamp_to_iso(data.time)

    def _get_latest_timestamp(self, *data_sources) -> Optional[str]:
        """Get the most recent timestamp from multiple data sources."""
        timestamps = []
        for data in data_sources:
            if data and hasattr(data, "time") and data.time:
                timestamps.append(data.time)

        if timestamps:
            return self.processor.timestamp_to_iso(max(timestamps))
        return None

    def _empty_trends_response(
        self, days: int = 30, timeframe: str = "24h"
    ) -> Dict[str, Any]:
        """Return empty trends response with parameters."""
        return {
            "parameters": {"days": days, "timeframe": timeframe},
            "timestamps": [],
            "long_holder_percentages": [],
            "short_holder_percentages": [],
            "long_short_ratios": [],
            "trend_analysis": {
                "direction": "No Data",
                "current_ratio": 0,
                "average_ratio": 0,
                "volatility": 0,
                "min_ratio": 0,
                "max_ratio": 0,
                "data_points": 0,
            },
            "period": {"start": None, "end": None},
        }
