from flask import Flask, render_template, send_from_directory, g
from flask_cors import CORS
from backend.routes.player_routes import player_bp
from backend.routes.match_routes import match_bp
from backend.routes.tiebreak_routes import tiebreak_bp
from backend.config.database import DatabaseConfig
import os
import atexit

# Create Flask application with optimized configuration
app = Flask(__name__, template_folder='frontend')

# Configure Flask for better performance
app.config.update(
    JSON_SORT_KEYS=False,  # Don't sort JSON keys (faster JSON serialization)
    JSONIFY_PRETTYPRINT_REGULAR=False,  # Disable pretty printing for smaller responses
    SEND_FILE_MAX_AGE_DEFAULT=31536000,  # Cache static files for 1 year
    PROPAGATE_EXCEPTIONS=True,  # Better error handling
)

# Enable CORS for frontend-backend communication
CORS(app,
     origins=["http://localhost:5000", "http://127.0.0.1:5000", "http://localhost:5001", "http://127.0.0.1:5001"],  # Restrict CORS origins
     methods=["GET", "POST", "PUT", "DELETE"],  # Only allow necessary methods
     allow_headers=["Content-Type", "Authorization"]
)

# Initialize database connection pool - modern Flask approach
def initialize_database():
    """Initialize database connection pool."""
    try:
        DatabaseConfig()  # This will initialize the singleton connection pool
        print("Database connection pool initialized successfully")
    except Exception as e:
        print(f"Failed to initialize database: {e}")
        raise

# Initialize database on app startup
with app.app_context():
    initialize_database()

# Clean up database connections on shutdown
def cleanup_database():
    """Clean up database connections on app shutdown."""
    try:
        db_config = DatabaseConfig()
        db_config.close_all_connections()
        print("Database connections closed")
    except Exception as e:
        print(f"Error closing database connections: {e}")

atexit.register(cleanup_database)

# Register blueprints
app.register_blueprint(player_bp, url_prefix='/api')
app.register_blueprint(match_bp, url_prefix='/api')
app.register_blueprint(tiebreak_bp, url_prefix='/api')

# Serve the frontend with caching headers
@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/players')
def players():
    return render_template('players.html')

@app.route('/matches')
def matches():
    return render_template('matches.html')

# Legacy route for backward compatibility
@app.route('/legacy')
def legacy():
    return render_template('index.html')

# Serve static files with aggressive caching
@app.route('/css/<path:filename>')
def serve_css(filename):
    response = send_from_directory('frontend/css', filename)
    response.cache_control.max_age = 31536000  # Cache for 1 year
    response.cache_control.public = True
    return response

@app.route('/js/<path:filename>')
def serve_js(filename):
    response = send_from_directory('frontend/js', filename)
    response.cache_control.max_age = 31536000  # Cache for 1 year
    response.cache_control.public = True
    return response

@app.route('/js/components/<path:filename>')
def serve_js_components(filename):
    response = send_from_directory('frontend/js/components', filename)
    response.cache_control.max_age = 31536000
    response.cache_control.public = True
    return response

@app.route('/js/services/<path:filename>')
def serve_js_services(filename):
    response = send_from_directory('frontend/js/services', filename)
    response.cache_control.max_age = 31536000
    response.cache_control.public = True
    return response

@app.route('/js/data/<path:filename>')
def serve_js_data(filename):
    response = send_from_directory('frontend/js/data', filename)
    response.cache_control.max_age = 31536000
    response.cache_control.public = True
    return response

# Health check endpoint for monitoring
@app.route('/api/health')
def health_check():
    """Health check endpoint to verify API is working."""
    try:
        # Test database connection
        db_config = DatabaseConfig()
        connection = db_config.get_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        db_config.return_connection(connection)

        return {
            'status': 'healthy',
            'database': 'connected',
            'message': 'API is working correctly'
        }, 200
    except Exception as e:
        return {
            'status': 'unhealthy',
            'database': 'disconnected',
            'error': str(e)
        }, 500

# Error handlers for better error responses
@app.errorhandler(404)
def not_found(error):
    return {
        'success': False,
        'error': 'Resource not found'
    }, 404

@app.errorhandler(500)
def internal_error(error):
    return {
        'success': False,
        'error': 'Internal server error'
    }, 500

@app.errorhandler(400)
def bad_request(error):
    return {
        'success': False,
        'error': 'Bad request'
    }, 400

if __name__ == '__main__':
    # Development server configuration
    app.run(
        host='127.0.0.1',
        port=5001,  # Different port to avoid conflicts
        debug=False,  # Disable debug mode for better performance
        threaded=True,  # Enable threading for concurrent requests
        use_reloader=False  # Disable auto-reload for stability
    )
