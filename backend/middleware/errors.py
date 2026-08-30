"""
Error Handlers Middleware
"""
from flask import jsonify, Blueprint
from werkzeug.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError, OperationalError
import traceback
import sys

errors_bp = Blueprint('errors', __name__)


class APIError(Exception):
    """Custom API Error"""
    def __init__(self, message, status_code=400, error_code=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code or 'API_ERROR'

    def to_dict(self):
        return {
            'success': False,
            'message': self.message,
            'error': self.error_code
        }


class ValidationError(APIError):
    """Validation error"""
    def __init__(self, message, errors=None):
        super().__init__(message, 400, 'VALIDATION_ERROR')
        self.errors = errors or []

    def to_dict(self):
        result = super().to_dict()
        if self.errors:
            result['errors'] = self.errors
        return result


class NotFoundError(APIError):
    """Resource not found"""
    def __init__(self, message='Resource not found'):
        super().__init__(message, 404, 'NOT_FOUND')


class UnauthorizedError(APIError):
    """Unauthorized access"""
    def __init__(self, message='Unauthorized access'):
        super().__init__(message, 401, 'UNAUTHORIZED')


class ForbiddenError(APIError):
    """Forbidden access"""
    def __init__(self, message='Access forbidden'):
        super().__init__(message, 403, 'FORBIDDEN')


class ConflictError(APIError):
    """Conflict error (duplicate)"""
    def __init__(self, message='Resource already exists'):
        super().__init__(message, 409, 'CONFLICT')


class DatabaseError(APIError):
    """Database error"""
    def __init__(self, message='Database error occurred'):
        super().__init__(message, 500, 'DATABASE_ERROR')


def register_error_handlers(app):
    """Register error handlers with Flask app"""

    @app.errorhandler(APIError)
    def handle_api_error(error):
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response

    @app.errorhandler(400)
    def handle_bad_request(error):
        return jsonify({
            'success': False,
            'message': 'Bad request. Please check your input.',
            'error': 'BAD_REQUEST'
        }), 400

    @app.errorhandler(401)
    def handle_unauthorized(error):
        return jsonify({
            'success': False,
            'message': 'Authentication required.',
            'error': 'UNAUTHORIZED'
        }), 401

    @app.errorhandler(403)
    def handle_forbidden(error):
        return jsonify({
            'success': False,
            'message': 'You do not have permission to access this resource.',
            'error': 'FORBIDDEN'
        }), 403

    @app.errorhandler(404)
    def handle_not_found(error):
        return jsonify({
            'success': False,
            'message': 'The requested resource was not found.',
            'error': 'NOT_FOUND'
        }), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(error):
        return jsonify({
            'success': False,
            'message': 'Method not allowed.',
            'error': 'METHOD_NOT_ALLOWED'
        }), 405

    @app.errorhandler(422)
    def handle_unprocessable_entity(error):
        return jsonify({
            'success': False,
            'message': 'Unable to process the request. Please check your data.',
            'error': 'UNPROCESSABLE_ENTITY'
        }), 422

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(error):
        # Print actual exception to terminal for instant debugging
        print("\n" + "=" * 60, file=sys.stderr)
        print("DATABASE EXCEPTION CAUGHT:", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        print("=" * 60 + "\n", file=sys.stderr)
        app.logger.error(f'Database error: {traceback.format_exc()}')

        # Rollback any active transaction
        try:
            from models import db
            db.session.rollback()
        except Exception:
            pass

        return jsonify({
            'success': False,
            'message': 'Database connection failed or error executing query',
            'error': 'DATABASE_ERROR'
        }), 500

    @app.errorhandler(500)
    def handle_internal_error(error):
        # Log the error for debugging
        print("\n" + "=" * 60, file=sys.stderr)
        print(f"INTERNAL SERVER ERROR: {str(error)}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        print("=" * 60 + "\n", file=sys.stderr)
        app.logger.error(f'Internal server error: {str(error)}')
        return jsonify({
            'success': False,
            'message': 'An internal server error occurred. Please try again later.',
            'error': 'INTERNAL_ERROR'
        }), 500

    @app.errorhandler(Exception)
    def handle_generic_error(error):
        # Log the full traceback for debugging and print to terminal
        print("\n" + "=" * 60, file=sys.stderr)
        print(f"UNEXPECTED ERROR: {str(error)}", file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        print("=" * 60 + "\n", file=sys.stderr)
        app.logger.error(f'Unexpected error: {traceback.format_exc()}')

        message = str(error) if app.debug else 'An unexpected error occurred.'
        return jsonify({
            'success': False,
            'message': message,
            'error': 'SERVER_ERROR'
        }), 500


@errors_bp.app_errorhandler(HTTPException)
def handle_http_exception(error):
    """Handle HTTP exceptions"""
    return jsonify({
        'success': False,
        'message': error.description,
        'error': error.name.upper().replace(' ', '_')
    }), error.code
