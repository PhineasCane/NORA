from flask import Blueprint, request, jsonify
from database.db import db
from database.models import Conversation, Message, FAQ
from sqlalchemy import func, desc
from datetime import datetime, timedelta

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')


@analytics_bp.route('/dashboard', methods=['GET'])
def get_dashboard_stats():
    """
    Get overall dashboard statistics
    
    Why this endpoint:
    - Quick overview of chatbot performance
    - Satisfies "Analytics Module" requirement
    - Shows key metrics at a glance
    """
    try:
        # Total conversations
        total_conversations = Conversation.query.count()
        
        # Total messages
        total_messages = Message.query.count()
        
        # Average messages per conversation
        avg_messages = db.session.query(
            func.avg(Conversation.message_count)
        ).scalar() or 0
        
        # Average confidence score
        avg_confidence = db.session.query(
            func.avg(Message.confidence_score)
        ).filter(Message.sender == 'bot').scalar() or 0
        
        # Fallback rate
        total_bot_messages = Message.query.filter_by(sender='bot').count()
        fallback_messages = Message.query.filter_by(
            sender='bot',
            is_fallback=True
        ).count()
        
        fallback_rate = (fallback_messages / total_bot_messages * 100) if total_bot_messages > 0 else 0
        
        # Today's stats
        today = datetime.utcnow().date()
        today_start = datetime.combine(today, datetime.min.time())
        
        today_conversations = Conversation.query.filter(
            Conversation.start_time >= today_start
        ).count()
        
        today_messages = Message.query.filter(
            Message.timestamp >= today_start
        ).count()
        
        return jsonify({
            'overall': {
                'total_conversations': total_conversations,
                'total_messages': total_messages,
                'avg_messages_per_conversation': round(avg_messages, 2),
                'avg_confidence_score': round(avg_confidence, 2),
                'fallback_rate': round(fallback_rate, 2)
            },
            'today': {
                'conversations': today_conversations,
                'messages': today_messages
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/conversations', methods=['GET'])
def get_conversations_analytics():
    """
    Get conversation analytics with filtering
    
    Query parameters:
    - days: Number of days to look back (default: 7)
    - limit: Number of conversations to return (default: 50)
    """
    try:
        days = int(request.args.get('days', 7))
        limit = int(request.args.get('limit', 50))
        
        start_date = datetime.utcnow() - timedelta(days=days)
        
        conversations = Conversation.query.filter(
            Conversation.start_time >= start_date
        ).order_by(desc(Conversation.start_time)).limit(limit).all()
        
        return jsonify({
            'conversations': [conv.to_dict() for conv in conversations],
            'count': len(conversations)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/intents', methods=['GET'])
def get_intent_statistics():
    """
    Get statistics about which intents are most used
    
    Why this endpoint:
    - Shows what users ask about most
    - Helps identify gaps in knowledge base
    - Guides FAQ improvements
    """
    try:
        days = int(request.args.get('days', 30))
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Get top intents
        intent_stats = db.session.query(
            Message.intent_display_name,
            func.count(Message.id).label('count'),
            func.avg(Message.confidence_score).label('avg_confidence')
        ).filter(
            Message.sender == 'bot',
            Message.timestamp >= start_date,
            Message.intent_display_name.isnot(None)
        ).group_by(
            Message.intent_display_name
        ).order_by(
            desc('count')
        ).limit(10).all()
        
        results = []
        for intent_name, count, avg_conf in intent_stats:
            results.append({
                'intent': intent_name,
                'count': count,
                'avg_confidence': round(avg_conf, 2) if avg_conf else 0
            })
        
        return jsonify({'intents': results}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/popular-faqs', methods=['GET'])
def get_popular_faqs():
    """Get most viewed FAQs"""
    try:
        limit = int(request.args.get('limit', 10))
        
        faqs = FAQ.query.filter_by(
            is_active=True
        ).order_by(
            desc(FAQ.view_count)
        ).limit(limit).all()
        
        return jsonify({
            'faqs': [faq.to_dict() for faq in faqs]
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/fallback-messages', methods=['GET'])
def get_fallback_messages():
    """
    Get messages where chatbot used fallback
    
    Why this endpoint:
    - Shows where chatbot is failing
    - Helps identify missing intents
    - Critical for improving accuracy to meet >80% requirement
    """
    try:
        limit = int(request.args.get('limit', 50))
        
        fallback_msgs = Message.query.filter_by(
            is_fallback=True
        ).order_by(
            desc(Message.timestamp)
        ).limit(limit).all()
        
        return jsonify({
            'fallback_messages': [msg.to_dict() for msg in fallback_msgs],
            'count': len(fallback_msgs)
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@analytics_bp.route('/user-types', methods=['GET'])
def get_user_type_distribution():
    """Get distribution of user types (student, parent, visitor)"""
    try:
        user_type_stats = db.session.query(
            Conversation.user_type,
            func.count(Conversation.id).label('count')
        ).group_by(
            Conversation.user_type
        ).all()
        
        results = []
        for user_type, count in user_type_stats:
            results.append({
                'user_type': user_type or 'unknown',
                'count': count
            })
        
        return jsonify({'user_types': results}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500