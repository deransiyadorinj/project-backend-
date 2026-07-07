"""
Quote Routes
"""
from flask import Blueprint
from controllers.quote_controller import QuoteController
from middleware.auth import token_required, optional_auth, admin_required

quote_bp = Blueprint('quote', __name__, url_prefix='/api')


@quote_bp.route('/quotes', methods=['POST'])
@optional_auth
def create_quote():
    """Submit a new quote request

    Request Body:
        {
            "name": "John Doe",
            "phone": "9876543210",
            "email": "john@example.com",
            "destination": "Kerala",
            "group_size": 6,
            "travel_date": "2025-07-15",
            "description": "Family vacation for a week",
            "estimated_budget": 50000
        }

    Response:
        {
            "success": true,
            "message": "Quote request submitted successfully...",
            "data": {
                "quote": {...}
            }
        }
    """
    return QuoteController.create_quote()


@quote_bp.route('/quotes', methods=['GET'])
@admin_required
def get_quotes():
    """Get all quote requests (admin only)

    Query Params:
        - page: Page number (default: 1)
        - per_page: Items per page (default: 10)
        - status: Filter by status (pending, quoted, accepted, rejected, expired)
        - search: Search by name, phone, destination

    Response:
        {
            "success": true,
            "data": {
                "items": [...],
                "pagination": {...}
            }
        }
    """
    return QuoteController.get_quotes()


@quote_bp.route('/quotes/<int:quote_id>', methods=['GET'])
@admin_required
def get_quote(quote_id):
    """Get single quote request (admin only)

    Response:
        {
            "success": true,
            "data": {
                "quote": {...}
            }
        }
    """
    return QuoteController.get_quote(quote_id)


@quote_bp.route('/quotes/<int:quote_id>', methods=['PUT'])
@admin_required
def update_quote_status(quote_id):
    """Update quote status and price (admin only)

    Request Body:
        {
            "status": "quoted",
            "quoted_price": 45000,
            "admin_notes": "Best price for the group"
        }

    Response:
        {
            "success": true,
            "message": "Quote updated successfully",
            "data": {
                "quote": {...}
            }
        }
    """
    return QuoteController.update_quote_status(quote_id)


@quote_bp.route('/quotes/<int:quote_id>', methods=['DELETE'])
@admin_required
def delete_quote(quote_id):
    """Delete a quote request (admin only)

    Response:
        {
            "success": true,
            "message": "Quote request deleted successfully"
        }
    """
    return QuoteController.delete_quote(quote_id)


@quote_bp.route('/my-quotes', methods=['GET'])
@token_required
def get_my_quotes():
    """Get quote requests for current user

    Headers:
        Authorization: Bearer <access_token>

    Response:
        {
            "success": true,
            "data": {
                "quotes": [...]
            }
        }
    """
    return QuoteController.get_my_quotes()
