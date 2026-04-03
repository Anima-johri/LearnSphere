from flask import Flask
from app.config import config
from app.extensions import db, bcrypt, jwt, cors, migrate
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from wtforms import PasswordField
# 1. Define a Custom View Class to enable the 'Create' button
class MyAdminView(ModelView):
    can_create = True
    can_edit = True
    can_delete = True
    column_display_pk = True  # Shows the ID in the list

def create_app(config_name='development'):
    """Application factory pattern"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    from flask_cors import CORS
    CORS(
        app,
        resources={r"/api/*": {"origins": "*"}},
        supports_credentials=True
    )
    migrate.init_app(app, db)
    
    # Import Blueprints and Models inside the function
    from app.blueprints.auth import auth_bp
    from app.services.semantic_tutor import stream_semantic_tutor_response
    from app.blueprints.quiz import quiz_bp
    from app.blueprints.content import content_bp
    from app.blueprints.analytics import analytics_bp
    from app.blueprints.educator import educator_bp
    from app.blueprints.courses import courses_bp
    from app.blueprints.qna import qna_bp
    from app.blueprints.admin import system_admin_bp
    from app.blueprints.tutor import tutor_bp
    # CRITICAL: Import User model here
    from app.models import User, Course, CourseModule, ForumQuestion
    admin = Admin(app, name='LearnSphere Admin', url='/new-admin')
    # 2. Add views using the CUSTOM MyAdminView class
    # This adds the User tab with the Create button
    admin.add_view(MyAdminView(User, db.session, name="Users", endpoint="user_admin"))
    admin.add_view(MyAdminView(Course, db.session, name="Courses", endpoint="course_admin"))
    admin.add_view(MyAdminView(CourseModule, db.session, name="Modules", endpoint="module_admin"))
    admin.add_view(MyAdminView(ForumQuestion, db.session, name="Q&A Forum", endpoint="forum_admin"))

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
    app.register_blueprint(tutor_bp, url_prefix='/api/v1/tutor')
    app.register_blueprint(quiz_bp, url_prefix='/api/v1/quiz')
    app.register_blueprint(content_bp, url_prefix='/api/v1/content')
    app.register_blueprint(analytics_bp, url_prefix='/api/v1/analytics')
    app.register_blueprint(educator_bp, url_prefix='/api/v1/educator')
    app.register_blueprint(courses_bp, url_prefix='/api/v1/courses')
    app.register_blueprint(qna_bp, url_prefix='/api/v1/qna')
    
    
    # ... add views ...

    # Register your renamed CUSTOM admin blueprint
    app.register_blueprint(system_admin_bp, url_prefix='/api/v1/system-admin')

    @app.route('/health')
    def health():
        return {'status': 'healthy'}, 200
    @app.after_request
    def after_request(response):
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,POST,PUT,DELETE,OPTIONS')
        return response
    @app.errorhandler(404)
    def not_found(error):
        return {'error': 'Resource not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return {'error': 'Internal server error'}, 500
    
    return app