"""
Authentication Routes
"""
from flask import Blueprint
from controllers.auth_controller import AuthController
from middleware.auth import token_required

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/register', methods=['POST'])
def register():
    """Register new user

    Request Body:
        {
            "full_name": "John Doe",
            "email": "john@example.com",
            "phone": "9876543210",
            "password": "password123"
        }

    Response:
        {
            "success": true,
            "message": "Registration successful",
            "data": {
                "user": {...},
                "access_token": "...",
                "refresh_token": "..."
            }
        }
    """
    return AuthController.register()


@auth_bp.route('/login', methods=['POST'])
def login():
    """User login

    Request Body:
        {
            "email": "john@example.com",
            "password": "password123"
        }

    OR

        {
            "phone": "9876543210",
            "password": "password123"
        }

    Response:
        {
            "success": true,
            "message": "Login successful",
            "data": {
                "user": {...},
                "access_token": "...",
                "refresh_token": "..."
            }
        }
    """
    return AuthController.login()


@auth_bp.route('/admin/login', methods=['POST'])
def admin_login():
    """Admin login

    Request Body:
        {
            "email": "admin@tamiljiholidays.com",
            "password": "admin123"
        }

    Response:
        {
            "success": true,
            "message": "Admin login successful",
            "data": {
                "admin": {...},
                "access_token": "...",
                "refresh_token": "..."
            }
        }
    """
    return AuthController.admin_login()


@auth_bp.route('/logout', methods=['POST'])
def logout():
    """User logout

    Response:
        {
            "success": true,
            "message": "Logged out successfully"
        }
    """
    return AuthController.logout()


@auth_bp.route('/profile', methods=['GET'])
@token_required
def get_profile():
    """Get current user profile

    Headers:
        Authorization: Bearer <access_token>

    Response:
        {
            "success": true,
            "data": {
                "user": {...}
            }
        }
    """
    return AuthController.get_profile()


@auth_bp.route('/profile', methods=['PUT'])
@token_required
def update_profile():
    """Update user profile

    Headers:
        Authorization: Bearer <access_token>

    Request Body:
        {
            "full_name": "John Updated",
            "email": "john.updated@example.com"
        }

    Response:
        {
            "success": true,
            "message": "Profile updated successfully",
            "data": {
                "user": {...}
            }
        }
    """
    return AuthController.update_profile()


@auth_bp.route('/change-password', methods=['POST'])
@token_required
def change_password():
    """Change user password

    Headers:
        Authorization: Bearer <access_token>

    Request Body:
        {
            "current_password": "oldpassword",
            "new_password": "newpassword123"
        }

    Response:
        {
            "success": true,
            "message": "Password changed successfully"
        }
    """
    return AuthController.change_password()


@auth_bp.route('/refresh', methods=['POST'])
def refresh_token():
    """Refresh access token

    Request Body:
        {
            "refresh_token": "..."
        }

    Response:
        {
            "success": true,
            "data": {
                "access_token": "..."
            }
        }
    """
    return AuthController.refresh_token()


@auth_bp.route('/delete-account', methods=['DELETE'])
@token_required
def delete_account():
    """Delete user account (soft delete)

    Headers:
        Authorization: Bearer <access_token>

    Response:
        {
            "success": true,
            "message": "Account deleted successfully"
        }
    """
    return AuthController.delete_account()
