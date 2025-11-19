from flask import Blueprint, request, jsonify
from database.db import db
from database.models import Conversation, Message, FAQ
import os, uuid, json
from datetime import datetime
from google.cloud import dialogflow
from google.api_core.exceptions import InvalidArgument
from controllers.webhook_controller import handle_webhook
from google.protobuf.json_format import MessageToDict

chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')

PROJECT_ID = os.getenv('DIALOGFLOW_PROJECT_ID')
LANGUAGE_CODE = os.getenv('DIALOGFLOW_LANGUAGE_CODE', 'en')

# Initialize Dialogflow client lazily to avoid errors if credentials aren't set
session_client = None

def get_session_client():
    global session_client
    if session_client is None:
        session_client = dialogflow.SessionsClient()
    return session_client


@chat_bp.route('/webhook', methods=['POST'])
def webhook():
    return handle_webhook()


def detect_intent_texts(session_id, text):
    try:
        if not PROJECT_ID:
            raise Exception("DIALOGFLOW_PROJECT_ID not configured")
        client = get_session_client()
        session = client.session_path(PROJECT_ID, session_id)
        text_input = dialogflow.TextInput(text=text, language_code=LANGUAGE_CODE)
        query_input = dialogflow.QueryInput(text=text_input)
        response = client.detect_intent(
            request={"session": session, "query_input": query_input}
        )
        return response.query_result
    except InvalidArgument:
        raise Exception("Invalid Dialogflow request")
    except Exception as e:
        raise Exception(f"Dialogflow error: {str(e)}")


# --- Send Message ---
@chat_bp.route('/message', methods=['POST'])
def send_message():
    try:
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400
        user_message = data['message']
        session_id = data.get('session_id')
        user_type = data.get('user_type', 'visitor')

        # Conversation
        if session_id:
            conversation = Conversation.query.filter_by(session_id=session_id).first()
            if not conversation:
                return jsonify({'error': 'Invalid session_id'}), 404
        else:
            session_id = str(uuid.uuid4())
            conversation = Conversation(session_id=session_id, user_type=user_type)
            db.session.add(conversation)
            db.session.commit()

        # User message
        user_msg = Message(conversation_id=conversation.id, sender='user', message_text=user_message)
        db.session.add(user_msg)

        # Dialogflow
        try:
            query_result = detect_intent_texts(session_id, user_message)
            bot_response = getattr(query_result, 'fulfillment_text', '')
            intent_name = getattr(getattr(query_result, 'intent', None), 'name', None)
            intent_display_name = getattr(getattr(query_result, 'intent', None), 'display_name', None)
            confidence = getattr(query_result, 'intent_detection_confidence', 0.0)
            is_fallback = False
            if intent_display_name:
                is_fallback = 'fallback' in intent_display_name.lower()

            # Extract parameters - convert protobuf types to JSON-serializable Python types
            parameters = {}
            if getattr(query_result, 'parameters', None):
                try:
                    def convert_protobuf_value(value):
                        """Recursively convert protobuf types to native Python types"""
                        # Handle MessageMap (Dialogflow's parameter map)
                        if hasattr(value, 'items') and hasattr(value, '__iter__') and not isinstance(value, (str, bytes)):
                            try:
                                return {k: convert_protobuf_value(v) for k, v in value.items()}
                            except:
                                pass

                        # Handle lists/sequences
                        if isinstance(value, (list, tuple)):
                            return [convert_protobuf_value(item) for item in value]

                        # Handle protobuf RepeatedComposite/RepeatedScalar
                        if hasattr(value, '__class__'):
                            class_name = str(type(value))
                            if 'RepeatedComposite' in class_name or 'RepeatedScalar' in class_name:
                                return [convert_protobuf_value(item) for item in value]

                            # Handle protobuf messages
                            if 'google.protobuf' in class_name or 'google.cloud.dialogflow' in class_name:
                                try:
                                    if hasattr(value, 'DESCRIPTOR'):
                                        return MessageToDict(value)
                                    elif hasattr(value, '_pb'):
                                        return MessageToDict(value._pb)
                                except:
                                    pass

                                from flask import Blueprint, request, jsonify
                                from database.db import db
                                from database.models import Conversation, Message, FAQ
                                import os, uuid, json
                                from datetime import datetime
                                from google.cloud import dialogflow
                                from google.api_core.exceptions import InvalidArgument
                                from controllers.webhook_controller import handle_webhook
                                from google.protobuf.json_format import MessageToDict

                                chat_bp = Blueprint('chat', __name__, url_prefix='/api/chat')

                                PROJECT_ID = os.getenv('DIALOGFLOW_PROJECT_ID')
                                LANGUAGE_CODE = os.getenv('DIALOGFLOW_LANGUAGE_CODE', 'en')

                                # Initialize Dialogflow client lazily to avoid errors if credentials aren't set
                                session_client = None

                                def get_session_client():
                                    global session_client
                                    if session_client is None:
                                        session_client = dialogflow.SessionsClient()
                                    return session_client

                                @chat_bp.route('/webhook', methods=['POST'])
                                def webhook():
                                    return handle_webhook()

                                def detect_intent_texts(session_id, text):
                                    try:
                                        if not PROJECT_ID:
                                            raise Exception("DIALOGFLOW_PROJECT_ID not configured")
                                        client = get_session_client()
                                        session = client.session_path(PROJECT_ID, session_id)
                                        text_input = dialogflow.TextInput(text=text, language_code=LANGUAGE_CODE)
                                        query_input = dialogflow.QueryInput(text=text_input)
                                        response = client.detect_intent(
                                            request={"session": session, "query_input": query_input}
                                        )
                                        return response.query_result
                                    except InvalidArgument:
                                        raise Exception("Invalid Dialogflow request")
                                    except Exception as e:
                                        raise Exception(f"Dialogflow error: {str(e)}")


                                # --- Send Message ---
                                @chat_bp.route('/message', methods=['POST'])
                                def send_message():
                                    try:
                                        data = request.get_json()
                                        if not data or 'message' not in data:
                                            return jsonify({'error': 'Message is required'}), 400
                                        user_message = data['message']
                                        session_id = data.get('session_id')
                                        user_type = data.get('user_type', 'visitor')

                                        # Conversation
                                        if session_id:
                                            conversation = Conversation.query.filter_by(session_id=session_id).first()
                                            if not conversation:
                                                return jsonify({'error': 'Invalid session_id'}), 404
                                        else:
                                            session_id = str(uuid.uuid4())
                                            conversation = Conversation(session_id=session_id, user_type=user_type)
                                            db.session.add(conversation)
                                            db.session.commit()

                                        # User message
                                        user_msg = Message(conversation_id=conversation.id, sender='user', message_text=user_message)
                                        db.session.add(user_msg)

                                        # Dialogflow
                                        try:
                                            query_result = detect_intent_texts(session_id, user_message)
                                            bot_response = getattr(query_result, 'fulfillment_text', '')
                                            intent_name = getattr(getattr(query_result, 'intent', None), 'name', None)
                                            intent_display_name = getattr(getattr(query_result, 'intent', None), 'display_name', None)
                                            confidence = getattr(query_result, 'intent_detection_confidence', 0.0)
                                            is_fallback = False
                                            if intent_display_name:
                                                is_fallback = 'fallback' in intent_display_name.lower()

                                            # Extract parameters - convert protobuf types to JSON-serializable Python types
                                            parameters = {}
                                            if getattr(query_result, 'parameters', None):
                                                try:
                                                    def convert_protobuf_value(value):
                                                        """Recursively convert protobuf types to native Python types"""
                                                        # Handle MessageMap (Dialogflow's parameter map)
                                                        if hasattr(value, 'items') and hasattr(value, '__iter__') and not isinstance(value, (str, bytes)):
                                                            try:
                                                                return {k: convert_protobuf_value(v) for k, v in value.items()}
                                                            except:
                                                                pass

                                                        # Handle lists/sequences
                                                        if isinstance(value, (list, tuple)):
                                                            return [convert_protobuf_value(item) for item in value]

                                                        # Handle protobuf RepeatedComposite/RepeatedScalar
                                                        if hasattr(value, '__class__'):
                                                            class_name = str(type(value))
                                                            if 'RepeatedComposite' in class_name or 'RepeatedScalar' in class_name:
                                                                return [convert_protobuf_value(item) for item in value]

                                                            # Handle protobuf messages
                                                            if 'google.protobuf' in class_name or 'google.cloud.dialogflow' in class_name:
                                                                try:
                                                                    if hasattr(value, 'DESCRIPTOR'):
                                                                        return MessageToDict(value)
                                                                    elif hasattr(value, '_pb'):
                                                                        return MessageToDict(value._pb)
                                                                except:
                                                                    pass

                                                                if hasattr(value, 'fields'):
                                                                    return {k: convert_protobuf_value(v) for k, v in value.fields.items()}

                                                                return str(value)

                                                        # Return primitive types as-is
                                                        return value

                                                    if hasattr(query_result.parameters, 'items'):
                                                        parameters = {k: convert_protobuf_value(v) for k, v in query_result.parameters.items()}
                                                    elif hasattr(query_result.parameters, 'fields'):
                                                        parameters = {k: convert_protobuf_value(v) for k, v in query_result.parameters.fields.items()}
                                                    else:
                                                        parameters = convert_protobuf_value(dict(query_result.parameters))

                                                    json.dumps(parameters)
                                                except Exception as param_error:
                                                    print(f"⚠ Warning: Could not extract parameters: {param_error}")
                                                    import traceback
                                                    print(traceback.format_exc())
                                                    try:
                                                        if hasattr(query_result.parameters, 'items'):
                                                            parameters = {k: str(v) for k, v in query_result.parameters.items()}
                                                        elif hasattr(query_result.parameters, 'fields'):
                                                            parameters = {k: str(v) for k, v in query_result.parameters.fields.items()}
                                                        else:
                                                            parameters = {}
                                                    except:
                                                        parameters = {}
                                        except Exception as e:
                                            import traceback
                                            print(f"⚠ Dialogflow error: {e}")
                                            print(traceback.format_exc())
                                            bot_response = "I'm having trouble connecting. Try rephrasing or contact support."
                                            intent_name = intent_display_name = "error.fallback"
                                            confidence = 0.0
                                            is_fallback = True
                                            parameters = {}

                                        bot_msg = Message(
                                            conversation_id=conversation.id,
                                            sender='bot',
                                            message_text=bot_response,
                                            intent_name=intent_name,
                                            intent_display_name=intent_display_name,
                                            confidence_score=confidence,
                                            is_fallback=is_fallback,
                                            parameters=parameters
                                        )
                                        db.session.add(bot_msg)
                                        # Ensure message_count exists and increment
                                        try:
                                            conversation.message_count = (conversation.message_count or 0) + 2
                                        except Exception:
                                            conversation.message_count = 2
                                        db.session.commit()

                                        return jsonify({
                                            'session_id': session_id,
                                            'bot_response': bot_response,
                                            'intent': intent_display_name,
                                            'confidence': confidence,
                                            'is_fallback': is_fallback,
                                            'parameters': parameters
                                        }), 200
                                    except Exception as e:
                                        db.session.rollback()
                                        import traceback
                                        error_trace = traceback.format_exc()
                                        print(f"✗ Error in send_message: {e}")
                                        print(error_trace)
                                        return jsonify({
                                            'error': 'Failed to process message',
                                            'details': str(e),
                                            'type': type(e).__name__
                                        }), 500


                                # --- Get Quick Questions ---
                                @chat_bp.route('/quick-questions', methods=['GET'])
                                def get_quick_questions():
                                    """Get quick questions for the sidebar"""
                                    try:
                                        # Try to get FAQs from database
                                        try:
                                            faqs = FAQ.query.filter_by(is_active=True).limit(6).all()
                                            quick_questions = [
                                                {
                                                    'question': faq.question,
                                                    'category': faq.category
                                                }
                                                for faq in faqs
                                            ]
                                        except Exception as db_error:
                                            # If database query fails (e.g., table doesn't exist), use defaults
                                            print(f"⚠ Could not fetch FAQs from database: {db_error}")
                                            quick_questions = []
        
                                        # If no FAQs, provide defaults
                                        if not quick_questions:
                                            quick_questions = [
                                                {'question': 'What are the admission requirements?', 'category': 'admissions'},
                                                {'question': 'What courses are available?', 'category': 'academics'},
                                                {'question': 'What are the tuition fees?', 'category': 'fees'},
                                                {'question': 'When is the library open?', 'category': 'library'},
                                                {'question': 'What events are happening?', 'category': 'events'},
                                                {'question': 'How can I contact the university?', 'category': 'contacts'}
                                            ]
                                        return jsonify({'quick_questions': quick_questions}), 200
                                    except Exception as e:
                                        print(f"Error in get_quick_questions: {e}")
                                        # Return defaults even on error
                                        return jsonify({
                                            'quick_questions': [
                                                {'question': 'What are the admission requirements?', 'category': 'admissions'},
                                                {'question': 'What courses are available?', 'category': 'academics'},
                                                {'question': 'What are the tuition fees?', 'category': 'fees'},
                                                {'question': 'When is the library open?', 'category': 'library'},
                                                {'question': 'What events are happening?', 'category': 'events'},
                                                {'question': 'How can I contact the university?', 'category': 'contacts'}
                                            ]
                                        }), 200


                                # --- Get Conversation ---
                                @chat_bp.route('/conversation/<session_id>', methods=['GET'])
                                def get_conversation(session_id):
                                    """Get conversation history by session_id"""
                                    try:
                                        conversation = Conversation.query.filter_by(session_id=session_id).first()
                                        if not conversation:
                                            return jsonify({'error': 'Conversation not found'}), 404
        
                                        messages = Message.query.filter_by(conversation_id=conversation.id).order_by(Message.timestamp).all()
        
                                        return jsonify({
                                            'conversation': conversation.to_dict(),
                                            'messages': [msg.to_dict() for msg in messages]
                                        }), 200
                                    except Exception as e:
                                        return jsonify({'error': str(e)}), 500


                                # --- End Conversation ---
                                @chat_bp.route('/conversation/<session_id>/end', methods=['POST'])
                                def end_conversation(session_id):
                                    """End a conversation and optionally add satisfaction rating"""
                                    try:
                                        conversation = Conversation.query.filter_by(session_id=session_id).first()
                                        if not conversation:
                                            return jsonify({'error': 'Conversation not found'}), 404
        
                                        data = request.get_json() or {}
                                        if 'satisfaction_rating' in data:
                                            conversation.satisfaction_rating = data['satisfaction_rating']
        
                                        conversation.end_time = datetime.utcnow()
                                        db.session.commit()
        
                                        return jsonify({
                                            'message': 'Conversation ended successfully',
                                            'conversation': conversation.to_dict()
                                        }), 200
                                    except Exception as e:
                                        db.session.rollback()
                                        return jsonify({'error': str(e)}), 500
                                    return {k: convert_protobuf_value(v) for k, v in value.fields.items()}
                                
                                return str(value)
                        
                        # Return primitive types as-is
                        return value
                    
                    if hasattr(query_result.parameters, 'items'):
                        parameters = {k: convert_protobuf_value(v) for k, v in query_result.parameters.items()}
                    elif hasattr(query_result.parameters, 'fields'):
                        parameters = {k: convert_protobuf_value(v) for k, v in query_result.parameters.fields.items()}
                    else:
                        parameters = convert_protobuf_value(dict(query_result.parameters))

                    json.dumps(parameters)
                except Exception as param_error:
                    print(f"⚠ Warning: Could not extract parameters: {param_error}")
                    import traceback
                    print(traceback.format_exc())
                    try:
                        if hasattr(query_result.parameters, 'items'):
                            parameters = {k: str(v) for k, v in query_result.parameters.items()}
                        elif hasattr(query_result.parameters, 'fields'):
                            parameters = {k: str(v) for k, v in query_result.parameters.fields.items()}
                        else:
                            parameters = {}
                    except:
                        parameters = {}
        except Exception as e:
            import traceback
            print(f"⚠ Dialogflow error: {e}")
            print(traceback.format_exc())
            bot_response = "I'm having trouble connecting. Try rephrasing or contact support."
            intent_name = intent_display_name = "error.fallback"
            confidence = 0.0
            is_fallback = True
            parameters = {}

        bot_msg = Message(
            conversation_id=conversation.id,
            sender='bot',
            message_text=bot_response,
            intent_name=intent_name,
            intent_display_name=intent_display_name,
            confidence_score=confidence,
            is_fallback=is_fallback,
            parameters=parameters
        )
        db.session.add(bot_msg)
        # Ensure message_count exists and increment
        try:
            conversation.message_count = (conversation.message_count or 0) + 2
        except Exception:
            conversation.message_count = 2
        db.session.commit()

        return jsonify({
            'session_id': session_id,
            'bot_response': bot_response,
            'intent': intent_display_name,
            'confidence': confidence,
            'is_fallback': is_fallback,
            'parameters': parameters
        }), 200
    except Exception as e:
        db.session.rollback()
        import traceback
        error_trace = traceback.format_exc()
        print(f"✗ Error in send_message: {e}")
        print(error_trace)
        return jsonify({
            'error': 'Failed to process message',
            'details': str(e),
            'type': type(e).__name__
        }), 500


# --- Get Quick Questions ---
@chat_bp.route('/quick-questions', methods=['GET'])
def get_quick_questions():
    """Get quick questions for the sidebar"""
    try:
        # Try to get FAQs from database
        try:
            faqs = FAQ.query.filter_by(is_active=True).limit(6).all()
            quick_questions = [
                {
                    'question': faq.question,
                    'category': faq.category
                }
                for faq in faqs
            ]
        except Exception as db_error:
            # If database query fails (e.g., table doesn't exist), use defaults
            print(f"⚠ Could not fetch FAQs from database: {db_error}")
            quick_questions = []
        
        # If no FAQs, provide defaults
        if not quick_questions:
            quick_questions = [
                {'question': 'What are the admission requirements?', 'category': 'admissions'},
                {'question': 'What courses are available?', 'category': 'academics'},
                {'question': 'What are the tuition fees?', 'category': 'fees'},
                {'question': 'When is the library open?', 'category': 'library'},
                {'question': 'What events are happening?', 'category': 'events'},
                {'question': 'How can I contact the university?', 'category': 'contacts'}
            ]
        return jsonify({'quick_questions': quick_questions}), 200
    except Exception as e:
        print(f"Error in get_quick_questions: {e}")
        # Return defaults even on error
        return jsonify({
            'quick_questions': [
                {'question': 'What are the admission requirements?', 'category': 'admissions'},
                {'question': 'What courses are available?', 'category': 'academics'},
                {'question': 'What are the tuition fees?', 'category': 'fees'},
                {'question': 'When is the library open?', 'category': 'library'},
                {'question': 'What events are happening?', 'category': 'events'},
                {'question': 'How can I contact the university?', 'category': 'contacts'}
            ]
        }), 200

# --- Get Conversation ---
@chat_bp.route('/conversation/<session_id>', methods=['GET'])
def get_conversation(session_id):
    """Get conversation history by session_id"""
    try:
        conversation = Conversation.query.filter_by(session_id=session_id).first()
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        messages = Message.query.filter_by(conversation_id=conversation.id).order_by(Message.timestamp).all()
        
        return jsonify({
            'conversation': conversation.to_dict(),
            'messages': [msg.to_dict() for msg in messages]
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- End Conversation ---
@chat_bp.route('/conversation/<session_id>/end', methods=['POST'])
def end_conversation(session_id):
    """End a conversation and optionally add satisfaction rating"""
    try:
        conversation = Conversation.query.filter_by(session_id=session_id).first()
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        data = request.get_json() or {}
        if 'satisfaction_rating' in data:
            conversation.satisfaction_rating = data['satisfaction_rating']
        
        conversation.end_time = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'message': 'Conversation ended successfully',
            'conversation': conversation.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
