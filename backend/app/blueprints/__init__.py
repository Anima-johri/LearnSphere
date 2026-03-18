from app.blueprints.auth import auth_bp
from app.blueprints.tutor import tutor_bp
from app.blueprints.quiz import quiz_bp
from app.blueprints.content import content_bp
from app.blueprints.analytics import analytics_bp
from app.blueprints.educator import educator_bp

__all__ = [
    'auth_bp',
    'tutor_bp',
    'quiz_bp',
    'content_bp',
    'analytics_bp',
    'educator_bp'
]