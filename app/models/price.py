from app.utils.db import db


class Price(db.Model):
    """Model for price data from ts_price table."""

    __tablename__ = "ts_price"

    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(50))
    price = db.Column(db.Float)
    volume_24h = db.Column(db.Float)
    change_24h = db.Column(db.Float)
    market_cap = db.Column(db.Float)
    timestamp = db.Column(db.BigInteger)
