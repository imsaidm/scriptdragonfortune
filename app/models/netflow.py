from app.utils.db import db


class MarketFlow(db.Model):
    """Model for market flow data (using ts_trades for flow analysis)."""

    __tablename__ = "ts_trades"

    id = db.Column(db.Integer, primary_key=True)
    seq = db.Column(db.String(50))
    trade_id = db.Column(db.BigInteger)
    price = db.Column(db.Float)
    amount = db.Column(db.Float)
    timestamp_unix = db.Column(db.BigInteger)
    timestamp_str = db.Column(db.String(50))
    symbol = db.Column(db.String(50))
    exchange = db.Column(db.String(50))
