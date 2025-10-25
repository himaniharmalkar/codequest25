"""
Authentication Routes for CodeQuest
Clean, simple authentication endpoints
"""

from flask import Blueprint, request, jsonify, render_template, make_response
from app.auth import auth_manager, token_required
import logging

# Setup logging
logger = logging.getLogger(__name__)

# Create authentication blueprint
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET'])
def login_page():
    """Render login page"""
    return render_template('auth/login.html')

@auth_bp.route('/signup', methods=['GET'])
def signup_page():
    """Render signup page"""
    return render_template('auth/signup.html')

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        
        if not data:
            logger.error("Registration failed: No data provided")
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        logger.info(f"Attempting to register user with data: {data.get('username', 'unknown')}")
        
        # Import validators
        from app.validators import validate_username, validate_email, validate_password, validate_fullname
        
        # Validate username
        valid, message = validate_username(data.get('username'))
        if not valid:
            logger.error(f"Registration failed: {message}")
            return jsonify({'success': False, 'message': message}), 400
            
        # Validate email
        valid, message = validate_email(data.get('email'))
        if not valid:
            logger.error(f"Registration failed: {message}")
            return jsonify({'success': False, 'message': message}), 400
            
        # Validate password
        valid, message = validate_password(data.get('password'))
        if not valid:
            logger.error(f"Registration failed: {message}")
            return jsonify({'success': False, 'message': message}), 400
            
        # Validate fullname
        valid, message = validate_fullname(data.get('fullname'))
        if not valid:
            logger.error(f"Registration failed: {message}")
            return jsonify({'success': False, 'message': message}), 400
        
        # Register user
        result = auth_manager.register_user(
            username=data['username'],
            email=data['email'],
            password=data['password'],
            fullname=data['fullname']
        )
        
        if result['success']:
            logger.info(f"User registered successfully: {data['username']}")
            return jsonify(result), 201
        else:
            logger.error(f"Registration failed: {result['message']}")
            return jsonify(result), 400
            
    except Exception as e:
        logger.error(f"Registration error: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'message': 'Internal server error: ' + str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'success': False, 'message': 'No data provided'}), 400
        
        # Validate required fields
        if not data.get('username') or not data.get('password'):
            return jsonify({'success': False, 'message': 'Username and password are required'}), 400
        
        # Login user
        result = auth_manager.login_user(
            username_or_email=data['username'],
            password=data['password']
        )
        
        if result['success']:
            # Create response
            response = make_response(jsonify(result), 200)
            
            # Set authentication cookie with token
            # Max-Age: 7 days (same as JWT expiration)
            response.set_cookie(
                'auth_token',
                result['token'],
                max_age=7*24*60*60,  # 7 days in seconds
                httponly=False,  # Set to True in production for security
                secure=False,  # Set to True in production (HTTPS only)
                samesite='Lax'  # CSRF protection
            )
            
            return response
        else:
            return jsonify(result), 401
            
    except Exception as e:
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@auth_bp.route('/verify', methods=['POST'])
def verify_token():
    """Verify JWT token"""
    try:
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify({'success': False, 'message': 'Authorization header is required'}), 401
        
        try:
            token = auth_header.split(' ')[1]  # Bearer <token>
        except IndexError:
            return jsonify({'success': False, 'message': 'Invalid token format'}), 401
        
        user = auth_manager.get_user_by_token(token)
        
        if user:
            return jsonify({
                'success': True,
                'message': 'Token is valid',
                'user': user
            }), 200
        else:
            return jsonify({'success': False, 'message': 'Invalid or expired token'}), 401
            
    except Exception as e:
        return jsonify({'success': False, 'message': 'Internal server error'}), 500

@auth_bp.route('/logout', methods=['POST'])
def logout():
    """Logout user (client-side token removal)"""
    response = make_response(jsonify({
        'success': True,
        'message': 'Logged out successfully'
    }), 200)
    
    # Clear authentication cookie
    response.set_cookie('auth_token', '', max_age=0)
    
    return response

@auth_bp.route('/profile', methods=['GET'])
@token_required
def profile(user):
    """Return authenticated user's profile with progress and attempts"""
    try:
        users = auth_manager.load_users()
        user_data = users.get(user['id'])
        if not user_data:
            return jsonify({'success': False, 'message': 'User not found'}), 404

        # Ensure attempts array exists
        attempts = user_data.get('attempts', [])

        return jsonify({
            'success': True,
            'user': {
                'id': user['id'],
                'username': user_data.get('username'),
                'email': user_data.get('email'),
                'fullname': user_data.get('fullname'),
                'test_progress': user_data.get('test_progress', {}),
                'total_tests': user_data.get('total_tests', 0),
                'total_score': user_data.get('total_score', 0),
                'attempts': attempts
            }
        }), 200
    except Exception:
        return jsonify({'success': False, 'message': 'Internal server error'}), 500
