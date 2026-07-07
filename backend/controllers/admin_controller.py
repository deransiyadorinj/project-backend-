"""
Admin Controller
Handles admin dashboard and management operations
"""
from datetime import datetime, timedelta
from flask import request, jsonify
from sqlalchemy import func, extract
from models import db
from models.user import User, Admin
from models.booking import TourBooking, VehicleBooking
from models.inquiry import QuoteRequest, ContactMessage
from models.package import TourPackage
from middleware.auth import get_current_user
from middleware.errors import ValidationError, NotFoundError, UnauthorizedError
from utils.validators import validate_email, validate_phone, sanitize_input
from utils.helpers import paginate_query, format_currency


class AdminController:
    """Controller for admin operations"""

    @staticmethod
    def get_dashboard_stats():
        """Get dashboard statistics"""
        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        # Date ranges
        today = datetime.utcnow().date()
        thirty_days_ago = today - timedelta(days=30)
        seven_days_ago = today - timedelta(days=7)

        # Tour bookings stats
        tour_bookings_30d = TourBooking.query.filter(
            TourBooking.created_at >= thirty_days_ago
        ).count()

        tour_bookings_pending = TourBooking.query.filter_by(status='pending').count()

        # Vehicle bookings stats
        vehicle_bookings_30d = VehicleBooking.query.filter(
            VehicleBooking.created_at >= thirty_days_ago
        ).count()

        vehicle_bookings_pending = VehicleBooking.query.filter_by(status='pending').count()

        # Quote requests stats
        quotes_30d = QuoteRequest.query.filter(
            QuoteRequest.created_at >= thirty_days_ago
        ).count()

        quotes_pending = QuoteRequest.query.filter_by(status='pending').count()

        # Contact messages stats
        unread_messages = ContactMessage.query.filter_by(status='unread').count()

        # New users
        new_users_30d = User.query.filter(
            User.created_at >= thirty_days_ago
        ).count()

        # Revenue calculations
        tour_revenue_30d = db.session.query(
            func.sum(TourBooking.final_cost)
        ).filter(
            TourBooking.status.in_(['confirmed', 'completed']),
            TourBooking.created_at >= thirty_days_ago
        ).scalar() or 0

        vehicle_revenue_30d = db.session.query(
            func.sum(VehicleBooking.final_cost)
        ).filter(
            VehicleBooking.status.in_(['confirmed', 'completed']),
            VehicleBooking.created_at >= thirty_days_ago
        ).scalar() or 0

        total_revenue_30d = float(tour_revenue_30d) + float(vehicle_revenue_30d)

        # Booking status breakdown
        tour_status_counts = db.session.query(
            TourBooking.status,
            func.count(TourBooking.id)
        ).group_by(TourBooking.status).all()

        vehicle_status_counts = db.session.query(
            VehicleBooking.status,
            func.count(VehicleBooking.id)
        ).group_by(VehicleBooking.status).all()

        # Recent bookings (combined)
        recent_tour = TourBooking.query.order_by(TourBooking.created_at.desc()).limit(5).all()
        recent_vehicle = VehicleBooking.query.order_by(VehicleBooking.created_at.desc()).limit(5).all()

        recent_bookings = []
        for b in recent_tour:
            recent_bookings.append({
                'type': 'tour',
                'id': b.id,
                'reference': b.booking_reference,
                'name': b.full_name,
                'destination': b.destination,
                'date': b.travel_date.isoformat() if b.travel_date else None,
                'status': b.status,
                'created_at': b.created_at.isoformat()
            })

        for b in recent_vehicle:
            recent_bookings.append({
                'type': 'vehicle',
                'id': b.id,
                'reference': b.booking_reference,
                'name': b.full_name,
                'destination': b.pickup_location,
                'date': b.pickup_date.isoformat() if b.pickup_date else None,
                'status': b.status,
                'created_at': b.created_at.isoformat()
            })

        # Sort by created_at
        recent_bookings.sort(key=lambda x: x['created_at'], reverse=True)
        recent_bookings = recent_bookings[:10]

        # Popular destinations
        popular_destinations = db.session.query(
            TourBooking.destination,
            func.count(TourBooking.id).label('count')
        ).filter(
            TourBooking.status != 'cancelled'
        ).group_by(TourBooking.destination).order_by(
            func.count(TourBooking.id).desc()
        ).limit(5).all()

        return jsonify({
            'success': True,
            'data': {
                'overview': {
                    'tour_bookings_30d': tour_bookings_30d,
                    'vehicle_bookings_30d': vehicle_bookings_30d,
                    'quotes_30d': quotes_30d,
                    'new_users_30d': new_users_30d,
                    'total_revenue_30d': total_revenue_30d,
                    'unread_messages': unread_messages
                },
                'pending': {
                    'tour_bookings': tour_bookings_pending,
                    'vehicle_bookings': vehicle_bookings_pending,
                    'quotes': quotes_pending
                },
                'status_breakdown': {
                    'tour': {status: count for status, count in tour_status_counts},
                    'vehicle': {status: count for status, count in vehicle_status_counts}
                },
                'recent_bookings': recent_bookings,
                'popular_destinations': [
                    {'destination': dest, 'count': count}
                    for dest, count in popular_destinations
                ]
            }
        })

    # ==================== USER MANAGEMENT ====================

    @staticmethod
    def get_users():
        """Get all users with pagination"""
        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        query = User.query

        # Search
        search = request.args.get('search')
        if search:
            query = query.filter(
                db.or_(
                    User.full_name.ilike(f'%{search}%'),
                    User.email.ilike(f'%{search}%'),
                    User.phone.ilike(f'%{search}%')
                )
            )

        # Filter by role
        role = request.args.get('role')
        if role:
            query = query.filter_by(role=role)

        # Filter by active status
        is_active = request.args.get('is_active')
        if is_active is not None:
            query = query.filter_by(is_active=is_active.lower() == 'true')

        query = query.order_by(User.created_at.desc())

        result = paginate_query(query)

        return jsonify({
            'success': True,
            'data': result
        })

    @staticmethod
    def get_user(user_id):
        """Get single user by ID"""
        current_user = get_current_user()

        if not current_user or not isinstance(current_user, Admin):
            raise UnauthorizedError('Admin access required')

        user = User.query.get(user_id)

        if not user:
            raise NotFoundError('User not found')

        # Get user's bookings count
        tour_count = TourBooking.query.filter_by(user_id=user_id).count()
        vehicle_count = VehicleBooking.query.filter_by(user_id=user_id).count()

        user_data = user.to_dict()
        user_data['bookings_count'] = {
            'tour': tour_count,
            'vehicle': vehicle_count
        }

        return jsonify({
            'success': True,
            'data': {
                'user': user_data
            }
        })

    @staticmethod
    def update_user(user_id):
        """Update user details"""
        current_user = get_current_user()

        if not current_user or not isinstance(current_user, Admin):
            raise UnauthorizedError('Admin access required')

        user = User.query.get(user_id)

        if not user:
            raise NotFoundError('User not found')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Update allowed fields
        if 'full_name' in data:
            user.full_name = sanitize_input(data['full_name'])

        if 'email' in data:
            if data['email']:
                valid, msg = validate_email(data['email'])
                if not valid:
                    raise ValidationError(msg)
            user.email = sanitize_input(data['email'])

        if 'phone' in data:
            valid, phone = validate_phone(data['phone'])
            if not valid:
                raise ValidationError(phone)
            user.phone = phone

        if 'is_active' in data:
            user.is_active = bool(data['is_active'])

        if 'role' in data:
            user.role = data['role']

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'User updated successfully',
            'data': {
                'user': user.to_dict()
            }
        })

    @staticmethod
    def deactivate_user(user_id):
        """Deactivate a user account"""
        current_user = get_current_user()

        if not current_user or not isinstance(current_user, Admin):
            raise UnauthorizedError('Admin access required')

        user = User.query.get(user_id)

        if not user:
            raise NotFoundError('User not found')

        user.is_active = False
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'User account deactivated'
        })

    # ==================== BOOKING MANAGEMENT ====================

    @staticmethod
    def manage_tour_booking(booking_id):
        """Update tour booking (admin)"""
        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        booking = TourBooking.query.get(booking_id)

        if not booking:
            raise NotFoundError('Booking not found')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Update allowed fields
        if 'status' in data:
            old_status = booking.status
            booking.status = data['status']

        if 'payment_status' in data:
            booking.payment_status = data['payment_status']

        if 'final_cost' in data:
            booking.final_cost = float(data['final_cost'])

        if 'driver_name' in data:
            booking.driver_name = data['driver_name']

        if 'admin_notes' in data:
            booking.admin_notes = sanitize_input(data['admin_notes'])

        if 'estimated_cost' in data:
            booking.estimated_cost = float(data['estimated_cost'])

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Tour booking updated successfully',
            'data': {
                'booking': booking.to_dict()
            }
        })

    @staticmethod
    def manage_vehicle_booking(booking_id):
        """Update vehicle booking (admin)"""
        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        booking = VehicleBooking.query.get(booking_id)

        if not booking:
            raise NotFoundError('Booking not found')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Update allowed fields
        if 'status' in data:
            booking.status = data['status']

        if 'payment_status' in data:
            booking.payment_status = data['payment_status']

        if 'final_cost' in data:
            booking.final_cost = float(data['final_cost'])

        if 'driver_name' in data:
            booking.driver_name = data['driver_name']

        if 'driver_phone' in data:
            booking.driver_phone = data['driver_phone']

        if 'vehicle_number' in data:
            booking.vehicle_number = data['vehicle_number']

        if 'admin_notes' in data:
            booking.admin_notes = sanitize_input(data['admin_notes'])

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Vehicle booking updated successfully',
            'data': {
                'booking': booking.to_dict()
            }
        })

    @staticmethod
    def get_all_bookings():
        """Get all bookings (tour + vehicle) with filters"""
        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        # Get bookings based on type filter
        booking_type = request.args.get('type', 'all')
        status = request.args.get('status')
        search = request.args.get('search')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')

        results = {'tour': [], 'vehicle': []}

        if booking_type in ['all', 'tour']:
            query = TourBooking.query

            if status:
                query = query.filter_by(status=status)

            if search:
                query = query.filter(
                    db.or_(
                        TourBooking.full_name.ilike(f'%{search}%'),
                        TourBooking.phone.ilike(f'%{search}%'),
                        TourBooking.booking_reference.ilike(f'%{search}%'),
                        TourBooking.destination.ilike(f'%{search}%')
                    )
                )

            if start_date:
                query = query.filter(TourBooking.travel_date >= start_date)

            if end_date:
                query = query.filter(TourBooking.travel_date <= end_date)

            query = query.order_by(TourBooking.created_at.desc())
            query = query.limit(50)

            for b in query.all():
                results['tour'].append({
                    'type': 'tour',
                    'id': b.id,
                    'reference': b.booking_reference,
                    'name': b.full_name,
                    'phone': b.phone,
                    'email': b.email,
                    'destination': b.destination,
                    'date': b.travel_date.isoformat() if b.travel_date else None,
                    'passengers': b.passenger_count,
                    'status': b.status,
                    'payment_status': b.payment_status,
                    'cost': float(b.estimated_cost) if b.estimated_cost else None,
                    'created_at': b.created_at.isoformat()
                })

        if booking_type in ['all', 'vehicle']:
            query = VehicleBooking.query

            if status:
                query = query.filter_by(status=status)

            if search:
                query = query.filter(
                    db.or_(
                        VehicleBooking.full_name.ilike(f'%{search}%'),
                        VehicleBooking.phone.ilike(f'%{search}%'),
                        VehicleBooking.booking_reference.ilike(f'%{search}%'),
                        VehicleBooking.pickup_location.ilike(f'%{search}%')
                    )
                )

            if start_date:
                query = query.filter(VehicleBooking.pickup_date >= start_date)

            if end_date:
                query = query.filter(VehicleBooking.pickup_date <= end_date)

            query = query.order_by(VehicleBooking.created_at.desc())
            query = query.limit(50)

            for b in query.all():
                results['vehicle'].append({
                    'type': 'vehicle',
                    'id': b.id,
                    'reference': b.booking_reference,
                    'name': b.full_name,
                    'phone': b.phone,
                    'email': b.email,
                    'vehicle_type': b.vehicle_type,
                    'pickup': b.pickup_location,
                    'date': b.pickup_date.isoformat() if b.pickup_date else None,
                    'passengers': b.passenger_count,
                    'status': b.status,
                    'payment_status': b.payment_status,
                    'cost': float(b.estimated_cost) if b.estimated_cost else None,
                    'created_at': b.created_at.isoformat()
                })

        return jsonify({
            'success': True,
            'data': {
                'bookings': results
            }
        })

    # ==================== ADMIN STAFF MANAGEMENT ====================

    @staticmethod
    def get_admins():
        """Get all admin staff (super admin only)"""
        user = get_current_user()

        if not user or not isinstance(user, Admin) or user.role != 'super_admin':
            raise UnauthorizedError('Super admin access required')

        admins = Admin.query.order_by(Admin.created_at.desc()).all()

        return jsonify({
            'success': True,
            'data': {
                'admins': [a.to_dict() for a in admins]
            }
        })

    @staticmethod
    def create_admin():
        """Create new admin account (super admin only)"""
        user = get_current_user()

        if not user or not isinstance(user, Admin) or user.role != 'super_admin':
            raise UnauthorizedError('Super admin access required')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Validate required fields
        if not data.get('full_name'):
            raise ValidationError('Full name is required')

        if not data.get('email'):
            raise ValidationError('Email is required')

        if not data.get('password'):
            raise ValidationError('Password is required')

        # Check for existing admin
        if Admin.query.filter_by(email=data['email']).first():
            raise ValidationError('Email already registered as admin')

        # Create admin
        admin = Admin(
            full_name=sanitize_input(data['full_name']),
            email=sanitize_input(data['email']),
            role=data.get('role', 'admin')
        )
        admin.set_password(data['password'])

        db.session.add(admin)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Admin account created successfully',
            'data': {
                'admin': admin.to_dict()
            }
        }), 201
