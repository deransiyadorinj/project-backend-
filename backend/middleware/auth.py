"""
JWT Authentication Middleware
"""
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app
from models.user import User, Admin


def generate_token(user_id, user_type='user', expires_in_hours=1):
    """Generate JWT access token"""
    payload = {
        'user_id': user_id,
        'user_type': user_type,  # 'user' or 'admin'
        'exp': datetime.utcnow() + timedelta(hours=expires_in_hours),
        'iat': datetime.utcnow()
    }
    token = jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')
    return token


def generate_refresh_token(user_id, user_type='user'):
    """Generate JWT refresh token"""
    payload = {
        'user_id': user_id,
        'user_type': user_type,
        'exp': datetime.utcnow() + timedelta(days=30),
        'iat': datetime.utcnow(),
        'type': 'refresh'
    }
    token = jwt.encode(payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')
    return token


def verify_token(token):
    """Verify and decode JWT token"""
    try:
        payload = jwt.decode(token, current_app.config['JWT_SECRET_KEY'], algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        return None  # Token expired
    except jwt.InvalidTokenError:
        return None  # Invalid token


def get_current_user():
    """Get current user from token"""
    token = None

    # Check Authorization header
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]

    # Check cookies as fallback
    if not token:
        token = request.cookies.get('access_token')

    if not token:
        return None

    payload = verify_token(token)
    if not payload:
        return None

    user_type = payload.get('user_type')
    user_id = payload.get('user_id')

    if user_type == 'admin':
        user = Admin.query.get(user_id)
    else:
        user = User.query.get(user_id)

    return user


def token_required(f):
    """Decorator to require valid JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()

        if not user:
            return jsonify({
                'success': False,
                'message': 'Authentication required. Please login.',
                'error': 'UNAUTHORIZED'
            }), 401

        if not user.is_active:
            return jsonify({
                'success': False,
                'message': 'Account is deactivated. Please contact support.',
                'error': 'ACCOUNT_INACTIVE'
            }), 403

        # Add user to request context
        request.current_user = user
        request.user_type = 'admin' if isinstance(user, Admin) else 'user'

        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    """Decorator to require admin JWT token"""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()

        if not user:
            return jsonify({
                'success': False,
                'message': 'Authentication required. Please login.',
                'error': 'UNAUTHORIZED'
            }), 401

        if not isinstance(user, Admin):
            return jsonify({
                'success': False,
                'message': 'Admin access required.',
                'error': 'FORBIDDEN'
            }), 403

        if not user.is_active:
            return jsonify({
                'success': False,
                'message': 'Admin account is deactivated.',
                'error': 'ACCOUNT_INACTIVE'
            }), 403

        request.current_user = user
        request.user_type = 'admin'

        return f(*args, **kwargs)

    return decorated


def optional_auth(f):
    """Decorator for optional authentication (user may or may not be logged in)"""
    @wraps(f)
    def decorated(*args, **kwargs):
        user = get_current_user()
        request.current_user = user
        request.user_type = 'admin' if isinstance(user, Admin) else 'user' if user else None
        return f(*args, **kwargs)

    return decorated
