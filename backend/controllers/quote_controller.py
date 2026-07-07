"""
Quote Controller
Handles quick quote requests
"""
from datetime import datetime
from flask import request, jsonify
from sqlalchemy import or_
from models import db
from models.inquiry import QuoteRequest
from middleware.auth import get_current_user
from middleware.errors import ValidationError, NotFoundError
from utils.validators import validate_phone, validate_email, sanitize_input
from utils.helpers import paginate_query
from utils.email_service import send_quote_response


class QuoteController:
    """Controller for quote request operations"""

    @staticmethod
    def create_quote():
        """Submit a new quote request"""
        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Validate required fields
        if not data.get('name'):
            raise ValidationError('Name is required')

        if not data.get('phone'):
            raise ValidationError('Phone number is required')

        if not data.get('destination'):
            raise ValidationError('Destination is required')

        # Validate phone
        valid, phone = validate_phone(data['phone'])
        if not valid:
            raise ValidationError(phone)

        # Validate email if provided
        if data.get('email'):
            valid, msg = validate_email(data['email'])
            if not valid:
                raise ValidationError(msg)

        # Parse travel date if provided
        travel_date = None
        if data.get('travel_date'):
            try:
                travel_date = datetime.strptime(data['travel_date'], '%Y-%m-%d').date()
            except ValueError:
                raise ValidationError('Invalid travel date format. Use YYYY-MM-DD')

        # Get current user (if logged in)
        user = get_current_user()

        # Create quote request
        quote = QuoteRequest(
            user_id=user.id if user else None,
            name=sanitize_input(data['name']),
            phone=phone,
            email=sanitize_input(data.get('email')),
            destination=sanitize_input(data['destination']),
            group_size=int(data.get('group_size')) if data.get('group_size') else None,
            travel_date=travel_date,
            description=sanitize_input(data.get('description')),
            estimated_budget=float(data.get('estimated_budget')) if data.get('estimated_budget') else None,
            status='pending'
        )

        db.session.add(quote)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Quote request submitted successfully. Our team will contact you soon!',
            'data': {
                'quote': quote.to_dict()
            }
        }), 201

    @staticmethod
    def get_quotes():
        """Get all quote requests (with pagination and filters)"""
        query = QuoteRequest.query

        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)

        # Search
        search = request.args.get('search')
        if search:
            query = query.filter(
                or_(
                    QuoteRequest.name.ilike(f'%{search}%'),
                    QuoteRequest.phone.ilike(f'%{search}%'),
                    QuoteRequest.destination.ilike(f'%{search}%')
                )
            )

        # Order by created_at desc
        query = query.order_by(QuoteRequest.created_at.desc())

        # Paginate
        result = paginate_query(query)

        return jsonify({
            'success': True,
            'data': result
        })

    @staticmethod
    def get_quote(quote_id):
        """Get single quote request by ID"""
        quote = QuoteRequest.query.get(quote_id)

        if not quote:
            raise NotFoundError('Quote request not found')

        return jsonify({
            'success': True,
            'data': {
                'quote': quote.to_dict()
            }
        })

    @staticmethod
    def update_quote_status(quote_id):
        """Update quote status (for admin)"""
        from middleware.auth import get_current_user
        from models.user import Admin

        user = get_current_user()

        # Check admin access
        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        quote = QuoteRequest.query.get(quote_id)

        if not quote:
            raise NotFoundError('Quote request not found')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Update status
        if 'status' in data:
            quote.status = data['status']

        # Update quoted price
        if 'quoted_price' in data:
            quote.quoted_price = float(data['quoted_price'])

        # Update admin notes
        if 'admin_notes' in data:
            quote.admin_notes = sanitize_input(data['admin_notes'])

        db.session.commit()

        # Send quote response email if price is set
        if quote.quoted_price and quote.email:
            send_quote_response(quote, quote.quoted_price)

        return jsonify({
            'success': True,
            'message': 'Quote updated successfully',
            'data': {
                'quote': quote.to_dict()
            }
        })

    @staticmethod
    def delete_quote(quote_id):
        """Delete a quote request (admin only)"""
        from middleware.auth import get_current_user
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        quote = QuoteRequest.query.get(quote_id)

        if not quote:
            raise NotFoundError('Quote request not found')

        db.session.delete(quote)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Quote request deleted successfully'
        })

    @staticmethod
    def get_my_quotes():
        """Get quote requests for current user"""
        from middleware.auth import get_current_user
        from middleware.errors import UnauthorizedError

        user = get_current_user()

        if not user:
            raise UnauthorizedError('Please login to view your quotes')

        quotes = QuoteRequest.query.filter_by(user_id=user.id).order_by(QuoteRequest.created_at.desc()).all()

        return jsonify({
            'success': True,
            'data': {
                'quotes': [q.to_dict() for q in quotes]
            }
        })
