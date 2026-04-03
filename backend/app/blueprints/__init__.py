from app.blueprints.auth import auth_bp
from app.services.semantic_tutor import stream_semantic_tutor_response
from app.blueprints.quiz import quiz_bp
from app.blueprints.content import content_bp
from app.blueprints.analytics import analytics_bp
from app.blueprints.educator import educator_bp
from app.blueprints.qna import qna_bp
__all__ = [
    'auth_bp',
    'tutor_bp',
    'quiz_bp',
    'content_bp',
    'analytics_bp',
    'educator_bp'
]