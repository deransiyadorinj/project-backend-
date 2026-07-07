"""
Admin Routes
"""
from flask import Blueprint
from controllers.admin_controller import AdminController
from middleware.auth import admin_required

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


# ==================== DASHBOARD ====================

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def get_dashboard():
    """Get dashboard statistics

    Response:
        {
            "success": true,
            "data": {
                "overview": {...},
                "pending": {...},
                "status_breakdown": {...},
                "recent_bookings": [...],
                "popular_destinations": [...]
            }
        }
    """
    return AdminController.get_dashboard_stats()


# ==================== USER MANAGEMENT ====================

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    """Get all users

    Query Params:
        - page: Page number
        - per_page: Items per page
        - search: Search by name, email, phone
        - role: Filter by role
        - is_active: Filter by active status

    Response:
        {
            "success": true,
            "data": {
                "items": [...],
                "pagination": {...}
            }
        }
    """
    return AdminController.get_users()


@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@admin_required
def get_user(user_id):
    """Get single user by ID

    Response:
        {
            "success": true,
            "data": {
                "user": {...}
            }
        }
    """
    return AdminController.get_user(user_id)


@admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    """Update user details

    Request Body:
        {
            "full_name": "John Updated",
            "email": "updated@example.com",
            "is_active": true,
            "role": "user"
        }

    Response:
        {
            "success": true,
            "message": "User updated successfully",
            "data": {
                "user": {...}
            }
        }
    """
    return AdminController.update_user(user_id)


@admin_bp.route('/users/<int:user_id>/deactivate', methods=['POST'])
@admin_required
def deactivate_user(user_id):
    """Deactivate a user account

    Response:
        {
            "success": true,
            "message": "User account deactivated"
        }
    """
    return AdminController.deactivate_user(user_id)


# ==================== BOOKING MANAGEMENT ====================

@admin_bp.route('/tour-bookings/<int:booking_id>', methods=['PUT'])
@admin_required
def manage_tour_booking(booking_id):
    """Update tour booking

    Request Body:
        {
            "status": "confirmed",
            "payment_status": "partial",
            "final_cost": 35000,
            "driver_name": "Raju",
            "admin_notes": "Confirmed with customer over phone"
        }

    Response:
        {
            "success": true,
            "message": "Tour booking updated successfully",
            "data": {
                "booking": {...}
            }
        }
    """
    return AdminController.manage_tour_booking(booking_id)


@admin_bp.route('/vehicle-bookings/<int:booking_id>', methods=['PUT'])
@admin_required
def manage_vehicle_booking(booking_id):
    """Update vehicle booking

    Request Body:
        {
            "status": "confirmed",
            "payment_status": "paid",
            "final_cost": 15000,
            "driver_name": "Kumar",
            "driver_phone": "9876543210",
            "vehicle_number": "TN 58 AB 1234",
            "admin_notes": "Vehicle assigned"
        }

    Response:
        {
            "success": true,
            "message": "Vehicle booking updated successfully",
            "data": {
                "booking": {...}
            }
        }
    """
    return AdminController.manage_vehicle_booking(booking_id)


@admin_bp.route('/bookings', methods=['GET'])
@admin_required
def get_all_bookings():
    """Get all bookings (tour + vehicle)

    Query Params:
        - type: all | tour | vehicle
        - status: Filter by status
        - search: Search by name, phone, reference, destination
        - start_date: Filter from date
        - end_date: Filter to date

    Response:
        {
            "success": true,
            "data": {
                "bookings": {
                    "tour": [...],
                    "vehicle": [...]
                }
            }
        }
    """
    return AdminController.get_all_bookings()


# ==================== ADMIN STAFF MANAGEMENT ====================

@admin_bp.route('/staff', methods=['GET'])
@admin_required
def get_admins():
    """Get all admin staff (super admin only)

    Response:
        {
            "success": true,
            "data": {
                "admins": [...]
            }
        }
    """
    return AdminController.get_admins()


@admin_bp.route('/staff', methods=['POST'])
@admin_required
def create_admin():
    """Create new admin account (super admin only)

    Request Body:
        {
            "full_name": "Manager John",
            "email": "manager@tamiljiholidays.com",
            "password": "securepassword",
            "role": "manager"
        }

    Response:
        {
            "success": true,
            "message": "Admin account created successfully",
            "data": {
                "admin": {...}
            }
        }
    """
    return AdminController.create_admin()
