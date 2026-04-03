from datetime import datetime, timedelta
from flask import Blueprint, jsonify
from app.models import QuizResult, UserActivity
from app.utils.decorators import jwt_required_custom

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/v1/analytics')


@analytics_bp.route('/dashboard', methods=['GET'])
@jwt_required_custom
def get_dashboard(current_user):
    try:
        # ===============================
        # FETCH QUIZ RESULTS
        # ===============================
        results = QuizResult.query.filter_by(
            user_id=current_user.id
        ).order_by(QuizResult.completed_at.asc()).all()

        # ===============================
        # SCORES OVER TIME
        # ===============================
        scores_over_time = [
            {
                'date': r.completed_at.strftime('%Y-%m-%d') if r.completed_at else "",
                'score': r.score or 0,
                'topic': r.topic or "General"
            }
            for r in results
        ]

        # ===============================
        # TOPIC MASTERY
        # ===============================
        topic_mastery = {}

        for r in results:
            topic = r.topic or "General"

            if topic not in topic_mastery:
                topic_mastery[topic] = {'scores': [], 'count': 0}

            topic_mastery[topic]['scores'].append(r.score or 0)
            topic_mastery[topic]['count'] += 1

        mastery_data = [
            {
                'topic': topic,
                'average_score': (
                    sum(data['scores']) / len(data['scores'])
                    if len(data['scores']) > 0 else 0
                ),
                'quiz_count': data['count']
            }
            for topic, data in topic_mastery.items()
        ]

        mastery_data.sort(key=lambda x: x['average_score'], reverse=True)

        # ===============================
        # ACCURACY
        # ===============================
        total_correct = sum((r.correct_answers or 0) for r in results)
        total_questions = sum((r.total_questions or 0) for r in results)
        total_incorrect = total_questions - total_correct

        accuracy_data = {
            'correct': total_correct,
            'incorrect': total_incorrect,
            'percentage': (
                (total_correct / total_questions * 100)
                if total_questions > 0 else 0
            )
        }

        # ===============================
        # STRENGTHS & WEAKNESSES
        # ===============================
        strengths = mastery_data[:3]
        weaknesses = mastery_data[-3:] if len(mastery_data) > 3 else []
        weaknesses.reverse()

        # ===============================
        # ACTIVITY LOG (SAFE VERSION)
        # ===============================
        activities = UserActivity.query.filter_by(
            user_id=current_user.id
        ).order_by(UserActivity.created_at.desc()).limit(10).all()

        activity_log = [
            {
                "type": a.activity_type or "",
                "description": getattr(a, "description", "") or "",
                "metadata": getattr(a, "activity_metadata", {}) or {},
                "created_at": (
                    a.created_at.isoformat()
                    if getattr(a, "created_at", None)
                    else None
                )
            }
            for a in activities
        ]

        # ===============================
        # OVERALL STATS
        # ===============================
        total_quizzes = len(results)

        average_score = (
            sum((r.score or 0) for r in results) / total_quizzes
            if total_quizzes > 0 else 0
        )

        # ===============================
        # RESPONSE
        # ===============================
        return jsonify({
            'overview': {
                'total_quizzes': total_quizzes,
                'average_score': average_score,
                'total_correct': total_correct,
                'total_questions': total_questions
            },
            'charts': {
                'scores_over_time': scores_over_time,
                'topic_mastery': mastery_data,
                'accuracy': accuracy_data
            },
            'strengths': strengths,
            'weaknesses': weaknesses,
            'recent_activity': activity_log
        }), 200

    except Exception as e:
        return jsonify({
            'error': f'Failed to fetch dashboard: {str(e)}'
        }), 500