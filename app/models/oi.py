from app.utils.db import db


class OI(db.Model):
    """Model for Open Interest Exchange data from cg_oi_exchange_list."""

    __tablename__ = "cg_oi_exchange_list"

    exchange = db.Column(db.String(255), primary_key=True)
    symbol = db.Column(db.String(255), primary_key=True)
    open_interest_usd = db.Column(db.Float)
    open_interest_quantity = db.Column(db.Float)
    open_interest_change_percent_1h = db.Column(db.Float)
    open_interest_change_percent_4h = db.Column(db.Float)
    open_interest_change_percent_24h = db.Column(db.Float)
    open_interest_by_coin_margin = db.Column(db.Float)
    open_interest_by_stable_coin_margin = db.Column(db.Float)

    # Aliases for compatibility
    @property
    def oi_change_24h(self):
        return self.open_interest_change_percent_24h

    @property
    def volume_change_24h(self):
        return 0  # Default since we don't have this field


class FuturesMarket(db.Model):
    """Model for futures market data from cg_fut_coins_markets."""

    __tablename__ = "cg_fut_coins_markets"

    symbol = db.Column(db.String(255), primary_key=True)
    current_price = db.Column(db.Float)
    open_interest_usd = db.Column(db.Float)
    open_interest_quantity = db.Column(db.Float)
    volume_change_usd_24h = db.Column(db.Float)
    long_short_ratio_24h = db.Column(db.Float)
    long_volume_usd_24h = db.Column(db.Float)
    short_volume_usd_24h = db.Column(db.Float)
    price_change_percent_24h = db.Column(db.Float)
    open_interest_change_percent_24h = db.Column(db.Float)
