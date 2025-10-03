from datetime import datetime
from typing import Any, Optional, List, Dict
import numpy as np


class DataProcessor:
    """Shared data processing utilities."""

    @staticmethod
    def safe_float(value: Any, default: float = 0) -> float:
        """Safely convert value to float with default."""
        if value is None:
            return default
        try:
            return float(value)
        except (ValueError, TypeError):
            return default

    @staticmethod
    def timestamp_to_iso(timestamp: int) -> Optional[str]:
        """Convert millisecond timestamp to ISO format string."""
        if not timestamp:
            return None

        try:
            dt = datetime.fromtimestamp(timestamp / 1000)
            return dt.isoformat()
        except (ValueError, TypeError, OSError):
            return None

    @staticmethod
    def calculate_statistics(data: List[float]) -> Dict[str, float]:
        """Calculate basic statistics for a dataset."""
        if not data:
            return {"mean": 0, "median": 0, "std": 0, "min": 0, "max": 0, "count": 0}

        valid_data = [d for d in data if d is not None and d != 0]
        if not valid_data:
            return {"mean": 0, "median": 0, "std": 0, "min": 0, "max": 0, "count": 0}

        return {
            "mean": round(float(np.mean(valid_data)), 4),
            "median": round(float(np.median(valid_data)), 4),
            "std": round(float(np.std(valid_data)), 4),
            "min": round(float(np.min(valid_data)), 4),
            "max": round(float(np.max(valid_data)), 4),
            "count": len(valid_data),
        }

    @staticmethod
    def calculate_trend(data: List[float], window: int = 5) -> str:
        """Calculate trend direction from data series."""
        if len(data) < 2:
            return "Insufficient Data"

        valid_data = [d for d in data if d is not None and d > 0]
        if len(valid_data) < 2:
            return "Insufficient Valid Data"

        # Calculate moving averages
        recent_avg = (
            np.mean(valid_data[-window:])
            if len(valid_data) >= window
            else np.mean(valid_data)
        )
        older_avg = (
            np.mean(valid_data[:-window]) if len(valid_data) > window else valid_data[0]
        )

        if older_avg == 0:
            return "Insufficient Data"

        pct_change = ((recent_avg - older_avg) / older_avg) * 100

        if pct_change > 10:
            return "Strong Uptrend"
        elif pct_change > 2:
            return "Uptrend"
        elif pct_change < -10:
            return "Strong Downtrend"
        elif pct_change < -2:
            return "Downtrend"
        else:
            return "Sideways"


class ResponseFormatter:
    """Standardized response formatting."""

    @staticmethod
    def empty_response(service: str) -> Dict[str, Any]:
        """Create empty response structure."""
        return {
            "status": "no_data",
            "message": f"No data available for {service}",
            "data": None,
        }

    @staticmethod
    def error_response(error: str) -> Dict[str, Any]:
        """Create error response structure."""
        return {"success": False, "error": str(error), "data": None}

    @staticmethod
    def success_response(data: Any) -> Dict[str, Any]:
        """Create success response structure."""
        return {"success": True, "data": data, "error": None}
