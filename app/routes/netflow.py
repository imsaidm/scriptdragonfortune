from flask import Blueprint, jsonify, request
from app.services.netflow_service import NetflowService
from app.utils.helpers import ResponseFormatter

netflow_bp = Blueprint("netflow", __name__)
formatter = ResponseFormatter()


@netflow_bp.route("/exchange/netflow", methods=["GET"])
def get_exchange_netflow():
    """
    Endpoint 4: Get exchange netflow analysis (BTC & Stablecoins)
    GET /api/v1/netflow/exchange/netflow?days=7
    """
    try:
        # Get and validate parameters
        days = request.args.get("days", 7, type=int)

        if days <= 0 or days > 90:
            return (
                jsonify(formatter.error_response("Days must be between 1 and 90")),
                400,
            )

        service = NetflowService()
        netflow_data = service.get_exchange_netflow(days=days)

        return jsonify(formatter.success_response(netflow_data)), 200

    except Exception as e:
        return jsonify(formatter.error_response(str(e))), 500


@netflow_bp.route("/exchange/netflow-trends", methods=["GET"])
def get_netflow_trends():
    """
    Endpoint 5: Get historical netflow trends for specific asset
    GET /api/v1/netflow/exchange/netflow-trends?symbol=BTC&days=30
    """
    try:
        # Get and validate parameters
        symbol = request.args.get("symbol", "BTC").upper()
        days = request.args.get("days", 30, type=int)

        # Validate symbol
        valid_symbols = ["BTC", "USDT", "USDC", "DAI", "BUSD"]
        if symbol not in valid_symbols:
            return (
                jsonify(
                    formatter.error_response(
                        f"Symbol must be one of: {', '.join(valid_symbols)}"
                    )
                ),
                400,
            )

        # Validate days
        if days <= 0 or days > 90:
            return (
                jsonify(formatter.error_response("Days must be between 1 and 90")),
                400,
            )

        service = NetflowService()
        trends_data = service.get_netflow_trends(symbol=symbol, days=days)

        return jsonify(formatter.success_response(trends_data)), 200

    except Exception as e:
        return jsonify(formatter.error_response(str(e))), 500
