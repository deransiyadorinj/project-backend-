"""
Contact Routes
"""
from flask import Blueprint
from controllers.contact_controller import ContactController
from middleware.auth import admin_required

contact_bp = Blueprint('contact', __name__, url_prefix='/api')


@contact_bp.route('/contact', methods=['POST'])
def submit_contact():
    """Submit a contact form message

    Request Body:
        {
            "name": "John Doe",
            "phone": "9876543210",
            "email": "john@example.com",
            "subject": "tour_enquiry",
            "message": "I want to know about Kerala tour packages"
        }

    Response:
        {
            "success": true,
            "message": "Thank you for contacting us!...",
            "data": {
                "contact": {...}
            }
        }
    """
    return ContactController.submit_contact()


@contact_bp.route('/contact', methods=['GET'])
@admin_required
def get_contacts():
    """Get all contact messages (admin only)

    Query Params:
        - page: Page number (default: 1)
        - per_page: Items per page (default: 10)
        - status: Filter by status (unread, read, replied, resolved, spam)
        - subject: Filter by subject
        - search: Search by name, phone, email, message

    Response:
        {
            "success": true,
            "data": {
                "items": [...],
                "pagination": {...}
            }
        }
    """
    return ContactController.get_contacts()


@contact_bp.route('/contact/<int:contact_id>', methods=['GET'])
@admin_required
def get_contact(contact_id):
    """Get single contact message (admin only)

    Response:
        {
            "success": true,
            "data": {
                "contact": {...}
            }
        }
    """
    return ContactController.get_contact(contact_id)


@contact_bp.route('/contact/<int:contact_id>/reply', methods=['POST'])
@admin_required
def reply_to_contact(contact_id):
    """Reply to a contact message (admin only)

    Request Body:
        {
            "reply": "Thank you for your inquiry. Here is the information..."
        }

    Response:
        {
            "success": true,
            "message": "Reply sent successfully",
            "data": {
                "contact": {...}
            }
        }
    """
    return ContactController.reply_to_contact(contact_id)


@contact_bp.route('/contact/<int:contact_id>/status', methods=['PUT'])
@admin_required
def update_contact_status(contact_id):
    """Update contact message status (admin only)

    Request Body:
        {
            "status": "resolved"
        }

    Response:
        {
            "success": true,
            "message": "Contact status updated",
            "data": {
                "contact": {...}
            }
        }
    """
    return ContactController.update_contact_status(contact_id)


@contact_bp.route('/contact/<int:contact_id>', methods=['DELETE'])
@admin_required
def delete_contact(contact_id):
    """Delete a contact message (admin only)

    Response:
        {
            "success": true,
            "message": "Contact message deleted successfully"
        }
    """
    return ContactController.delete_contact(contact_id)


@contact_bp.route('/contact/unread-count', methods=['GET'])
@admin_required
def get_unread_count():
    """Get count of unread messages (admin only)

    Response:
        {
            "success": true,
            "data": {
                "unread_count": 5
            }
        }
    """
    return ContactController.get_unread_count()
