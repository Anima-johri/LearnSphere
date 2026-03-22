from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token
from app.models import User, db
from app.extensions import bcrypt
from app.utils.decorators import jwt_required_custom
import secrets
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')

def validate_email(email):
    """Email validation"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_password(password):
    """Password validation - min 8 chars, 1 uppercase, 1 lowercase, 1 number"""
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if not re.search(r'[A-Z]', password):
        return False, "Password must contain at least one uppercase letter"
    if not re.search(r'[a-z]', password):
        return False, "Password must contain at least one lowercase letter"
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    return True, "Valid"


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    FR1.1: User Registration
    FR1.2: Email Verification (token generation)
    """
    data = request.get_json()
    
    # Validate input
    required_fields = ['email', 'password', 'name', 'role']
    for field in required_fields:
        if field not in data:
            return jsonify({'error': f'Missing required field: {field}'}), 400
    
    email = data['email'].lower().strip()
    password = data['password']
    name = data['name'].strip()
    role = data['role']
    
    # Validate email
    if not validate_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    # Validate password
    valid, message = validate_password(password)
    if not valid:
        return jsonify({'error': message}), 400
    
    # Validate role
    if role not in ['Student', 'Educator']:
        return jsonify({'error': 'Invalid role. Must be Student or Educator'}), 400
    
    # Check if user exists
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 409
    
    # Create user
    try:
        verification_token = secrets.token_urlsafe(32)
        password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
        
        new_user = User(
            email=email,
            password_hash=password_hash,
            name=name,
            role=role,
            is_verified=False,  # Require verification
            verification_token=verification_token
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        # In production, send email with verification link
        # For now, return token in response (development only)
        verification_link = f"http://localhost:3000/verify/{verification_token}"
        
        return jsonify({
            'message': 'Registration successful. Please verify your email.',
            'user_id': new_user.id,
            'verification_link': verification_link  # Remove in production
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Registration failed: {str(e)}'}), 500


@auth_bp.route('/verify/<token>', methods=['GET'])
def verify_email(token):
    """FR1.2: Email Verification"""
    user = User.query.filter_by(verification_token=token).first()
    
    if not user:
        return jsonify({'error': 'Invalid or expired verification token'}), 400
    
    if user.is_verified:
        return jsonify({'message': 'Email already verified'}), 200
    
    try:
        user.is_verified = True
        user.verification_token = None
        db.session.commit()
        
        return jsonify({'message': 'Email verified successfully'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Verification failed: {str(e)}'}), 500


@auth_bp.route('/login', methods=['POST'])
def login():
    """FR1.3: User Login"""
    data = request.get_json()
    
    if not data or 'email' not in data or 'password' not in data:
        return jsonify({'error': 'Email and password required'}), 400
    
    email = data['email'].lower().strip()
    password = data['password']
    
    user = User.query.filter_by(email=email).first()
    
    if not user or not bcrypt.check_password_hash(user.password_hash, password):
        return jsonify({'error': 'Invalid email or password'}), 401
    
   # if not user.is_verified:
    #    return jsonify({'error': 'Email not verified. Please check your email.'}), 403
    
    # Generate tokens
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))
    
    return jsonify({
        'message': 'Login successful',
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': {
            'id': user.id,
            'email': user.email,
            'name': user.name,
            'role': user.role,
            'profile_picture': user.profile_picture
        }
    }), 200


@auth_bp.route('/logout', methods=['POST'])
@jwt_required_custom
def logout(current_user):
    """
    FR1.5: User Logout
    Note: With JWT, logout is handled client-side by removing token
    This endpoint can be used for logging or token blacklisting in future
    """
    return jsonify({'message': 'Logout successful'}), 200


@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """FR1.4: Password Reset - Step 1"""
    data = request.get_json()
    
    if not data or 'email' not in data:
        return jsonify({'error': 'Email required'}), 400
    
    email = data['email'].lower().strip()
    user = User.query.filter_by(email=email).first()
    
    # Always return success to prevent email enumeration
    if not user:
        return jsonify({'message': 'If email exists, reset link sent'}), 200
    
    try:
        reset_token = secrets.token_urlsafe(32)
        user.reset_token = reset_token
        db.session.commit()
        
        # In production, send email
        reset_link = f"http://localhost:3000/reset-password/{reset_token}"
        
        return jsonify({
            'message': 'Password reset link sent to email',
            'reset_link': reset_link  # Remove in production
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to process request'}), 500


@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """FR1.4: Password Reset - Step 2"""
    data = request.get_json()
    
    required = ['token', 'new_password']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    token = data['token']
    new_password = data['new_password']
    
    # Validate password
    valid, message = validate_password(new_password)
    if not valid:
        return jsonify({'error': message}), 400
    
    user = User.query.filter_by(reset_token=token).first()
    
    if not user:
        return jsonify({'error': 'Invalid or expired reset token'}), 400
    
    try:
        user.password_hash = bcrypt.generate_password_hash(new_password).decode('utf-8')
        user.reset_token = None
        db.session.commit()
        
        return jsonify({'message': 'Password reset successful'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to reset password: {str(e)}'}), 500


@auth_bp.route('/profile', methods=['GET'])
@jwt_required_custom
def get_profile(current_user):
    """FR1.6: Get Profile"""
    return jsonify({
        'user': {
            'id': current_user.id,
            'email': current_user.email,
            'name': current_user.name,
            'role': current_user.role,
            'profile_picture': current_user.profile_picture,
            'created_at': current_user.created_at.isoformat()
        }
    }), 200


@auth_bp.route('/profile', methods=['PUT'])
@jwt_required_custom
def update_profile(current_user):
    """FR1.6: Update Profile"""
    data = request.get_json()
    
    allowed_fields = ['name', 'profile_picture']
    
    try:
        for field in allowed_fields:
            if field in data:
                setattr(current_user, field, data[field])
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': {
                'id': current_user.id,
                'email': current_user.email,
                'name': current_user.name,
                'role': current_user.role,
                'profile_picture': current_user.profile_picture
            }
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to update profile: {str(e)}'}), 500