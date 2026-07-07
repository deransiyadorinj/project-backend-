"""
Authentication Controller
Handles user registration, login, logout, profile management
"""
from datetime import datetime, timedelta
from flask import request, jsonify, make_response
from models import db
from models.user import User, Admin
from middleware.auth import generate_token, generate_refresh_token, verify_token, get_current_user
from middleware.errors import ValidationError, UnauthorizedError, ConflictError, NotFoundError
from utils.validators import validate_email, validate_phone, validate_password, sanitize_input
from utils.email_service import send_welcome_email


class AuthController:
    """Authentication controller"""

    @staticmethod
    def register():
        """Register new user"""
        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Sanitize inputs
        full_name = sanitize_input(data.get('full_name', ''))
        email = sanitize_input(data.get('email', ''), 100)
        phone = data.get('phone', '')
        password = data.get('password', '')

        # Validate required fields
        if not full_name:
            raise ValidationError('Full name is required')

        if not phone:
            raise ValidationError('Phone number is required')

        # Validate phone
        valid, phone_result = validate_phone(phone)
        if not valid:
            raise ValidationError(phone_result)
        phone = phone_result

        # Validate email if provided
        if email:
            valid, msg = validate_email(email)
            if not valid:
                raise ValidationError(msg)

        # Validate password
        valid, msg = validate_password(password)
        if not valid:
            raise ValidationError(msg)

        # Check for existing user
        existing = User.query.filter(
            (User.phone == phone) | (User.email == email) if email else (User.phone == phone)
        ).first()

        if existing:
            if existing.phone == phone:
                raise ConflictError('Phone number already registered')
            if email and existing.email == email:
                raise ConflictError('Email already registered')

        # Create new user
        user = User(
            full_name=full_name,
            email=email,
            phone=phone,
            role='user'
        )
        user.set_password(password)

        db.session.add(user)
        db.session.commit()

        # Generate tokens
        access_token = generate_token(user.id, 'user')
        refresh_token = generate_refresh_token(user.id, 'user')

        # Send welcome email (non-blocking)
        if email:
            send_welcome_email(user)

        response = make_response(jsonify({
            'success': True,
            'message': 'Registration successful',
            'data': {
                'user': user.to_dict(),
                'access_token': access_token,
                'refresh_token': refresh_token
            }
        }), 201)

        # Set cookie
        response.set_cookie(
            'access_token',
            access_token,
            httponly=True,
            secure=False,  # Set to True in production
            samesite='Lax',
            max_age=3600
        )

        return response

    @staticmethod
    def login():
        """User login"""
        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        email_or_phone = data.get('email', '').strip() or data.get('phone', '').strip()
        password = data.get('password', '')

        if not email_or_phone:
            raise ValidationError('Email or phone number is required')

        if not password:
            raise ValidationError('Password is required')

        # Find user by email or phone
        user = User.query.filter(
            (User.email == email_or_phone) | (User.phone == email_or_phone)
        ).first()

        if not user or not user.check_password(password):
            raise UnauthorizedError('Invalid credentials')

        if not user.is_active:
            raise UnauthorizedError('Account is deactivated')

        # Generate tokens
        access_token = generate_token(user.id, 'user')
        refresh_token = generate_refresh_token(user.id, 'user')

        response = make_response(jsonify({
            'success': True,
            'message': 'Login successful',
            'data': {
                'user': user.to_dict(),
                'access_token': access_token,
                'refresh_token': refresh_token
            }
        }))

        # Set cookie
        response.set_cookie(
            'access_token',
            access_token,
            httponly=True,
            secure=False,
            samesite='Lax',
            max_age=3600
        )

        return response

    @staticmethod
    def admin_login():
        """Admin login"""
        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        email = data.get('email', '').strip()
        password = data.get('password', '')

        if not email:
            raise ValidationError('Email is required')

        if not password:
            raise ValidationError('Password is required')

        # Find admin
        admin = Admin.query.filter_by(email=email).first()

        if not admin or not admin.check_password(password):
            raise UnauthorizedError('Invalid admin credentials')

        if not admin.is_active:
            raise UnauthorizedError('Admin account is deactivated')

        # Update last login
        admin.update_last_login()

        # Generate tokens
        access_token = generate_token(admin.id, 'admin')
        refresh_token = generate_refresh_token(admin.id, 'admin')

        response = make_response(jsonify({
            'success': True,
            'message': 'Admin login successful',
            'data': {
                'admin': admin.to_dict(),
                'access_token': access_token,
                'refresh_token': refresh_token
            }
        }))

        response.set_cookie(
            'access_token',
            access_token,
            httponly=True,
            secure=False,
            samesite='Lax',
            max_age=3600
        )

        return response

    @staticmethod
    def logout():
        """User logout"""
        response = make_response(jsonify({
            'success': True,
            'message': 'Logged out successfully'
        }))

        # Clear cookie
        response.delete_cookie('access_token')

        return response

    @staticmethod
    def get_profile():
        """Get current user profile"""
        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to continue')

        return jsonify({
            'success': True,
            'data': {
                'user': user.to_dict()
            }
        })

    @staticmethod
    def update_profile():
        """Update user profile"""
        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to continue')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Updatable fields
        if 'full_name' in data:
            user.full_name = sanitize_input(data['full_name'])

        if 'email' in data:
            email = sanitize_input(data['email'])
            valid, msg = validate_email(email)
            if not valid:
                raise ValidationError(msg)

            # Check if email is taken by another user
            existing = User.query.filter(User.email == email, User.id != user.id).first()
            if existing:
                raise ConflictError('Email already in use')

            user.email = email

        if 'phone' in data:
            valid, phone = validate_phone(data['phone'])
            if not valid:
                raise ValidationError(phone)

            # Check if phone is taken
            existing = User.query.filter(User.phone == phone, User.id != user.id).first()
            if existing:
                raise ConflictError('Phone number already in use')

            user.phone = phone

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Profile updated successfully',
            'data': {
                'user': user.to_dict()
            }
        })

    @staticmethod
    def change_password():
        """Change user password"""
        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to continue')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')

        if not current_password:
            raise ValidationError('Current password is required')

        if not new_password:
            raise ValidationError('New password is required')

        # Verify current password
        if not user.check_password(current_password):
            raise UnauthorizedError('Current password is incorrect')

        # Validate new password
        valid, msg = validate_password(new_password)
        if not valid:
            raise ValidationError(msg)

        # Update password
        user.set_password(new_password)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Password changed successfully'
        })

    @staticmethod
    def refresh_token():
        """Refresh access token"""
        data = request.get_json()

        refresh_token = data.get('refresh_token')

        if not refresh_token:
            raise ValidationError('Refresh token is required')

        # Verify refresh token
        payload = verify_token(refresh_token)

        if not payload or payload.get('type') != 'refresh':
            raise UnauthorizedError('Invalid refresh token')

        user_id = payload.get('user_id')
        user_type = payload.get('user_type')

        # Get user/admin
        if user_type == 'admin':
            user = Admin.query.get(user_id)
        else:
            user = User.query.get(user_id)

        if not user or not user.is_active:
            raise UnauthorizedError('User not found or inactive')

        # Generate new access token
        new_access_token = generate_token(user.id, user_type)

        return jsonify({
            'success': True,
            'data': {
                'access_token': new_access_token
            }
        })

    @staticmethod
    def delete_account():
        """Delete user account (soft delete)"""
        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to continue')

        # Soft delete
        user.is_active = False
        db.session.commit()

        response = make_response(jsonify({
            'success': True,
            'message': 'Account deleted successfully'
        }))

        response.delete_cookie('access_token')

        return response
