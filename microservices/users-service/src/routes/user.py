from flask import Blueprint, jsonify, request
from src.models.user import User, db
from src.utils.auth import generate_token, token_required, admin_required

user_bp = Blueprint('user', __name__)

@user_bp.route('/users/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.json
        
        # Validate required fields
        if not data or not data.get('username') or not data.get('email') or not data.get('password'):
            return jsonify({'message': 'Username, email and password are required'}), 400
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'message': 'Email already registered'}), 409
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'message': 'Username already taken'}), 409
        
        # Create new user
        user = User(
            username=data['username'], 
            email=data['email'],
            role=data.get('role', 'client')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Registration failed', 'error': str(e)}), 500

@user_bp.route('/users/login', methods=['POST'])
def login():
    """Authenticate user and return JWT token"""
    try:
        data = request.json
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'message': 'Email and password are required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'message': 'Invalid credentials'}), 401
        
        if not user.is_active:
            return jsonify({'message': 'Account is deactivated'}), 401
        
        token = generate_token(user.id, user.role)
        
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'message': 'Login failed', 'error': str(e)}), 500

@user_bp.route('/users', methods=['GET'])
@token_required
@admin_required
def get_users():
    """Get all users (admin only)"""
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

@user_bp.route('/users/profile', methods=['GET'])
@token_required
def get_profile():
    """Get current user profile"""
    user = User.query.get(request.current_user['user_id'])
    if not user:
        return jsonify({'message': 'User not found'}), 404
    return jsonify(user.to_dict())

@user_bp.route('/users/<string:user_id>', methods=['GET'])
@token_required
def get_user(user_id):
    """Get user by ID"""
    # Users can only access their own profile unless they're admin
    if request.current_user['user_id'] != user_id and request.current_user.get('role') != 'admin':
        return jsonify({'message': 'Access denied'}), 403
    
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@user_bp.route('/users/<string:user_id>', methods=['PUT'])
@token_required
def update_user(user_id):
    """Update user"""
    # Users can only update their own profile unless they're admin
    if request.current_user['user_id'] != user_id and request.current_user.get('role') != 'admin':
        return jsonify({'message': 'Access denied'}), 403
    
    try:
        user = User.query.get_or_404(user_id)
        data = request.json
        
        if data.get('username'):
            # Check if username is already taken by another user
            existing_user = User.query.filter_by(username=data['username']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'message': 'Username already taken'}), 409
            user.username = data['username']
        
        if data.get('email'):
            # Check if email is already taken by another user
            existing_user = User.query.filter_by(email=data['email']).first()
            if existing_user and existing_user.id != user_id:
                return jsonify({'message': 'Email already registered'}), 409
            user.email = data['email']
        
        if data.get('password'):
            user.set_password(data['password'])
        
        # Only admin can change role and active status
        if request.current_user.get('role') == 'admin':
            if 'role' in data:
                user.role = data['role']
            if 'is_active' in data:
                user.is_active = data['is_active']
        
        db.session.commit()
        return jsonify(user.to_dict())
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Update failed', 'error': str(e)}), 500

@user_bp.route('/users/<string:user_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_user(user_id):
    """Delete user (admin only)"""
    try:
        user = User.query.get_or_404(user_id)
        db.session.delete(user)
        db.session.commit()
        return jsonify({'message': 'User deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': 'Delete failed', 'error': str(e)}), 500
