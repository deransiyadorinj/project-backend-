"""
Database Models for Tamil Ji Holidays
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class BaseModel(db.Model):
    """Base model with common fields"""
    __abstract__ = True

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def save(self):
        """Save the model to database"""
        db.session.add(self)
        db.session.commit()
        return self

    def delete(self):
        """Delete the model from database"""
        db.session.delete(self)
        db.session.commit()
