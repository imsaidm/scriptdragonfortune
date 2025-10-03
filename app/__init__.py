from flask import Flask
from flask_cors import CORS
from app.config import Config
from app.utils.db import db


def create_app():
    """Create and configure Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize database connection
    db.init_app(app)
    
    # Enable CORS for all routes
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    
    # Register blueprints
    from app.routes.valuation import valuation_bp
    from app.routes.holder import holder_bp
    from app.routes.netflow import netflow_bp
    
    # Register all blueprints with URL prefix
    app.register_blueprint(valuation_bp, url_prefix='/api/v1/valuation')
    app.register_blueprint(holder_bp, url_prefix='/api/v1/holder')
    app.register_blueprint(netflow_bp, url_prefix='/api/v1/netflow')
    
    # Add global error handlers
    @app.errorhandler(404)
    def not_found(error):
        return {"success": False, "error": "Endpoint not found"}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return {"success": False, "error": "Internal server error"}, 500
    
    # Add health check at root
    @app.route('/')
    def index():
        return {
            "status": "running",
            "api_version": "1.0",
            "endpoints": [
                "/api/v1/valuation/btc/valuation",
                "/api/v1/holder/btc/holder-distribution",
                "/api/v1/holder/btc/holder-trends",
                "/api/v1/netflow/exchange/netflow",
                "/api/v1/netflow/exchange/netflow-trends"
            ]
        }
    
    @app.route('/health')
    def health():
        try:
            from sqlalchemy import text
            db.session.execute(text('SELECT 1'))
            db.session.commit()
            return {"status": "healthy", "database": "connected"}, 200
        except Exception as e:
            return {"status": "unhealthy", "database": "error", "error": str(e)}, 503
    
    return app