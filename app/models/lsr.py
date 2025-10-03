from app.utils.db import db


class GlobalAccountRatio(db.Model):
    """Model for Global Account Ratio from cg_lsr_global_account_ratio."""

    __tablename__ = "cg_lsr_global_account_ratio"

    exchange = db.Column(db.String(255), primary_key=True)
    symbol = db.Column(db.String(255), primary_key=True)
    timeframe = db.Column(db.String(255), primary_key=True)
    time = db.Column(db.BigInteger, primary_key=True)
    base_symbol = db.Column(db.String(255))
    global_account_long_percent = db.Column(db.Float)
    global_account_long_short_ratio = db.Column(db.Float)
    global_account_short_percent = db.Column(db.Float)


class TopAccountRatio(db.Model):
    """Model for Top Account Ratio from cg_lsr_top_account_ratio_history."""

    __tablename__ = "cg_lsr_top_account_ratio_history"

    exchange = db.Column(db.String(255), primary_key=True)
    symbol = db.Column(db.String(255), primary_key=True)
    timeframe = db.Column(db.String(255), primary_key=True)
    time = db.Column(db.BigInteger, primary_key=True)
    base_symbol = db.Column(db.String(255))
    top_account_long_percent = db.Column(db.Float)
    top_account_long_short_ratio = db.Column(db.Float)
    top_account_short_percent = db.Column(db.Float)


class TopPositionRatio(db.Model):
    """Model for Top Position Ratio from cg_lsr_top_position_ratio_history."""

    __tablename__ = "cg_lsr_top_position_ratio_history"

    exchange = db.Column(db.String(255), primary_key=True)
    symbol = db.Column(db.String(255), primary_key=True)
    timeframe = db.Column(db.String(255), primary_key=True)
    time = db.Column(db.BigInteger, primary_key=True)
    base_symbol = db.Column(db.String(255))
    top_position_long_percent = db.Column(db.Float)
    top_position_long_short_ratio = db.Column(db.Float)
    top_position_short_percent = db.Column(db.Float)
