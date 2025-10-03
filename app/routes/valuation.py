from flask import Blueprint, jsonify, request
from app.services.valuation_service import ValuationService
from app.utils.helpers import ResponseFormatter

valuation_bp = Blueprint("valuation", __name__)
formatter = ResponseFormatter()


@valuation_bp.route("/btc/valuation", methods=["GET"])
def get_btc_valuation():
    """
    Endpoint 1: Get BTC valuation metrics (MVRV & Z-Score)
    GET /api/v1/valuation/btc/valuation?days=30
    """
    try:
        days = request.args.get("days", 30, type=int)

        # Validate input
        if days <= 0 or days > 365:
            return (
                jsonify(formatter.error_response("Days must be between 1 and 365")),
                400,
            )

        service = ValuationService()

        # Get both metrics
        mvrv_data = service.calculate_mvrv()
        zscore_data = service.calculate_zscore(days=days)

        response_data = {
            "mvrv": mvrv_data,
            "zscore": zscore_data,
            "timestamp": service.get_latest_timestamp(),
        }

        return jsonify(formatter.success_response(response_data)), 200

    except Exception as e:
        return jsonify(formatter.error_response(str(e))), 500
