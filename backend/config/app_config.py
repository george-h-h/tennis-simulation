import os
from flask import Flask
from flask_cors import CORS

class Config:
    """Application configuration."""

    # Database configuration
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_NAME = os.getenv('DB_NAME', 'tennis_simulation')
    DB_USER = os.getenv('DB_USER', 'george.hett')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_PORT = os.getenv('DB_PORT', '5432')

    # Flask configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'

def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for frontend integration
    CORS(app)

    # Register blueprints
    from backend.routes.player_routes import player_bp
    app.register_blueprint(player_bp, url_prefix='/api')

    return app
