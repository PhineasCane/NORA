from flask import request, jsonify
from database.db import db
from database.models import Conversation, Message, FAQ
from datetime import datetime

def handle_webhook():
    try:
        req = request.get_json(silent=True, force=True)
        if not req:
            return jsonify({"error": "No JSON body"}), 400
        intent_name = req['queryResult']['intent']['displayName']
        parameters = req['queryResult']['parameters']
        query_text = req['queryResult']['queryText']
        session_path = req['session']
        session_id = session_path.split('/')[-1]
        # Default response
        fulfillment_text = "Processed by webhook."
        # Example DB query/logic (customize per intent, e.g., events from FAQ/DB)
        conversation = Conversation.query.filter_by(session_id=session_id).first()
        if conversation:
            if intent_name == 'events.schedules':
                event_type = parameters.get('event_type')
                faq = FAQ.query.filter(FAQ.keywords.ilike(f"%{event_type}%")).first()  # Example search
                if faq:
                    fulfillment_text = faq.answer
        # Log to DB
        if conversation:
            msg = Message(
                conversation_id=conversation.id,
                sender='bot',
                message_text=fulfillment_text,
                intent_display_name=intent_name,
                parameters=parameters,
                timestamp=datetime.utcnow()
            )
            db.session.add(msg)
            db.session.commit()
        # Response format for Dialogflow
        return jsonify({
            'fulfillmentText': fulfillment_text,
            'outputContexts': [{'name': f"{session_path}/contexts/followup", 'lifespanCount': 5, 'parameters': parameters}]
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500