"""
Contact Controller
Handles contact form submissions
"""
from datetime import datetime
from flask import request, jsonify
from sqlalchemy import or_
from models import db
from models.inquiry import ContactMessage
from middleware.auth import get_current_user
from middleware.errors import ValidationError, NotFoundError, UnauthorizedError
from utils.validators import validate_phone, validate_email, sanitize_input, validate_contact_data
from utils.helpers import paginate_query
from utils.email_service import send_contact_reply


class ContactController:
    """Controller for contact form operations"""

    @staticmethod
    def submit_contact():
        """Submit a contact form message"""
        print("Content-Type:", request.content_type)
        print("Raw Data:", request.data)
        print("JSON:", request.get_json(silent=True))

        data = request.get_json(silent=True)

        if not data:
            raise ValidationError('No data provided')

        # Validate required fields
        if not data.get('name'):
            raise ValidationError('Name is required')

        if not data.get('phone'):
            raise ValidationError('Phone number is required')

        if not data.get('subject'):
            raise ValidationError('Subject is required')

        if not data.get('message'):
            raise ValidationError('Message is required')

        # Validate phone
        valid, phone = validate_phone(data['phone'])
        if not valid:
            raise ValidationError(phone)

        # Validate email if provided
        if data.get('email'):
            valid, msg = validate_email(data['email'])
            if not valid:
                raise ValidationError(msg)

        # Create contact message
        contact = ContactMessage(
            name=sanitize_input(data['name']),
            phone=phone,
            email=sanitize_input(data.get('email')),
            subject=data['subject'],
            message=sanitize_input(data['message']),
            status='unread'
        )

        db.session.add(contact)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Thank you for contacting us! We will get back to you soon.',
            'data': {
                'contact': contact.to_dict()
            }
        }), 201

    @staticmethod
    def get_contacts():
        """Get all contact messages (admin only)"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        query = ContactMessage.query

        # Apply filters
        status = request.args.get('status')
        if status:
            query = query.filter_by(status=status)

        subject = request.args.get('subject')
        if subject:
            query = query.filter_by(subject=subject)

        # Search
        search = request.args.get('search')
        if search:
            query = query.filter(
                or_(
                    ContactMessage.name.ilike(f'%{search}%'),
                    ContactMessage.phone.ilike(f'%{search}%'),
                    ContactMessage.email.ilike(f'%{search}%'),
                    ContactMessage.message.ilike(f'%{search}%')
                )
            )

        # Order by created_at desc
        query = query.order_by(ContactMessage.created_at.desc())

        # Paginate
        result = paginate_query(query)

        return jsonify({
            'success': True,
            'data': result
        })

    @staticmethod
    def get_contact(contact_id):
        """Get single contact message by ID"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        contact = ContactMessage.query.get(contact_id)

        if not contact:
            raise NotFoundError('Contact message not found')

        # Mark as read if unread
        if contact.status == 'unread':
            contact.status = 'read'
            db.session.commit()

        return jsonify({
            'success': True,
            'data': {
                'contact': contact.to_dict()
            }
        })

    @staticmethod
    def reply_to_contact(contact_id):
        """Reply to a contact message (admin only)"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        contact = ContactMessage.query.get(contact_id)

        if not contact:
            raise NotFoundError('Contact message not found')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        if not data.get('reply'):
            raise ValidationError('Reply message is required')

        # Update contact with reply
        contact.admin_reply = sanitize_input(data['reply'])
        contact.replied_at = datetime.utcnow()
        contact.replied_by = user.id
        contact.status = 'replied'

        db.session.commit()

        # Send reply email
        if contact.email:
            send_contact_reply(contact, data['reply'])

        return jsonify({
            'success': True,
            'message': 'Reply sent successfully',
            'data': {
                'contact': contact.to_dict()
            }
        })

    @staticmethod
    def update_contact_status(contact_id):
        """Update contact message status"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        contact = ContactMessage.query.get(contact_id)

        if not contact:
            raise NotFoundError('Contact message not found')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        if 'status' in data:
            contact.status = data['status']

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Contact status updated',
            'data': {
                'contact': contact.to_dict()
            }
        })

    @staticmethod
    def delete_contact(contact_id):
        """Delete a contact message (admin only)"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        contact = ContactMessage.query.get(contact_id)

        if not contact:
            raise NotFoundError('Contact message not found')

        db.session.delete(contact)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Contact message deleted successfully'
        })

    @staticmethod
    def get_unread_count():
        """Get count of unread messages (admin only)"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        count = ContactMessage.query.filter_by(status='unread').count()

        return jsonify({
            'success': True,
            'data': {
                'unread_count': count
            }
        })
