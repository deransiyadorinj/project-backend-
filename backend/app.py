"""
Tamil Ji Holidays - Flask Backend Application
Madurai Tamil Ji Holidays Travel Agency Backend API

Author: Tamil Ji Holidays
Version: 1.0.0
"""
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_mail import Mail
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Import configuration
from config import get_config

# Import models
from models import db
from models.user import User, Admin
from models.booking import TourBooking, VehicleBooking
from models.inquiry import QuoteRequest, ContactMessage
from models.package import TourPackage

# Import routes
from routes import auth_bp, booking_bp, quote_bp, contact_bp, admin_bp, package_bp

# Import middleware
from middleware.errors import register_error_handlers

# Import utils
from utils.email_service import init_mail


def create_app(config_name=None):
    """Application factory"""
    app = Flask(__name__)

    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    config = get_config(config_name)
    app.config.from_object(config)

    # Initialize extensions
    db.init_app(app)

    # CORS configuration
    CORS(app, resources={
        r"/api/*": {
            "origins": config.CORS_ORIGINS,
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
            "supports_credentials": True
        },
        r"/*": {
            "origins": config.CORS_ORIGINS,
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "X-Requested-With"],
            "supports_credentials": True
        }
    })

    # Initialize mail
    init_mail(app)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(booking_bp)
    app.register_blueprint(quote_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(package_bp)

    # Register error handlers
    register_error_handlers(app)

    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            'success': True,
            'message': 'Tamil Ji Holidays API is running',
            'version': '1.0.0'
        })

    # Admin Dashboard Page
    @app.route('/admin', methods=['GET'])
    @app.route('/admin.html', methods=['GET'])
    def admin_page():
        workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        backend_dir = os.path.abspath(os.path.dirname(__file__))
        if os.path.exists(os.path.join(workspace_dir, 'admin.html')):
            return send_from_directory(workspace_dir, 'admin.html')
        elif os.path.exists(os.path.join(backend_dir, 'admin.html')):
            return send_from_directory(backend_dir, 'admin.html')
        return "Admin page not found", 404

    # Serve frontend API script
    @app.route('/frontend-api.js', methods=['GET'])
    def serve_frontend_api():
        workspace_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        if os.path.exists(os.path.join(workspace_dir, 'frontend-api.js')):
            return send_from_directory(workspace_dir, 'frontend-api.js', mimetype='application/javascript')
        return "Not found", 404

    # API info endpoint
    @app.route('/api', methods=['GET'])
    def api_info():
        return jsonify({
            'success': True,
            'message': 'Tamil Ji Holidays API',
            'version': '1.0.0',
            'documentation': '/api/docs',
            'endpoints': {
                'auth': {
                    'register': 'POST /api/auth/register',
                    'login': 'POST /api/auth/login',
                    'admin_login': 'POST /api/auth/admin/login',
                    'logout': 'POST /api/auth/logout',
                    'profile': 'GET /api/auth/profile',
                    'refresh': 'POST /api/auth/refresh'
                },
                'tour_bookings': {
                    'create': 'POST /api/tour-bookings',
                    'list': 'GET /api/tour-bookings',
                    'get': 'GET /api/tour-bookings/<id>',
                    'cancel': 'POST /api/tour-bookings/<id>/cancel'
                },
                'vehicle_bookings': {
                    'create': 'POST /api/vehicle-bookings',
                    'list': 'GET /api/vehicle-bookings',
                    'get': 'GET /api/vehicle-bookings/<id>',
                    'cancel': 'POST /api/vehicle-bookings/<id>/cancel'
                },
                'quotes': {
                    'create': 'POST /api/quotes',
                    'list': 'GET /api/quotes (admin)',
                    'update': 'PUT /api/quotes/<id> (admin)'
                },
                'contact': {
                    'submit': 'POST /api/contact',
                    'list': 'GET /api/contact (admin)',
                    'reply': 'POST /api/contact/<id>/reply (admin)'
                },
                'packages': {
                    'list': 'GET /api/packages',
                    'featured': 'GET /api/packages/featured',
                    'get': 'GET /api/packages/<id>',
                    'create': 'POST /api/packages (admin)',
                    'update': 'PUT /api/packages/<id> (admin)'
                },
                'admin': {
                    'dashboard': 'GET /api/admin/dashboard',
                    'users': 'GET /api/admin/users',
                    'bookings': 'GET /api/admin/bookings',
                    'staff': 'GET /api/admin/staff'
                }
            }
        })

    # Create database tables
    with app.app_context():
        try:
            db.create_all()
            app.logger.info('Database tables created successfully')
        except Exception as e:
            app.logger.error(f'Error creating database tables: {str(e)}')

    return app


# Create application instance
app = create_app()


if __name__ == '__main__':
    # Get port from environment or default to 5000
    port = int(os.environ.get('PORT', 5000))

    # Run the application
    app.run(
        host='0.0.0.0',
        port=port,
        debug=app.config.get('DEBUG', False)
    )
