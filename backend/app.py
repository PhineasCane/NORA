from flask import Flask, jsonify
from flask_cors import CORS
from datetime import timedelta
import os
from dotenv import load_dotenv

load_dotenv()

# Set Google Application Credentials if provided in .env
google_creds = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
if google_creds:
    # Handle both absolute and relative paths
    if not os.path.isabs(google_creds):
        # If relative, make it relative to the backend directory
        backend_dir = os.path.dirname(os.path.abspath(__file__))
        google_creds = os.path.join(backend_dir, google_creds)
    
    if os.path.exists(google_creds):
        os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = google_creds
        print(f"✓ Google Application Credentials loaded from: {google_creds}")
    else:
        print(f"⚠ Warning: Google credentials file not found: {google_creds}")

def create_app():
    app = Flask(__name__)

    # --- Configuration ---
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    if not app.config['SQLALCHEMY_DATABASE_URI']:
        raise ValueError("DATABASE_URL not found in .env!")

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = os.getenv(
        'SECRET_KEY', 'dev-secret-key-change-in-production'
    )
    app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(hours=2)
    app.config['JSON_SORT_KEYS'] = False

    # --- CORS ---
    # Default to both common frontend ports
    default_origins = 'http://localhost:3000,http://localhost:5173,http://localhost:5174'
    allowed_origins = os.getenv('ALLOWED_ORIGINS', default_origins).split(',')
    CORS(app, resources={r"/api/*": {"origins": allowed_origins}}, supports_credentials=True)

    # --- Database ---
    from database.db import init_db
    init_db(app)

    # --- Routes ---
    from routes import register_routes
    register_routes(app)

    # --- Error Handlers ---
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500

    # --- Health check ---
    @app.route('/api/health', methods=['GET'])
    def health_check():
        from database.db import db
        from database.models import Conversation
        try:
            # Test database connection
            count = Conversation.query.count()
            return jsonify({
                'status': 'healthy',
                'message': 'NORA backend is running',
                'version': '1.0.0',
                'database': 'PostgreSQL',
                'database_connected': True,
                'conversations_count': count
            }), 200
        except Exception as e:
            return jsonify({
                'status': 'unhealthy',
                'message': 'NORA backend is running but database connection failed',
                'version': '1.0.0',
                'database': 'PostgreSQL',
                'database_connected': False,
                'error': str(e)
            }), 200

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
