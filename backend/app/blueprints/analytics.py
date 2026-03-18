from datetime import datetime, timedelta
from sqlalchemy import func
from flask import Blueprint, jsonify  # Added Blueprint and jsonify
from app.models import QuizResult, UserActivity  # Added missing models
from app.utils.decorators import jwt_required_custom

analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/v1/analytics')


@analytics_bp.route('/dashboard', methods=['GET'])
@jwt_required_custom
def get_dashboard(current_user):
    """
    FR5.1: Real-time Tracking
    FR5.2: Progress Visualization
    FR5.3: Strengths and Weaknesses
    FR5.4: Activity Log
    """
    try:
        # Get quiz results for charts
        results = QuizResult.query.filter_by(
            user_id=current_user.id
        ).order_by(QuizResult.completed_at.asc()).all()
        
        # FR5.2: Line chart - scores over time
        scores_over_time = [
            {
                'date': r.completed_at.strftime('%Y-%m-%d'),
                'score': r.score,
                'topic': r.topic
            }
            for r in results
        ]
        
        # FR5.2: Bar chart - topic mastery
        topic_mastery = {}
        for r in results:
            if r.topic not in topic_mastery:
                topic_mastery[r.topic] = {'scores': [], 'count': 0}
            topic_mastery[r.topic]['scores'].append(r.score)
            topic_mastery[r.topic]['count'] += 1
        
        mastery_data = [
            {
                'topic': topic,
                'average_score': sum(data['scores']) / len(data['scores']),
                'quiz_count': data['count']
            }
            for topic, data in topic_mastery.items()
        ]
        mastery_data.sort(key=lambda x: x['average_score'], reverse=True)
        
        # FR5.2: Pie chart - correct vs incorrect
        total_correct = sum(r.correct_answers for r in results)
        total_questions = sum(r.total_questions for r in results)
        total_incorrect = total_questions - total_correct
        
        accuracy_data = {
            'correct': total_correct,
            'incorrect': total_incorrect,
            'percentage': (total_correct / total_questions * 100) if total_questions > 0 else 0
        }
        
        # FR5.3: Strengths and Weaknesses
        strengths = mastery_data[:3]  # Top 3
        weaknesses = mastery_data[-3:] if len(mastery_data) > 3 else []
        weaknesses.reverse()  # Worst first
        
        # FR5.4: Activity Log
        activities = UserActivity.query.filter_by(
            user_id=current_user.id
        ).order_by(UserActivity.created_at.desc()).limit(10).all()
        
        activity_log = [
            {
                'type': a.activity_type,
                'description': a.description,
                'created_at': a.created_at.isoformat()
            }
            for a in activities
        ]
        
        # Overall stats
        total_quizzes = len(results)
        average_score = sum(r.score for r in results) / total_quizzes if total_quizzes > 0 else 0
        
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
        return jsonify({'error': f'Failed to fetch dashboard: {str(e)}'}), 500