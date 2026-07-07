"""
Package Routes
"""
from flask import Blueprint
from controllers.package_controller import PackageController
from middleware.auth import admin_required

package_bp = Blueprint('package', __name__, url_prefix='/api/packages')


@package_bp.route('', methods=['GET'])
def get_packages():
    """Get all tour packages

    Query Params:
        - page: Page number (default: 1)
        - per_page: Items per page (default: 20)
        - category: Filter by category (family, honeymoon, pilgrimage, corporate, weekend, north_india, south_india)
        - featured: Filter featured packages (true/false)
        - search: Search by name, destinations, description

    Response:
        {
            "success": true,
            "data": {
                "items": [...],
                "pagination": {...}
            }
        }
    """
    return PackageController.get_packages()


@package_bp.route('/featured', methods=['GET'])
def get_featured_packages():
    """Get featured tour packages

    Response:
        {
            "success": true,
            "data": {
                "packages": [...]
            }
        }
    """
    return PackageController.get_featured_packages()


@package_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all package categories

    Response:
        {
            "success": true,
            "data": {
                "categories": [
                    {"value": "family", "label": "Family Tours"},
                    ...
                ]
            }
        }
    """
    return PackageController.get_categories()


@package_bp.route('/<package_id>', methods=['GET'])
def get_package(package_id):
    """Get single tour package by ID or slug

    Response:
        {
            "success": true,
            "data": {
                "package": {...}
            }
        }
    """
    return PackageController.get_package(package_id)


@package_bp.route('', methods=['POST'])
@admin_required
def create_package():
    """Create new tour package (admin only)

    Request Body:
        {
            "name": "Munnar Hill Station Tour",
            "slug": "munnar-hill-station",
            "description": "3 days in the beautiful tea gardens...",
            "destinations": "Munnar, Thekkady",
            "duration_days": 3,
            "duration_nights": 2,
            "price_per_person": 8000,
            "category": "family",
            "highlights": "Tea Gardens, Eravikulam National Park",
            "inclusions": "ACCOMMODATION, MEALS, TRANSPORT",
            "exclusions": "PERSONAL EXPENSES, TIPS",
            "min_persons": 2,
            "max_persons": 10,
            "image_url": "https://...",
            "is_active": true,
            "is_featured": false
        }

    Response:
        {
            "success": true,
            "message": "Tour package created successfully",
            "data": {
                "package": {...}
            }
        }
    """
    return PackageController.create_package()


@package_bp.route('/<int:package_id>', methods=['PUT'])
@admin_required
def update_package(package_id):
    """Update tour package (admin only)

    Request Body: Same as create, but all fields optional

    Response:
        {
            "success": true,
            "message": "Tour package updated successfully",
            "data": {
                "package": {...}
            }
        }
    """
    return PackageController.update_package(package_id)


@package_bp.route('/<int:package_id>', methods=['DELETE'])
@admin_required
def delete_package(package_id):
    """Delete tour package (admin only - soft delete)

    Response:
        {
            "success": true,
            "message": "Tour package deleted successfully"
        }
    """
    return PackageController.delete_package(package_id)
