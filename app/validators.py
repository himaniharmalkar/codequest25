"""
Validation utilities for input data
"""

import re
import logging

logger = logging.getLogger(__name__)

def validate_username(username):
    """
    Validate username format
    - Must be between 3 and 20 characters
    - Can only contain letters, numbers, and underscores
    - Must start with a letter
    """
    if not username or not isinstance(username, str):
        return False, "Username is required"
        
    if not 3 <= len(username) <= 20:
        return False, "Username must be between 3 and 20 characters"
        
    if not re.match(r'^[a-zA-Z][a-zA-Z0-9_]*$', username):
        return False, "Username must start with a letter and can only contain letters, numbers, and underscores"
        
    return True, None

def validate_email(email):
    """
    Validate email format
    - Must be a valid email address
    - Must be less than 100 characters
    """
    if not email or not isinstance(email, str):
        return False, "Email is required"
        
    if len(email) > 100:
        return False, "Email must be less than 100 characters"
        
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        return False, "Invalid email format"
        
    return True, None

def validate_password(password):
    """
    Validate password strength
    - Must be at least 6 characters
    - Must contain at least one letter and one number
    """
    if not password or not isinstance(password, str):
        return False, "Password is required"
        
    if len(password) < 6:
        return False, "Password must be at least 6 characters"
        
    if not re.search(r'[A-Za-z]', password) or not re.search(r'[0-9]', password):
        return False, "Password must contain at least one letter and one number"
        
    return True, None

def validate_fullname(fullname):
    """
    Validate fullname format
    - Must be between 2 and 50 characters
    - Can only contain letters, spaces, and hyphens
    """
    if not fullname or not isinstance(fullname, str):
        return False, "Full name is required"
        
    if not 2 <= len(fullname) <= 50:
        return False, "Full name must be between 2 and 50 characters"
        
    if not re.match(r'^[a-zA-Z\s-]+$', fullname):
        return False, "Full name can only contain letters, spaces, and hyphens"
        
    return True, None