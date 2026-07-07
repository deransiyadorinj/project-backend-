"""
Tour Package Model
"""
from models import db, BaseModel


class TourPackage(BaseModel, db.Model):
    """Tour package model"""
    __tablename__ = 'tour_packages'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    destinations = db.Column(db.Text)
    duration_days = db.Column(db.Integer, nullable=False)
    duration_nights = db.Column(db.Integer, nullable=False)
    price_per_person = db.Column(db.Numeric(10, 2), nullable=False)
    category = db.Column(
        db.Enum('family', 'honeymoon', 'pilgrimage', 'corporate',
                'weekend', 'north_india', 'south_india'),
        nullable=False,
        index=True
    )
    highlights = db.Column(db.Text)
    inclusions = db.Column(db.Text)
    exclusions = db.Column(db.Text)
    min_persons = db.Column(db.Integer, default=1)
    max_persons = db.Column(db.Integer, default=50)
    image_url = db.Column(db.String(500))
    is_active = db.Column(db.Boolean, default=True, index=True)
    is_featured = db.Column(db.Boolean, default=False)

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'slug': self.slug,
            'description': self.description,
            'destinations': self.destinations,
            'duration_days': self.duration_days,
            'duration_nights': self.duration_nights,
            'price_per_person': float(self.price_per_person),
            'category': self.category,
            'highlights': self.highlights,
            'inclusions': self.inclusions,
            'exclusions': self.exclusions,
            'min_persons': self.min_persons,
            'max_persons': self.max_persons,
            'image_url': self.image_url,
            'is_active': self.is_active,
            'is_featured': self.is_featured,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

    def __repr__(self):
        return f'<TourPackage {self.name}>'
