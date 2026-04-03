from flask import Blueprint, request, jsonify, Response, stream_with_context
from app.models import Conversation, TutorFeedback, db, Content
from app.utils.decorators import jwt_required_custom
from app.services.semantic_tutor import stream_semantic_tutor_response
from app.services.local_ai import stream_local_tutor_response
from datetime import datetime
import json

tutor_bp = Blueprint('tutor', __name__)

# ==============================
# 🔥 ASK TUTOR (MAIN ROUTE)
# ==============================
@tutor_bp.route('/ask', methods=['POST'])
@jwt_required_custom
def ask_tutor(current_user):
    print("\n🔥🔥🔥 TUTOR ROUTE HIT 🔥🔥🔥")

    data = request.get_json()
    print("📥 Incoming request:", data)

    if not data or 'message' not in data:
        print("❌ No message provided")
        return jsonify({'error': 'Message required'}), 400

    user_message = data['message'].strip()
    print("👉 User message:", user_message)

    conversation_id = data.get('conversation_id')
    depth = data.get('depth', 'detailed')
    topic = data.get('topic', 'General')

    if not user_message:
        return jsonify({'error': 'Empty message'}), 400

    if depth not in ['simple', 'medium', 'detailed']:
        depth = 'detailed'

    try:
        # ==============================
        # 🧠 GET / CREATE CONVERSATION
        # ==============================
        if conversation_id:
            print("🔎 Fetching existing conversation")
            conversation = Conversation.query.filter_by(
                id=conversation_id,
                user_id=current_user.id
            ).first()

            if not conversation:
                return jsonify({'error': 'Conversation not found'}), 404
        else:
            print("🆕 Creating new conversation")
            conversation = Conversation(
                user_id=current_user.id,
                messages=[]
            )
            db.session.add(conversation)
            db.session.flush()

        # ==============================
        # 💬 SAVE USER MESSAGE
        # ==============================
        user_msg = {
            'role': 'user',
            'content': user_message,
            'timestamp': datetime.utcnow().isoformat()
        }
        conversation.messages.append(user_msg)

        # ==============================
        # 📜 HISTORY
        # ==============================
        conversation_history = [
            {'role': msg['role'], 'content': msg['content']}
            for msg in conversation.messages[-10:]
        ]

        # ==============================
        # 📄 GET PDF TEXT
        # ==============================
        print("📄 Fetching PDF content...")
        content_id = data.get('content_id')
        pdf_text = ""

        if content_id:
            content = db.session.get(Content, content_id)
            if content and content.original_text:
                pdf_text = content.original_text
                print("✅ Loaded specific PDF")
        else:
            print("📄 Fetching PDF...")

            content_id = data.get("content_id")
            pdf_text = ""

            if content_id:
                content = db.session.get(Content, content_id)
                if content and content.original_text:
                    pdf_text = content.original_text
                    print("✅ Using selected PDF")
            else:
                print("⚠️ No PDF selected")
           

        # ==============================
        # 📚 GET COURSE CONTENT
        # ==============================
        print("📚 Fetching course...")

        course_id = data.get("course_id")
        course_text = ""

        if course_id:
            from app.models import Course
            course = Course.query.get(course_id)

            if course:
                texts = [m.content for m in course.modules if m.content]
                course_text = "\n\n".join(texts)
                print("✅ Using selected course")
            else:
                print("❌ Course not found")
        else:
            print("⚠️ No course selected")

        # ==============================
        # 🧠 COMBINE
        # ==============================
        master_text = f"{pdf_text}\n\n{course_text}"
        print("🧠 Master text length:", len(master_text))

        # ==============================
        # ⚡ STREAM RESPONSE
        # ==============================
        def generate():
            print("⚡ Streaming started...")
            full_response = []

            if master_text.strip():
                print("🧠 Using SEMANTIC tutor")
                generator = stream_semantic_tutor_response(user_message, master_text)
            else:
                print("🤖 Using LOCAL AI")
                generator = stream_local_tutor_response(
                    user_message,
                    conversation_history[:-1],
                    depth
                )

            try:
                for chunk in generator:
                    print("📤 Chunk:", chunk[:40])
                    full_response.append(chunk)
                    yield f"data: {json.dumps({'chunk': chunk})}\n\n"

                print("✅ Streaming complete")

                assistant_msg = {
                    'role': 'assistant',
                    'content': ''.join(full_response),
                    'timestamp': datetime.utcnow().isoformat()
                }

                conversation.messages.append(assistant_msg)
                conversation.updated_at = datetime.utcnow()
                db.session.commit()

                print("💾 Saved to DB")

                yield f"data: {json.dumps({'done': True, 'conversation_id': conversation.id})}\n\n"

            except Exception as err:
                print("❌ STREAM ERROR:", str(err))
                yield f"data: {json.dumps({'error': str(err)})}\n\n"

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
        print("❌ FULL ERROR:", str(e))
        return jsonify({'error': str(e)}), 500


# ==============================
# 📜 GET ALL CONVERSATIONS
# ==============================
@tutor_bp.route('/conversations', methods=['GET'])
@jwt_required_custom
def get_conversations(current_user):
    try:
        conversations = Conversation.query.filter_by(
            user_id=current_user.id
        ).order_by(Conversation.updated_at.desc()).all()

        return jsonify({
            'conversations': [
                {
                    'id': c.id,
                    'topic': c.topic,
                    'message_count': len(c.messages),
                    'last_message': c.messages[-1]['content'][:100] if c.messages else '',
                    'created_at': c.created_at.isoformat(),
                    'updated_at': c.updated_at.isoformat()
                }
                for c in conversations
            ]
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ==============================
# 💬 GET ONE CONVERSATION
# ==============================
@tutor_bp.route('/conversations/<int:conversation_id>', methods=['GET'])
@jwt_required_custom
def get_conversation(current_user, conversation_id):
    conversation = Conversation.query.filter_by(
        id=conversation_id,
        user_id=current_user.id
    ).first()

    if not conversation:
        return jsonify({'error': 'Not found'}), 404

    return jsonify({
        'id': conversation.id,
        'messages': conversation.messages
    }), 200


# ==============================
# 👍 FEEDBACK
# ==============================
@tutor_bp.route('/feedback', methods=['POST'])
@jwt_required_custom
def submit_feedback(current_user):
    data = request.get_json()

    try:
        feedback = TutorFeedback(
            user_id=current_user.id,
            conversation_id=data['conversation_id'],
            message_index=data['message_index'],
            rating=data['rating']
        )

        db.session.add(feedback)
        db.session.commit()

        return jsonify({'message': 'Feedback saved'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500