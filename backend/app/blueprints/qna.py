"""
Q&A Blueprint - FIXED VERSION
"""

from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import ForumQuestion, ForumAnswer, Course, Enrollment
from app.utils.decorators import jwt_required_custom
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

qna_bp = Blueprint('qna', __name__)


# =========================
# GET ALL QUESTIONS (GLOBAL)
# =========================
@qna_bp.route('/all-questions', methods=['GET'])
@jwt_required_custom
def get_all_questions(current_user):
    try:
        questions = ForumQuestion.query.order_by(
            ForumQuestion.created_at.desc()
        ).all()

        return jsonify({
            "questions": [q.to_dict(include_answers=True) for q in questions]
        }), 200

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({'error': 'Failed to fetch questions'}), 500


# =========================
# GET + POST QUESTIONS (FIXED)
# =========================
@qna_bp.route('/courses/<int:course_id>/questions', methods=['GET', 'POST'])
@jwt_required_custom
def handle_questions(current_user, course_id):
    try:
        # =====================
        # ✅ GET → FETCH QUESTIONS
        # =====================
        if request.method == 'GET':
            questions = ForumQuestion.query.filter_by(
                course_id=course_id
            ).order_by(ForumQuestion.created_at.desc()).all()

            return jsonify({
                "questions": [q.to_dict(include_answers=True) for q in questions]
            }), 200

        # =====================
        # ✅ POST → ASK QUESTION
        # =====================
        if request.method == 'POST':
            data = request.get_json()

            if not data or 'title' not in data or 'question_text' not in data:
                return jsonify({'error': 'Title and question text are required'}), 400

            question = ForumQuestion(
                course_id=course_id,
                student_id=current_user.id,
                title=data['title'],
                question_text=data['question_text']
            )

            db.session.add(question)
            db.session.commit()

            return jsonify({
                'message': 'Question posted successfully',
                'question': question.to_dict()
            }), 201

    except Exception as e:
        print("QNA ERROR:", str(e))
        db.session.rollback()
        return jsonify({'error': 'Failed to process request'}), 500


# =========================
# ANSWER QUESTION
# =========================
@qna_bp.route('/questions/<int:question_id>/answers', methods=['POST'])
@jwt_required_custom
def answer_question(current_user, question_id):
    try:
        question = ForumQuestion.query.get(question_id)

        if not question:
            return jsonify({'error': 'Question not found'}), 404

        course = Course.query.get(question.course_id)

        # Only instructor can answer
        if course.instructor_id != current_user.id:
            return jsonify({'error': 'Only instructor can answer'}), 403

        data = request.get_json()

        if not data or 'answer_text' not in data:
            return jsonify({'error': 'Answer text required'}), 400

        answer = ForumAnswer(
            question_id=question_id,
            teacher_id=current_user.id,
            answer_text=data['answer_text']
        )

        question.is_answered = True
        question.updated_at = datetime.utcnow()

        db.session.add(answer)
        db.session.commit()

        return jsonify({
            'message': 'Answer posted successfully',
            'answer': answer.to_dict()
        }), 201

    except Exception as e:
        print("ANSWER ERROR:", str(e))
        db.session.rollback()
        return jsonify({'error': 'Failed to post answer'}), 500


# =========================
# ACCEPT ANSWER
# =========================
@qna_bp.route('/answers/<int:answer_id>/accept', methods=['PUT'])
@jwt_required_custom
def accept_answer(current_user, answer_id):
    try:
        answer = ForumAnswer.query.get(answer_id)

        if not answer:
            return jsonify({'error': 'Answer not found'}), 404

        question = ForumQuestion.query.get(answer.question_id)

        # Only question owner can accept
        if question.student_id != current_user.id:
            return jsonify({'error': 'Only question owner can accept'}), 403

        # Unmark all answers
        ForumAnswer.query.filter_by(
            question_id=question.id
        ).update({'is_accepted': False})

        answer.is_accepted = True
        db.session.commit()

        return jsonify({
            'message': 'Answer accepted',
            'answer': answer.to_dict()
        }), 200

    except Exception as e:
        print("ACCEPT ERROR:", str(e))
        db.session.rollback()
        return jsonify({'error': 'Failed to accept answer'}), 500


# =========================
# MY QUESTIONS
# =========================
@qna_bp.route('/my-questions', methods=['GET'])
@jwt_required_custom
def get_my_questions(current_user):
    try:
        questions = ForumQuestion.query.filter_by(
            student_id=current_user.id
        ).order_by(ForumQuestion.created_at.desc()).all()

        return jsonify({
            'questions': [q.to_dict(include_answers=True) for q in questions]
        }), 200

    except Exception as e:
        print("MY Q ERROR:", str(e))
        return jsonify({'error': 'Failed to fetch questions'}), 500