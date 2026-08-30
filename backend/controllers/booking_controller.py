"""
Booking Controller
Handles tour bookings and vehicle rentals
"""
from datetime import datetime, date
from flask import request, jsonify
from sqlalchemy import or_, and_
from models import db
from models.user import User, Admin
from models.booking import TourBooking, VehicleBooking
from models.package import TourPackage
from middleware.auth import get_current_user
from middleware.errors import ValidationError, NotFoundError, UnauthorizedError
from utils.validators import validate_phone, validate_email, validate_booking_data, sanitize_input
from utils.helpers import paginate_query, get_date_range_filter, calculate_vehicle_cost
from utils.email_service import send_booking_confirmation, send_booking_status_update


class BookingController:
    """Booking controller for tour and vehicle bookings"""

    # ==================== TOUR BOOKINGS ====================

    @staticmethod
    def create_tour_booking():
        """Create a new tour booking"""
        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Validate required fields
        if not data.get('full_name'):
            raise ValidationError('Full name is required')

        if not data.get('phone'):
            raise ValidationError('Phone number is required')

        if not data.get('trip_type'):
            raise ValidationError('Trip type is required')

        if not data.get('destination'):
            raise ValidationError('Destination is required')

        if not data.get('travel_date'):
            raise ValidationError('Travel date is required')

        if not data.get('passenger_count'):
            raise ValidationError('Passenger count is required')

        # Validate phone
        valid, phone = validate_phone(data['phone'])
        if not valid:
            raise ValidationError(phone)

        # Validate email if provided
        email_input = data.get('email')
        if email_input and str(email_input).strip():
            valid, msg = validate_email(str(email_input).strip())
            if not valid:
                raise ValidationError(msg)
            email_value = sanitize_input(str(email_input).strip())
        else:
            email_value = None

        # Validate & normalize trip_type
        trip_type_map = {
            'family': 'family_tour',
            'family_tour': 'family_tour',
            'honeymoon': 'honeymoon_package',
            'honeymoon_package': 'honeymoon_package',
            'pilgrimage': 'pilgrimage_tour',
            'pilgrimage_tour': 'pilgrimage_tour',
            'corporate': 'corporate_travel',
            'corporate_travel': 'corporate_travel',
            'weekend': 'weekend_getaway',
            'weekend_getaway': 'weekend_getaway',
            'custom': 'custom_tour',
            'custom_tour': 'custom_tour'
        }
        trip_type_raw = str(data.get('trip_type', '')).lower().strip().replace(' ', '_').replace('-', '_')
        trip_type = trip_type_map.get(trip_type_raw, trip_type_raw)
        valid_trip_types = ['family_tour', 'honeymoon_package', 'pilgrimage_tour', 'corporate_travel', 'weekend_getaway', 'custom_tour']
        if trip_type not in valid_trip_types:
            raise ValidationError(f"Invalid trip type. Allowed: {', '.join(valid_trip_types)}")

        # Validate & normalize vehicle preference
        valid_vehicles = ['any', 'sedan', 'innova', 'fortuner', 'tempo_traveller', 'mini_bus', 'luxury_coach', 'volvo_sleeper']
        vehicle_pref = str(data.get('vehicle_preference') or 'any').lower().strip().replace(' ', '_').replace('-', '_')
        if vehicle_pref not in valid_vehicles:
            vehicle_pref = 'any'

        # Parse travel date
        try:
            travel_date = datetime.strptime(str(data['travel_date']).strip(), '%Y-%m-%d').date()
        except ValueError:
            raise ValidationError('Invalid travel date format. Use YYYY-MM-DD')

        # Parse return date if provided
        return_date = None
        if data.get('return_date') and str(data.get('return_date')).strip():
            try:
                return_date = datetime.strptime(str(data['return_date']).strip(), '%Y-%m-%d').date()
            except ValueError:
                raise ValidationError('Invalid return date format. Use YYYY-MM-DD')

        # Parse passenger count
        try:
            passenger_count = int(data['passenger_count'])
        except (ValueError, TypeError):
            raise ValidationError('Passenger count must be a valid number')

        # From location (default to 'Madurai' if not provided)
        from_location = sanitize_input(data.get('from_location')) or 'Madurai'

        # Get current user (if logged in)
        user = get_current_user()

        # Check if tour package exists
        raw_pkg_id = data.get('tour_package_id')
        tour_package_id = int(raw_pkg_id) if raw_pkg_id and str(raw_pkg_id).strip().isdigit() else None
        estimated_cost = None

        if tour_package_id:
            package = TourPackage.query.get(tour_package_id)
            if package:
                estimated_cost = package.price_per_person * passenger_count
            else:
                tour_package_id = None

        # Create booking
        booking = TourBooking(
            user_id=user.id if user else None,
            full_name=sanitize_input(data['full_name']),
            phone=phone,
            email=email_value,
            trip_type=trip_type,
            from_location=from_location,
            destination=sanitize_input(data['destination']),
            travel_date=travel_date,
            return_date=return_date,
            passenger_count=passenger_count,
            vehicle_preference=vehicle_pref,
            special_requirements=sanitize_input(data.get('special_requirements')),
            tour_package_id=tour_package_id,
            estimated_cost=estimated_cost,
            status='pending',
            payment_status='pending'
        )

        db.session.add(booking)
        db.session.commit()

        # Send confirmation email
        if booking.email:
            send_booking_confirmation(booking, 'tour')

        return jsonify({
            'success': True,
            'message': 'Tour booking created successfully',
            'data': {
                'booking': booking.to_dict()
            }
        }), 201

    @staticmethod
    def get_tour_bookings():
        """Get all tour bookings (with pagination and filters)"""
        user = get_current_user()

        # Base query: if regular customer logged in and not admin view, filter by user
        if user and not isinstance(user, Admin) and not request.args.get('all'):
            query = TourBooking.query.filter_by(user_id=user.id)
        else:
            query = TourBooking.query

        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)

        trip_type = request.args.get('trip_type')
        if trip_type:
            query = query.filter_by(trip_type=trip_type)

        # Date range filter
        query = get_date_range_filter(
            query,
            TourBooking.travel_date,
            request.args.get('start_date'),
            request.args.get('end_date')
        )

        # Search
        search = request.args.get('search')
        if search:
            query = query.filter(
                or_(
                    TourBooking.full_name.ilike(f'%{search}%'),
                    TourBooking.phone.ilike(f'%{search}%'),
                    TourBooking.destination.ilike(f'%{search}%'),
                    TourBooking.booking_reference.ilike(f'%{search}%')
                )
            )

        # Order by created_at desc
        query = query.order_by(TourBooking.created_at.desc())

        # Paginate
        result = paginate_query(query)

        return jsonify({
            'success': True,
            'data': result
        })

    @staticmethod
    def get_tour_booking(booking_id):
        """Get single tour booking by ID or reference"""
        user = get_current_user()

        # Try to find by ID or reference
        booking = TourBooking.query.filter(
            or_(
                TourBooking.id == booking_id if str(booking_id).isdigit() else False,
                TourBooking.booking_reference.ilike(str(booking_id))
            )
        ).first()

        if not booking:
            raise NotFoundError('Booking not found')

        # Check ownership (if not admin)
        if user and not isinstance(user, type(user).__bases__[0].query.filter(type(user).__tablename__ == 'admins')):
            pass  # Admin can view all

        return jsonify({
            'success': True,
            'data': {
                'booking': booking.to_dict()
            }
        })

    @staticmethod
    def cancel_tour_booking(booking_id):
        """Cancel a tour booking"""
        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to cancel booking')

        # Find booking
        booking = TourBooking.query.get(booking_id)

        if not booking:
            raise NotFoundError('Booking not found')

        # Check ownership
        if booking.user_id != user.id and not hasattr(user, 'role'):  # Not owner or admin
            raise UnauthorizedError('You can only cancel your own bookings')

        # Check if already cancelled or completed
        if booking.status == 'cancelled':
            raise ValidationError('Booking is already cancelled')

        if booking.status == 'completed':
            raise ValidationError('Cannot cancel completed bookings')

        # Cancel booking
        booking.status = 'cancelled'
        booking.payment_status = 'refunded' if booking.payment_status == 'paid' else 'pending'

        db.session.commit()

        # Send notification
        if booking.email:
            send_booking_status_update(booking, 'cancelled', 'Your booking has been cancelled as requested.')

        return jsonify({
            'success': True,
            'message': 'Booking cancelled successfully',
            'data': {
                'booking': booking.to_dict()
            }
        })

    # ==================== VEHICLE BOOKINGS ====================

    @staticmethod
    def create_vehicle_booking():
        """Create a new vehicle rental booking"""
        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Validate required fields
        if not data.get('full_name'):
            raise ValidationError('Full name is required')

        if not data.get('phone'):
            raise ValidationError('Phone number is required')

        if not data.get('vehicle_type'):
            raise ValidationError('Vehicle type is required')

        if not data.get('rental_type'):
            raise ValidationError('Rental type is required')

        if not data.get('pickup_location'):
            raise ValidationError('Pickup location is required')

        if not data.get('pickup_date'):
            raise ValidationError('Pickup date is required')

        # Validate phone
        valid, phone = validate_phone(data['phone'])
        if not valid:
            raise ValidationError(phone)

        # Validate email if provided
        email_input = data.get('email')
        if email_input and str(email_input).strip():
            valid, msg = validate_email(str(email_input).strip())
            if not valid:
                raise ValidationError(msg)
            email_value = sanitize_input(str(email_input).strip())
        else:
            email_value = None

        # Parse pickup date
        try:
            pickup_date = datetime.strptime(str(data['pickup_date']).strip(), '%Y-%m-%d').date()
        except ValueError:
            raise ValidationError('Invalid pickup date format. Use YYYY-MM-DD')

        # Parse pickup time if provided
        pickup_time = None
        if data.get('pickup_time') and str(data.get('pickup_time')).strip():
            try:
                pickup_time = datetime.strptime(str(data['pickup_time']).strip(), '%H:%M').time()
            except ValueError:
                raise ValidationError('Invalid pickup time format. Use HH:MM')

        # Parse passenger count
        raw_count = data.get('passenger_count')
        try:
            passenger_count = int(raw_count) if raw_count not in [None, ''] else 1
        except (ValueError, TypeError):
            passenger_count = 1

        # Calculate estimated cost based on distance
        raw_km = data.get('estimated_km')
        try:
            estimated_km = float(raw_km) if raw_km not in [None, ''] else 250.0
        except (ValueError, TypeError):
            estimated_km = 250.0

        estimated_cost = calculate_vehicle_cost(
            data['vehicle_type'],
            estimated_km,
            data['rental_type']
        )

        # Get current user (if logged in)
        user = get_current_user()

        # Create booking
        booking = VehicleBooking(
            user_id=user.id if user else None,
            full_name=sanitize_input(data['full_name']),
            phone=phone,
            email=email_value,
            vehicle_type=data['vehicle_type'],
            rental_type=data['rental_type'],
            pickup_location=sanitize_input(data['pickup_location']),
            drop_location=sanitize_input(data.get('drop_location')),
            pickup_date=pickup_date,
            pickup_time=pickup_time,
            passenger_count=passenger_count,
            estimated_km=estimated_km,
            estimated_cost=estimated_cost,
            status='pending',
            payment_status='pending',
            additional_notes=sanitize_input(data.get('additional_notes'))
        )

        db.session.add(booking)
        db.session.commit()

        # Send confirmation email
        if booking.email:
            send_booking_confirmation(booking, 'vehicle')

        return jsonify({
            'success': True,
            'message': 'Vehicle booking created successfully',
            'data': {
                'booking': booking.to_dict()
            }
        }), 201

    @staticmethod
    def get_vehicle_bookings():
        """Get all vehicle bookings (with pagination and filters)"""
        user = get_current_user()

        # Base query: if regular customer logged in and not admin view, filter by user
        if user and not isinstance(user, Admin) and not request.args.get('all'):
            query = VehicleBooking.query.filter_by(user_id=user.id)
        else:
            query = VehicleBooking.query

        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)

        vehicle_type = request.args.get('vehicle_type')
        if vehicle_type:
            query = query.filter_by(vehicle_type=vehicle_type)

        rental_type = request.args.get('rental_type')
        if rental_type:
            query = query.filter_by(rental_type=rental_type)

        # Date range filter
        query = get_date_range_filter(
            query,
            VehicleBooking.pickup_date,
            request.args.get('start_date'),
            request.args.get('end_date')
        )

        # Search
        search = request.args.get('search')
        if search:
            query = query.filter(
                or_(
                    VehicleBooking.full_name.ilike(f'%{search}%'),
                    VehicleBooking.phone.ilike(f'%{search}%'),
                    VehicleBooking.pickup_location.ilike(f'%{search}%'),
                    VehicleBooking.booking_reference.ilike(f'%{search}%')
                )
            )

        # Order by created_at desc
        query = query.order_by(VehicleBooking.created_at.desc())

        # Paginate
        result = paginate_query(query)

        return jsonify({
            'success': True,
            'data': result
        })

    @staticmethod
    def get_vehicle_booking(booking_id):
        """Get single vehicle booking by ID or reference"""
        booking = VehicleBooking.query.filter(
            or_(
                VehicleBooking.id == booking_id if str(booking_id).isdigit() else False,
                VehicleBooking.booking_reference.ilike(str(booking_id))
            )
        ).first()

        if not booking:
            raise NotFoundError('Booking not found')

        return jsonify({
            'success': True,
            'data': {
                'booking': booking.to_dict()
            }
        })

    @staticmethod
    def cancel_vehicle_booking(booking_id):
        """Cancel a vehicle booking"""
        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to cancel booking')

        booking = VehicleBooking.query.get(booking_id)

        if not booking:
            raise NotFoundError('Booking not found')

        if booking.user_id != user.id:
            raise UnauthorizedError('You can only cancel your own bookings')

        if booking.status == 'cancelled':
            raise ValidationError('Booking is already cancelled')

        if booking.status == 'completed':
            raise ValidationError('Cannot cancel completed bookings')

        # Cancel booking
        booking.status = 'cancelled'
        db.session.commit()

        if booking.email:
            send_booking_status_update(booking, 'cancelled', 'Your vehicle booking has been cancelled.')

        return jsonify({
            'success': True,
            'message': 'Vehicle booking cancelled successfully',
            'data': {
                'booking': booking.to_dict()
            }
        })

    @staticmethod
    def get_user_bookings():
        """Get all bookings for current user (both tour and vehicle)"""
        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to view your bookings')

        # Get both types of bookings
        tour_bookings = TourBooking.query.filter_by(user_id=user.id).order_by(TourBooking.created_at.desc()).limit(50).all()
        vehicle_bookings = VehicleBooking.query.filter_by(user_id=user.id).order_by(VehicleBooking.created_at.desc()).limit(50).all()

        return jsonify({
            'success': True,
            'data': {
                'tour_bookings': [b.to_dict() for b in tour_bookings],
                'vehicle_bookings': [b.to_dict() for b in vehicle_bookings]
            }
        })
