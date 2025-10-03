from app.utils.db import db


class Candle(db.Model):
    """Model for candle/market data from ts_candles table."""

    __tablename__ = "ts_candles"

    id = db.Column(db.BigInteger, primary_key=True)
    exchange = db.Column(db.String(50))
    symbol = db.Column(db.String(50))
    timeframe = db.Column(db.String(20))
    open = db.Column(db.Float)
    high = db.Column(db.Float)
    low = db.Column(db.Float)
    close = db.Column(db.Float)
    volume = db.Column(db.Float)
    buyVolume = db.Column(db.Float)
    sellVolume = db.Column(db.Float)
    timestamp = db.Column(db.BigInteger)
    dateTime = db.Column(db.String(50))


# Alias for compatibility
Market = Candle
