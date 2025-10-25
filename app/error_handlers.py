"""
Error handlers for the application
"""

from flask import jsonify
import logging
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)

def register_error_handlers(app):
    """Register error handlers for the application"""
    
    @app.errorhandler(Exception)
    def handle_exception(e):
        """Handle all exceptions"""
        logger.error(f"Unhandled exception: {str(e)}", exc_info=True)
        
        # Handle HTTP exceptions
        if isinstance(e, HTTPException):
            response = {
                'success': False,
                'message': e.description,
                'error': e.name,
                'status_code': e.code
            }
            return jsonify(response), e.code
            
        # Handle all other exceptions
        response = {
            'success': False,
            'message': 'Internal server error occurred',
            'error': str(e),
            'status_code': 500
        }
        return jsonify(response), 500

    @app.errorhandler(404)
    def not_found_error(e):
        """Handle 404 errors"""
        return jsonify({
            'success': False,
            'message': 'The requested resource was not found',
            'error': 'Not Found',
            'status_code': 404
        }), 404

    @app.errorhandler(400)
    def bad_request_error(e):
        """Handle 400 errors"""
        return jsonify({
            'success': False,
            'message': 'The request was invalid',
            'error': 'Bad Request',
            'status_code': 400
        }), 400

    @app.errorhandler(401)
    def unauthorized_error(e):
        """Handle 401 errors"""
        return jsonify({
            'success': False,
            'message': 'Authentication is required',
            'error': 'Unauthorized',
            'status_code': 401
        }), 401

    @app.errorhandler(403)
    def forbidden_error(e):
        """Handle 403 errors"""
        return jsonify({
            'success': False,
            'message': 'You do not have permission to access this resource',
            'error': 'Forbidden',
            'status_code': 403
        }), 403