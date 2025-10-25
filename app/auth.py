"""
New Authentication System for CodeQuest
Clean, simple, and secure authentication with JWT tokens
"""

import os
import json
import bcrypt
import jwt
import logging
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify, current_app

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# File paths
USERS_DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'users.json')

class AuthManager:
    """Handles all authentication operations"""
    
    def __init__(self):
        self.init_users_db()
    
    def init_users_db(self):
        """Initialize users database if it doesn't exist"""
        if not os.path.exists(USERS_DB_PATH):
            with open(USERS_DB_PATH, 'w') as f:
                json.dump({}, f)
            logger.info("Created new users database")
    
    def load_users(self):
        """Load users from JSON file"""
        try:
            with open(USERS_DB_PATH, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_users(self, users):
        """Save users to JSON file"""
        with open(USERS_DB_PATH, 'w') as f:
            json.dump(users, f, indent=2)
    
    def hash_password(self, password):
        """Hash a password using bcrypt"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def verify_password(self, password, hashed):
        """Verify a password against its hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    def generate_token(self, user_id):
        """Generate JWT token for user"""
        try:
            payload = {
                'user_id': user_id,
                'exp': datetime.utcnow() + timedelta(days=7),
                'iat': datetime.utcnow()
            }
            token = jwt.encode(
                payload,
                current_app.config.get('SECRET_KEY'),
                algorithm='HS256'
            )
            return token
        except Exception as e:
            logger.error(f"Error generating token: {e}")
            return None
    
    def verify_token(self, token):
        """Verify JWT token and return user ID"""
        try:
            payload = jwt.decode(
                token, 
                current_app.config.get('SECRET_KEY'), 
                algorithms=['HS256']
            )
            # Be resilient to older/different token shapes
            if not isinstance(payload, dict):
                logger.error(f"Token payload is not a dict: {type(payload)}")
                return None
            user_id = payload.get('user_id') or payload.get('sub') or payload.get('uid') or payload.get('id')
            logger.info(f"Token verified successfully, user_id: {user_id}")
            return user_id
        except jwt.ExpiredSignatureError as e:
            logger.error(f"Token expired: {e}")
            return None
        except jwt.InvalidTokenError as e:
            logger.error(f"Invalid token: {e}")
            return None
    
    def register_user(self, username, email, password, fullname):
        """Register a new user"""
        users = self.load_users()
        
        # Check if user already exists
        for user_id, user_data in users.items():
            if user_data.get('username') == username:
                return {'success': False, 'message': 'Username already exists'}
            if user_data.get('email') == email:
                return {'success': False, 'message': 'Email already registered'}
        
        # Create new user
        user_id = str(len(users) + 1).zfill(6)
        hashed_password = self.hash_password(password)
        
        user_data = {
            'username': username,
            'email': email,
            'password': hashed_password,
            'fullname': fullname,
            'created_at': datetime.now().isoformat(),
            'last_login': None,
            'test_progress': {
                'java': {'basic': False, 'intermediate': False, 'advanced': False},
                'python': {'basic': False, 'intermediate': False, 'advanced': False},
                'cpp': {'basic': False, 'intermediate': False, 'advanced': False}
            },
            'total_tests': 0,
            'total_score': 0,
            'attempts': []
        }
        
        users[user_id] = user_data
        self.save_users(users)
        
        logger.info(f"New user registered: {username} ({email})")
        
        return {
            'success': True, 
            'message': 'User registered successfully',
            'user_id': user_id,
            'user': {
                'id': user_id,
                'username': username,
                'email': email,
                'fullname': fullname
            }
        }
    
    def login_user(self, username_or_email, password):
        """Login user and return token"""
        users = self.load_users()
        
        # Find user by username or email
        user_id = None
        user_data = None
        
        for uid, udata in users.items():
            if udata.get('username') == username_or_email or udata.get('email') == username_or_email:
                user_id = uid
                user_data = udata
                break
        
        if not user_data:
            return {'success': False, 'message': 'Invalid credentials'}
        
        # Verify password
        if not self.verify_password(password, user_data['password']):
            return {'success': False, 'message': 'Invalid credentials'}
        
        # Update last login
        user_data['last_login'] = datetime.now().isoformat()
        users[user_id] = user_data
        self.save_users(users)
        
        # Generate token
        token = self.generate_token(user_id)
        
        logger.info(f"User logged in: {user_data['username']}")
        
        return {
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user_id,
                'username': user_data['username'],
                'email': user_data['email'],
                'fullname': user_data['fullname'],
                'test_progress': user_data['test_progress'],
                'total_tests': user_data['total_tests'],
                'total_score': user_data['total_score'],
                'attempts': user_data.get('attempts', [])
            }
        }
    
    def get_user_by_token(self, token):
        """Get user data by token"""
        user_id = self.verify_token(token)
        if not user_id:
            return None
        
        users = self.load_users()
        user_data = users.get(user_id)
        
        if not user_data:
            return None
        
        return {
            'id': user_id,
            'username': user_data['username'],
            'email': user_data['email'],
            'fullname': user_data['fullname'],
            'test_progress': user_data['test_progress'],
            'total_tests': user_data['total_tests'],
            'total_score': user_data['total_score']
        }

# Global auth manager instance
auth_manager = AuthManager()

def token_required(f):
    """Decorator to require authentication for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        
        # Try to get token from Authorization header
        if auth_header:
            try:
                token = auth_header.split(' ')[1]  # Bearer <token>
                logger.info(f"Token extracted from header, length: {len(token) if token else 0}")
            except IndexError:
                logger.error("Invalid Authorization header format")
                return jsonify({'success': False, 'message': 'Invalid token format'}), 401
        
        # If no header token, try to get from cookie
        if not token:
            token = request.cookies.get('auth_token')
            if token:
                logger.info(f"Token extracted from cookie, length: {len(token)}")
        
        if not token:
            logger.error("No token provided in Authorization header or cookie")
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        
        user = auth_manager.get_user_by_token(token)
        if not user:
            logger.error("User not found or token invalid")
            return jsonify({'success': False, 'message': 'Invalid or expired token'}), 401
        
        logger.info(f"Auth successful for user: {user.get('username')}")
        return f(user, *args, **kwargs)
    
    return decorated_function

def optional_auth(f):
    """Decorator for optional authentication"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        
        user = None
        
        # Try to get token from Authorization header
        if auth_header:
            try:
                token = auth_header.split(' ')[1]
                user = auth_manager.get_user_by_token(token)
            except (IndexError, Exception):
                pass
        
        # If no header token, try to get from cookie
        if not user and not token:
            token = request.cookies.get('auth_token')
            if token:
                user = auth_manager.get_user_by_token(token)
        
        return f(user, *args, **kwargs)
    
    return decorated_function
