"""
Package Controller
Handles tour package operations
"""
from flask import request, jsonify
from sqlalchemy import or_
from models import db
from models.package import TourPackage
from middleware.auth import get_current_user
from middleware.errors import ValidationError, NotFoundError, UnauthorizedError
from utils.validators import sanitize_input
from utils.helpers import paginate_query


class PackageController:
    """Controller for tour package operations"""

    @staticmethod
    def get_packages():
        """Get all tour packages"""
        query = TourPackage.query.filter_by(is_active=True)

        # Filter by category
        category = request.args.get('category')
        if category:
            query = query.filter_by(category=category)

        # Filter by featured
        featured = request.args.get('featured')
        if featured:
            query = query.filter_by(is_featured=True)

        # Search
        search = request.args.get('search')
        if search:
            query = query.filter(
                or_(
                    TourPackage.name.ilike(f'%{search}%'),
                    TourPackage.destinations.ilike(f'%{search}%'),
                    TourPackage.description.ilike(f'%{search}%')
                )
            )

        # Order by featured first, then by name
        query = query.order_by(TourPackage.is_featured.desc(), TourPackage.name)

        # Paginate
        result = paginate_query(query, default_per_page=20)

        return jsonify({
            'success': True,
            'data': result
        })

    @staticmethod
    def get_package(package_id):
        """Get single tour package by ID or slug"""
        package = TourPackage.query.filter(
            or_(
                TourPackage.id == package_id if str(package_id).isdigit() else False,
                TourPackage.slug == package_id
            )
        ).first()

        if not package:
            raise NotFoundError('Tour package not found')

        return jsonify({
            'success': True,
            'data': {
                'package': package.to_dict()
            }
        })

    @staticmethod
    def create_package():
        """Create new tour package (admin only)"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Validate required fields
        if not data.get('name'):
            raise ValidationError('Package name is required')

        if not data.get('category'):
            raise ValidationError('Category is required')

        if data.get('duration_days') is None:
            raise ValidationError('Duration (days) is required')

        if data.get('price_per_person') is None:
            raise ValidationError('Price per person is required')

        # Generate slug from name
        slug = data.get('slug', '').strip()
        if not slug:
            slug = data['name'].lower().replace(' ', '-').replace(',', '')

        # Check for existing slug
        if TourPackage.query.filter_by(slug=slug).first():
            raise ValidationError('A package with this slug already exists')

        # Create package
        package = TourPackage(
            name=sanitize_input(data['name']),
            slug=slug,
            description=sanitize_input(data.get('description')),
            destinations=sanitize_input(data.get('destinations')),
            duration_days=int(data['duration_days']),
            duration_nights=int(data.get('duration_nights', 0)),
            price_per_person=float(data['price_per_person']),
            category=data['category'],
            highlights=sanitize_input(data.get('highlights')),
            inclusions=sanitize_input(data.get('inclusions')),
            exclusions=sanitize_input(data.get('exclusions')),
            min_persons=int(data.get('min_persons', 1)),
            max_persons=int(data.get('max_persons', 50)),
            image_url=data.get('image_url'),
            is_active=data.get('is_active', True),
            is_featured=data.get('is_featured', False)
        )

        db.session.add(package)
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Tour package created successfully',
            'data': {
                'package': package.to_dict()
            }
        }), 201

    @staticmethod
    def update_package(package_id):
        """Update tour package (admin only)"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        package = TourPackage.query.get(package_id)

        if not package:
            raise NotFoundError('Tour package not found')

        data = request.get_json()

        if not data:
            raise ValidationError('No data provided')

        # Update allowed fields
        if 'name' in data:
            package.name = sanitize_input(data['name'])

        if 'description' in data:
            package.description = sanitize_input(data['description'])

        if 'destinations' in data:
            package.destinations = sanitize_input(data['destinations'])

        if 'duration_days' in data:
            package.duration_days = int(data['duration_days'])

        if 'duration_nights' in data:
            package.duration_nights = int(data['duration_nights'])

        if 'price_per_person' in data:
            package.price_per_person = float(data['price_per_person'])

        if 'category' in data:
            package.category = data['category']

        if 'highlights' in data:
            package.highlights = sanitize_input(data['highlights'])

        if 'inclusions' in data:
            package.inclusions = sanitize_input(data['inclusions'])

        if 'exclusions' in data:
            package.exclusions = sanitize_input(data['exclusions'])

        if 'min_persons' in data:
            package.min_persons = int(data['min_persons'])

        if 'max_persons' in data:
            package.max_persons = int(data['max_persons'])

        if 'image_url' in data:
            package.image_url = data['image_url']

        if 'is_active' in data:
            package.is_active = bool(data['is_active'])

        if 'is_featured' in data:
            package.is_featured = bool(data['is_featured'])

        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Tour package updated successfully',
            'data': {
                'package': package.to_dict()
            }
        })

    @staticmethod
    def delete_package(package_id):
        """Delete tour package (admin only) - soft delete"""
        from models.user import Admin

        user = get_current_user()

        if not user or not isinstance(user, Admin):
            raise UnauthorizedError('Admin access required')

        package = TourPackage.query.get(package_id)

        if not package:
            raise NotFoundError('Tour package not found')

        # Soft delete
        package.is_active = False
        db.session.commit()

        return jsonify({
            'success': True,
            'message': 'Tour package deleted successfully'
        })

    @staticmethod
    def get_featured_packages():
        """Get featured tour packages"""
        packages = TourPackage.query.filter_by(
            is_active=True,
            is_featured=True
        ).order_by(TourPackage.name).limit(10).all()

        return jsonify({
            'success': True,
            'data': {
                'packages': [p.to_dict() for p in packages]
            }
        })

    @staticmethod
    def get_categories():
        """Get all package categories"""
        categories = [
            {'value': 'family', 'label': 'Family Tours'},
            {'value': 'honeymoon', 'label': 'Honeymoon Packages'},
            {'value': 'pilgrimage', 'label': 'Pilgrimage Tours'},
            {'value': 'corporate', 'label': 'Corporate Travel'},
            {'value': 'weekend', 'label': 'Weekend Getaways'},
            {'value': 'north_india', 'label': 'North India Tours'},
            {'value': 'south_india', 'label': 'South India Tours'}
        ]

        return jsonify({
            'success': True,
            'data': {
                'categories': categories
            }
        })
