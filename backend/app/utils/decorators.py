from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.models import User

def jwt_required_custom(fn):
    """Custom JWT required decorator with user loading"""
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        current_user_id = int(get_jwt_identity())
        user = User.query.get(current_user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # === VERIFICATION CHECK DISABLED FOR LOCAL DEVELOPMENT ===
        # if not user.is_verified:
        #     return jsonify({'error': 'Email not verified'}), 403
        
        return fn(current_user=user, *args, **kwargs)
    return wrapper


def role_required(*roles):
    """Decorator to check if user has required role"""
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            current_user_id = int(get_jwt_identity())
            user = User.query.get(current_user_id)
            
            if not user:
                return jsonify({'error': 'User not found'}), 404
            
            # === VERIFICATION CHECK DISABLED FOR LOCAL DEVELOPMENT ===
            # if not user.is_verified:
            #     return jsonify({'error': 'Email not verified'}), 403
            
            if user.role not in roles:
                return jsonify({
                    'error': 'Insufficient permissions',
                    'required_roles': list(roles),
                    'your_role': user.role
                }), 403
            
            return fn(current_user=user, *args, **kwargs)
        return wrapper
    return decorator