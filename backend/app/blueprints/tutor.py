from flask import Blueprint, request, jsonify, Response, stream_with_context
from app.models import Conversation, TutorFeedback, db
from app.utils.decorators import jwt_required_custom
from app.services.ai_gateway import ai_gateway
from datetime import datetime
import json

tutor_bp = Blueprint('tutor', __name__, url_prefix='/api/v1/tutor')


@tutor_bp.route('/ask', methods=['POST'])
@jwt_required_custom
def ask_tutor(current_user):
    """
    FR2.1: Chat Interface
    FR2.2: Natural Language Understanding
    FR2.3: Personalized Explanations
    FR2.4: Content Generation
    FR2.6: Context Awareness
    """
    data = request.get_json()
    
    if not data or 'message' not in data:
        return jsonify({'error': 'Message required'}), 400
    
    user_message = data['message'].strip()
    conversation_id = data.get('conversation_id')
    depth = data.get('depth', 'detailed')  # simple, medium, detailed
    topic = data.get('topic', 'General')
    
    if not user_message:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    # Validate depth
    if depth not in ['simple', 'medium', 'detailed']:
        depth = 'detailed'
    
    try:
        # Get or create conversation
        if conversation_id:
            conversation = Conversation.query.filter_by(
                id=conversation_id,
                user_id=current_user.id
            ).first()
            if not conversation:
                return jsonify({'error': 'Conversation not found'}), 404
        else:
            conversation = Conversation(
                user_id=current_user.id,
                topic=topic,
                messages=[]
            )
            db.session.add(conversation)
            db.session.flush()
        
        # Add user message to history
        user_msg = {
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.utcnow().isoformat()
        }
        conversation.messages.append(user_msg)
        
        # Get conversation history for context
        conversation_history = [
            {'role': msg['role'], 'content': msg['content']}
            for msg in conversation.messages[-10:]  # Last 10 for context
        ]
        
        # Stream response
        def generate():
            full_response = []
            for chunk in ai_gateway.stream_tutor_response(
                user_message, 
                conversation_history[:-1],  # Exclude current message
                depth
            ):
                full_response.append(chunk)
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            
            # Save assistant response
            assistant_msg = {
                'role': 'assistant',
                'content': ''.join(full_response),
                'timestamp': datetime.utcnow().isoformat()
            }
            conversation.messages.append(assistant_msg)
            conversation.updated_at = datetime.utcnow()
            db.session.commit()
            
            yield f"data: {json.dumps({'done': True, 'conversation_id': conversation.id})}\n\n"
        
        return Response(
            stream_with_context(generate()),
            mimetype='text/event-stream',
            headers={
                'Cache-Control': 'no-cache',
                'X-Accel-Buffering': 'no'
            }
        )
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to process request: {str(e)}'}), 500


@tutor_bp.route('/conversations', methods=['GET'])
@jwt_required_custom
def get_conversations(current_user):
    """FR2.5: Conversation History - List all"""
    try:
        conversations = Conversation.query.filter_by(
            user_id=current_user.id
        ).order_by(Conversation.updated_at.desc()).all()
        
        return jsonify({
            'conversations': [
                {
                    'id': conv.id,
                    'topic': conv.topic,
                    'message_count': len(conv.messages),
                    'last_message': conv.messages[-1]['content'][:100] if conv.messages else '',
                    'created_at': conv.created_at.isoformat(),
                    'updated_at': conv.updated_at.isoformat()
                }
                for conv in conversations
            ]
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch conversations: {str(e)}'}), 500


@tutor_bp.route('/conversations/<int:conversation_id>', methods=['GET'])
@jwt_required_custom
def get_conversation(current_user, conversation_id):
    """FR2.5: Conversation History - Get specific"""
    try:
        conversation = Conversation.query.filter_by(
            id=conversation_id,
            user_id=current_user.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        return jsonify({
            'id': conversation.id,
            'topic': conversation.topic,
            'messages': conversation.messages,
            'created_at': conversation.created_at.isoformat(),
            'updated_at': conversation.updated_at.isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch conversation: {str(e)}'}), 500


@tutor_bp.route('/conversations/<int:conversation_id>', methods=['DELETE'])
@jwt_required_custom
def delete_conversation(current_user, conversation_id):
    """Delete a conversation"""
    try:
        conversation = Conversation.query.filter_by(
            id=conversation_id,
            user_id=current_user.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        db.session.delete(conversation)
        db.session.commit()
        
        return jsonify({'message': 'Conversation deleted'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to delete conversation: {str(e)}'}), 500


@tutor_bp.route('/feedback', methods=['POST'])
@jwt_required_custom
def submit_feedback(current_user):
    """
    FR2.7: Feedback Mechanism
    Thumbs up/down for tutor responses
    """
    data = request.get_json()
    
    required = ['conversation_id', 'message_index', 'rating']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    conversation_id = data['conversation_id']
    message_index = data['message_index']
    rating = data['rating']
    
    if rating not in ['thumbs_up', 'thumbs_down']:
        return jsonify({'error': 'Rating must be thumbs_up or thumbs_down'}), 400
    
    try:
        # Verify conversation belongs to user
        conversation = Conversation.query.filter_by(
            id=conversation_id,
            user_id=current_user.id
        ).first()
        
        if not conversation:
            return jsonify({'error': 'Conversation not found'}), 404
        
        if message_index >= len(conversation.messages):
            return jsonify({'error': 'Invalid message index'}), 400
        
        # Check if feedback already exists
        existing = TutorFeedback.query.filter_by(
            conversation_id=conversation_id,
            message_index=message_index,
            user_id=current_user.id
        ).first()
        
        if existing:
            existing.rating = rating
        else:
            feedback = TutorFeedback(
                user_id=current_user.id,
                conversation_id=conversation_id,
                message_index=message_index,
                rating=rating
            )
            db.session.add(feedback)
        
        db.session.commit()
        
        return jsonify({'message': 'Feedback submitted'}), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to submit feedback: {str(e)}'}), 500