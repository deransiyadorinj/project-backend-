"""
Booking Models - Tour Bookings and Vehicle Bookings
"""
import random
import string
from datetime import datetime
from models import db, BaseModel


def generate_booking_reference(prefix='TJ'):
    """Generate unique booking reference"""
    date_part = datetime.now().strftime('%Y%m%d')
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'{prefix}{date_part}{random_part}'


class TourBooking(BaseModel, db.Model):
    """Tour booking model"""
    __tablename__ = 'tour_bookings'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    booking_reference = db.Column(db.String(20), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False, index=True)
    email = db.Column(db.String(100))
    trip_type = db.Column(
        db.Enum(
            'family_tour',
            'honeymoon_package',
            'pilgrimage_tour',
            'corporate_travel',
            'weekend_getaway',
            'custom_tour'
        ),
        nullable=False
    )
    
    from_location = db.Column(db.String(200), nullable=False)
    destination = db.Column(db.String(200), nullable=False)
    travel_date = db.Column(db.Date, nullable=False, index=True)
    return_date = db.Column(db.Date)
    passenger_count = db.Column(db.Integer, nullable=False)
    vehicle_preference = db.Column(
        db.Enum(
            'any',
            'sedan',
            'innova',
            'fortuner',
            'tempo_traveller',
            'mini_bus',
            'luxury_coach',
            'volvo_sleeper'
        ),
        default='any'
    )
    
    special_requirements = db.Column(db.Text)
    tour_package_id = db.Column(db.Integer, db.ForeignKey('tour_packages.id', ondelete='SET NULL'))
    estimated_cost = db.Column(db.Numeric(12, 2))
    final_cost = db.Column(db.Numeric(12, 2))
    status = db.Column(
        db.Enum('pending', 'confirmed', 'in_progress', 'completed', 'cancelled'),
        default='pending',
        index=True
    )
    payment_status = db.Column(
        db.Enum('pending', 'partial', 'paid', 'refunded'),
        default='pending'
    )
    notes = db.Column(db.Text)
    admin_notes = db.Column(db.Text)

    # Relationship
    tour_package = db.relationship('TourPackage', backref='bookings')

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.booking_reference:
            self.booking_reference = generate_booking_reference('TB')

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'booking_reference': self.booking_reference,
            'user_id': self.user_id,
            'full_name': self.full_name,
            'phone': self.phone,
            'email': self.email,
            'trip_type': self.trip_type,
            'from_location': self.from_location,
            'destination': self.destination,
            'travel_date': self.travel_date.isoformat() if self.travel_date else None,
            'return_date': self.return_date.isoformat() if self.return_date else None,
            'passenger_count': self.passenger_count,
            'vehicle_preference': self.vehicle_preference,
            'special_requirements': self.special_requirements,
            'tour_package_id': self.tour_package_id,
            'estimated_cost': float(self.estimated_cost) if self.estimated_cost else None,
            'final_cost': float(self.final_cost) if self.final_cost else None,
            'status': self.status,
            'payment_status': self.payment_status,
            'notes': self.notes,
            'admin_notes': self.admin_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<TourBooking {self.booking_reference}>'


class VehicleBooking(BaseModel, db.Model):
    """Vehicle booking/rental model"""
    __tablename__ = 'vehicle_bookings'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    booking_reference = db.Column(db.String(20), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    full_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False, index=True)
    email = db.Column(db.String(100))
    vehicle_type = db.Column(
    db.Enum(
        'sedan',
        'innova',
        'fortuner',
        'tempo_traveller',
        'mini_bus',
        'luxury_coach',
        'super_luxury',
        'volvo_sleeper',
        'volvo_multi_axle'
    ),
    nullable=False
)

    rental_type = db.Column(
    db.Enum(
        'local',
        'outstation_one_way',
        'outstation_round_trip',
        'full_day',
        'airport_transfer',
        'wedding_event'
    ),
    nullable=False
)
    pickup_location = db.Column(db.String(200), nullable=False)
    drop_location = db.Column(db.String(200))
    pickup_date = db.Column(db.Date, nullable=False, index=True)
    pickup_time = db.Column(db.Time)
    passenger_count = db.Column(db.Integer, default=1)
    estimated_km = db.Column(db.Numeric(10, 2))
    estimated_cost = db.Column(db.Numeric(12, 2))
    final_cost = db.Column(db.Numeric(12, 2))
    status = db.Column(
        db.Enum('pending', 'confirmed', 'in_progress', 'completed', 'cancelled'),
        default='pending',
        index=True
    )
    payment_status = db.Column(
        db.Enum('pending', 'partial', 'paid', 'refunded'),
        default='pending'
    )
    additional_notes = db.Column(db.Text)
    admin_notes = db.Column(db.Text)
    driver_name = db.Column(db.String(100))
    driver_phone = db.Column(db.String(20))
    vehicle_number = db.Column(db.String(20))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.booking_reference:
            self.booking_reference = generate_booking_reference('VH')

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'booking_reference': self.booking_reference,
            'user_id': self.user_id,
            'full_name': self.full_name,
            'phone': self.phone,
            'email': self.email,
            'vehicle_type': self.vehicle_type,
            'rental_type': self.rental_type,
            'pickup_location': self.pickup_location,
            'drop_location': self.drop_location,
            'pickup_date': self.pickup_date.isoformat() if self.pickup_date else None,
            'pickup_time': self.pickup_time.isoformat() if self.pickup_time else None,
            'passenger_count': self.passenger_count,
            'estimated_km': float(self.estimated_km) if self.estimated_km else None,
            'estimated_cost': float(self.estimated_cost) if self.estimated_cost else None,
            'final_cost': float(self.final_cost) if self.final_cost else None,
            'status': self.status,
            'payment_status': self.payment_status,
            'additional_notes': self.additional_notes,
            'admin_notes': self.admin_notes,
            'driver_name': self.driver_name,
            'driver_phone': self.driver_phone,
            'vehicle_number': self.vehicle_number,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<VehicleBooking {self.booking_reference}>'
