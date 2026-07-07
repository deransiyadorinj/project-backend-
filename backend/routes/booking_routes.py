"""
Booking Routes
"""
from flask import Blueprint
from controllers.booking_controller import BookingController
from middleware.auth import token_required, optional_auth

booking_bp = Blueprint('booking', __name__, url_prefix='/api')


# ==================== TOUR BOOKINGS ====================

@booking_bp.route('/tour-bookings', methods=['POST'])
@optional_auth
def create_tour_booking():
    """Create a new tour booking

    Request Body:
        {
            "full_name": "John Doe",
            "phone": "9876543210",
            "email": "john@example.com",
            "trip_type": "family_tour",
            "from_location": "Madurai",
            "destination": "Kerala",
            "travel_date": "2025-07-15",
            "return_date": "2025-07-20",
            "passenger_count": 4,
            "vehicle_preference": "innova",
            "special_requirements": "Need child seat",
            "tour_package_id": 1
        }

    Response:
        {
            "success": true,
            "message": "Tour booking created successfully",
            "data": {
                "booking": {...}
            }
        }
    """
    return BookingController.create_tour_booking()


@booking_bp.route('/tour-bookings', methods=['GET'])
@optional_auth
def get_tour_bookings():
    """Get all tour bookings

    Query Params:
        - page: Page number (default: 1)
        - per_page: Items per page (default: 10)
        - status: Filter by status (pending, confirmed, in_progress, completed, cancelled)
        - trip_type: Filter by trip type
        - start_date: Filter by travel date from
        - end_date: Filter by travel date to
        - search: Search by name, phone, destination, reference

    Response:
        {
            "success": true,
            "data": {
                "items": [...],
                "pagination": {...}
            }
        }
    """
    return BookingController.get_tour_bookings()


@booking_bp.route('/tour-bookings/<booking_id>', methods=['GET'])
@optional_auth
def get_tour_booking(booking_id):
    """Get single tour booking by ID or reference

    Response:
        {
            "success": true,
            "data": {
                "booking": {...}
            }
        }
    """
    return BookingController.get_tour_booking(booking_id)


@booking_bp.route('/tour-bookings/<int:booking_id>/cancel', methods=['POST'])
@token_required
def cancel_tour_booking(booking_id):
    """Cancel a tour booking

    Headers:
        Authorization: Bearer <access_token>

    Response:
        {
            "success": true,
            "message": "Booking cancelled successfully",
            "data": {
                "booking": {...}
            }
        }
    """
    return BookingController.cancel_tour_booking(booking_id)


# ==================== VEHICLE BOOKINGS ====================

@booking_bp.route('/vehicle-bookings', methods=['POST'])
@optional_auth
def create_vehicle_booking():
    """Create a new vehicle booking

    Request Body:
        {
            "full_name": "John Doe",
            "phone": "9876543210",
            "email": "john@example.com",
            "vehicle_type": "innova",
            "rental_type": "outstation_round_trip",
            "pickup_location": "Madurai",
            "drop_location": "Rameshwaram",
            "pickup_date": "2025-07-15",
            "pickup_time": "06:00",
            "passenger_count": 6,
            "estimated_km": 500,
            "additional_notes": "Need AC vehicle"
        }

    Response:
        {
            "success": true,
            "message": "Vehicle booking created successfully",
            "data": {
                "booking": {...}
            }
        }
    """
    return BookingController.create_vehicle_booking()


@booking_bp.route('/vehicle-bookings', methods=['GET'])
@optional_auth
def get_vehicle_bookings():
    """Get all vehicle bookings

    Query Params:
        - page: Page number (default: 1)
        - per_page: Items per page (default: 10)
        - status: Filter by status
        - vehicle_type: Filter by vehicle type
        - rental_type: Filter by rental type
        - start_date: Filter by pickup date from
        - end_date: Filter by pickup date to
        - search: Search by name, phone, location, reference

    Response:
        {
            "success": true,
            "data": {
                "items": [...],
                "pagination": {...}
            }
        }
    """
    return BookingController.get_vehicle_bookings()


@booking_bp.route('/vehicle-bookings/<booking_id>', methods=['GET'])
@optional_auth
def get_vehicle_booking(booking_id):
    """Get single vehicle booking by ID or reference

    Response:
        {
            "success": true,
            "data": {
                "booking": {...}
            }
        }
    """
    return BookingController.get_vehicle_booking(booking_id)


@booking_bp.route('/vehicle-bookings/<int:booking_id>/cancel', methods=['POST'])
@token_required
def cancel_vehicle_booking(booking_id):
    """Cancel a vehicle booking

    Headers:
        Authorization: Bearer <access_token>

    Response:
        {
            "success": true,
            "message": "Vehicle booking cancelled successfully",
            "data": {
                "booking": {...}
            }
        }
    """
    return BookingController.cancel_vehicle_booking(booking_id)


# ==================== USER BOOKINGS ====================

@booking_bp.route('/my-bookings', methods=['GET'])
@token_required
def get_user_bookings():
    """Get all bookings for current user

    Headers:
        Authorization: Bearer <access_token>

    Response:
        {
            "success": true,
            "data": {
                "tour_bookings": [...],
                "vehicle_bookings": [...]
            }
        }
    """
    return BookingController.get_user_bookings()
