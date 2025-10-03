from app.utils.db import db


class ETFFlow(db.Model):
    """Model for ETF flow data from ts_etf_flow table."""

    __tablename__ = "ts_etf_flow"

    id = db.Column(db.Integer, primary_key=True)
    etf_name = db.Column(db.String(100))
    ticker = db.Column(db.String(20))
    inflow_usd = db.Column(db.Float)
    outflow_usd = db.Column(db.Float)
    netflow_usd = db.Column(db.Float)
    btc_holdings = db.Column(db.Float)
    timestamp = db.Column(db.BigInteger)
