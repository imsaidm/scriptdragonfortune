from flask import Blueprint, jsonify, request
from app.services.holder_service import HolderDistributionService
from app.utils.helpers import ResponseFormatter

holder_bp = Blueprint("holder", __name__)
formatter = ResponseFormatter()


@holder_bp.route("/btc/holder-distribution", methods=["GET"])
def get_holder_distribution():
    """
    Endpoint 2: Get Long-Term vs Short-Term holder distribution analysis
    GET /api/v1/holder/btc/holder-distribution?include_trends=false
    """
    try:
        include_trends = request.args.get("include_trends", "false").lower() == "true"

        service = HolderDistributionService()
        distribution_data = service.get_holder_distribution()

        if include_trends:
            trends_data = service.get_holder_trends()
            distribution_data["trends"] = trends_data

        return jsonify(formatter.success_response(distribution_data)), 200

    except Exception as e:
        return jsonify(formatter.error_response(str(e))), 500


@holder_bp.route("/btc/holder-trends", methods=["GET"])
def get_holder_trends():
    """
    Endpoint 3: Get historical trends of holder distribution
    GET /api/v1/holder/btc/holder-trends?days=30&timeframe=24h
    """
    try:
        # Get and validate parameters
        days = request.args.get("days", 30, type=int)
        timeframe = request.args.get("timeframe", "24h")

        # Validate days
        if days <= 0 or days > 365:
            return (
                jsonify(formatter.error_response("Days must be between 1 and 365")),
                400,
            )

        # Validate timeframe
        valid_timeframes = ["1h", "4h", "24h"]
        if timeframe not in valid_timeframes:
            return (
                jsonify(
                    formatter.error_response(
                        f"Timeframe must be one of: {', '.join(valid_timeframes)}"
                    )
                ),
                400,
            )

        service = HolderDistributionService()
        trends_data = service.get_holder_trends(days=days, timeframe=timeframe)

        return jsonify(formatter.success_response(trends_data)), 200

    except Exception as e:
        return jsonify(formatter.error_response(str(e))), 500
