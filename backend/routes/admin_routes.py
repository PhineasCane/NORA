from flask import Blueprint, request, jsonify, session
from database.db import db
from database.models import FAQ, AdminUser
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')


def login_required(f):
    """
    Decorator to protect admin routes
    
    Why this decorator:
    - Ensures only authenticated admins can access endpoints
    - Reusable across all admin routes
    - Simple session-based authentication
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            return jsonify({'error': 'Authentication required'}), 401
        return f(*args, **kwargs)
    return decorated_function


@admin_bp.route('/login', methods=['POST'])
def login():
    """
    Admin login endpoint
    
    Expected JSON:
    {
        "username": "admin",
        "password": "password123"
    }
    """
    try:
        data = request.get_json()
        
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password required'}), 400
        
        admin = AdminUser.query.filter_by(username=username, is_active=True).first()
        
        if not admin or not check_password_hash(admin.password_hash, password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Set session
        session['admin_id'] = admin.id
        session['admin_username'] = admin.username
        session.permanent = True
        
        # Update last login
        admin.last_login = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Login successful',
            'admin': admin.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """Admin logout"""
    session.clear()
    return jsonify({'message': 'Logout successful'}), 200


@admin_bp.route('/faqs', methods=['GET'])
def get_all_faqs():
    """
    Get all FAQs (with optional filtering)
    
    Query parameters:
    - category: Filter by category
    - active_only: true/false
    """
    try:
        category = request.args.get('category')
        active_only = request.args.get('active_only', 'true').lower() == 'true'
        
        query = FAQ.query
        
        if category:
            query = query.filter_by(category=category)
        
        if active_only:
            query = query.filter_by(is_active=True)
        
        faqs = query.order_by(FAQ.category, FAQ.created_at.desc()).all()
        
        return jsonify({
            'faqs': [faq.to_dict() for faq in faqs],
            'count': len(faqs)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/faqs/<int:faq_id>', methods=['GET'])
def get_faq(faq_id):
    """Get single FAQ by ID"""
    try:
        faq = FAQ.query.get(faq_id)
        
        if not faq:
            return jsonify({'error': 'FAQ not found'}), 404
        
        return jsonify({'faq': faq.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/faqs', methods=['POST'])
@login_required
def create_faq():
    """
    Create new FAQ
    
    Expected JSON:
    {
        "category": "admissions",
        "question": "What are the admission requirements?",
        "answer": "The admission requirements are...",
        "keywords": "admission entry requirements criteria"
    }
    """
    try:
        data = request.get_json()
        
        required_fields = ['category', 'question', 'answer']
        if not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        faq = FAQ(
            category=data['category'],
            question=data['question'],
            answer=data['answer'],
            keywords=data.get('keywords', ''),
            is_active=data.get('is_active', True)
        )
        
        db.session.add(faq)
        db.session.commit()
        
        return jsonify({
            'message': 'FAQ created successfully',
            'faq': faq.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/faqs/<int:faq_id>', methods=['PUT'])
@login_required
def update_faq(faq_id):
    """
    Update existing FAQ
    
    Expected JSON: Same as create, all fields optional
    """
    try:
        faq = FAQ.query.get(faq_id)
        
        if not faq:
            return jsonify({'error': 'FAQ not found'}), 404
        
        data = request.get_json()
        
        # Update fields if provided
        if 'category' in data:
            faq.category = data['category']
        if 'question' in data:
            faq.question = data['question']
        if 'answer' in data:
            faq.answer = data['answer']
        if 'keywords' in data:
            faq.keywords = data['keywords']
        if 'is_active' in data:
            faq.is_active = data['is_active']
        
        faq.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'message': 'FAQ updated successfully',
            'faq': faq.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/faqs/<int:faq_id>', methods=['DELETE'])
@login_required
def delete_faq(faq_id):
    """Delete FAQ (soft delete by setting is_active=False)"""
    try:
        faq = FAQ.query.get(faq_id)
        
        if not faq:
            return jsonify({'error': 'FAQ not found'}), 404
        
        # Soft delete
        faq.is_active = False
        db.session.commit()
        
        return jsonify({'message': 'FAQ deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@admin_bp.route('/faqs/categories', methods=['GET'])
def get_categories():
    """Get list of available categories"""
    categories = [
        {'value': 'admissions', 'label': 'Admissions'},
        {'value': 'academics', 'label': 'Academics'},
        {'value': 'library', 'label': 'Library Services'},
        {'value': 'contacts', 'label': 'Contacts'},
        {'value': 'events', 'label': 'Events'},
        {'value': 'fees', 'label': 'Fees'}
    ]
    return jsonify({'categories': categories}), 200
