"""
Routes Package
"""
from routes.auth_routes import auth_bp
from routes.booking_routes import booking_bp
from routes.quote_routes import quote_bp
from routes.contact_routes import contact_bp
from routes.admin_routes import admin_bp
from routes.package_routes import package_bp

__all__ = [
    'auth_bp',
    'booking_bp',
    'quote_bp',
    'contact_bp',
    'admin_bp',
    'package_bp'
]
