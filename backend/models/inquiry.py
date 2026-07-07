"""
Inquiry Models - Quote Requests and Contact Messages
"""
from models import db, BaseModel


class QuoteRequest(BaseModel, db.Model):
    """Quick quote request model"""
    __tablename__ = 'quote_requests'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False, index=True)
    email = db.Column(db.String(100))
    destination = db.Column(db.String(200), nullable=False)
    group_size = db.Column(db.Integer)
    travel_date = db.Column(db.Date)
    description = db.Column(db.Text)
    estimated_budget = db.Column(db.Numeric(12, 2))
    quoted_price = db.Column(db.Numeric(12, 2))
    status = db.Column(
        db.Enum('pending', 'quoted', 'accepted', 'rejected', 'expired'),
        default='pending',
        index=True
    )
    admin_notes = db.Column(db.Text)

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'destination': self.destination,
            'group_size': self.group_size,
            'travel_date': self.travel_date.isoformat() if self.travel_date else None,
            'description': self.description,
            'estimated_budget': float(self.estimated_budget) if self.estimated_budget else None,
            'quoted_price': float(self.quoted_price) if self.quoted_price else None,
            'status': self.status,
            'admin_notes': self.admin_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<QuoteRequest {self.id} - {self.destination}>'


class ContactMessage(BaseModel, db.Model):
    """Contact form message model"""
    __tablename__ = 'contact_messages'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False, index=True)
    email = db.Column(db.String(100))
    subject = db.Column(
        db.Enum('tour_enquiry', 'vehicle_rental', 'package_information',
                'complaint_feedback', 'other'),
        nullable=False,
        index=True
    )
    message = db.Column(db.Text, nullable=False)
    status = db.Column(
        db.Enum('unread', 'read', 'replied', 'resolved', 'spam'),
        default='unread',
        index=True
    )
    admin_reply = db.Column(db.Text)
    replied_at = db.Column(db.DateTime)
    replied_by = db.Column(db.Integer)

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'phone': self.phone,
            'email': self.email,
            'subject': self.subject,
            'message': self.message,
            'status': self.status,
            'admin_reply': self.admin_reply,
            'replied_at': self.replied_at.isoformat() if self.replied_at else None,
            'replied_by': self.replied_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<ContactMessage {self.id} - {self.subject}>'
