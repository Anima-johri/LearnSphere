from datetime import datetime
from app.extensions import db
from sqlalchemy.dialects.postgresql import JSON

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='Student')  # Student, Educator
    profile_picture = db.Column(db.String(255))
    is_verified = db.Column(db.Boolean, default=False)
    verification_token = db.Column(db.String(255))
    reset_token = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    content_uploads = db.relationship('Content', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    quiz_results = db.relationship('QuizResult', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    conversations = db.relationship('Conversation', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    classrooms_created = db.relationship('Classroom', backref='educator', lazy='dynamic', 
                                        foreign_keys='Classroom.educator_id', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.email}>'


class Classroom(db.Model):
    __tablename__ = 'classrooms'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    invite_code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    educator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    students = db.relationship('ClassroomStudent', backref='classroom', lazy='dynamic', cascade='all, delete-orphan')
    assignments = db.relationship('ContentAssignment', backref='classroom', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Classroom {self.name}>'


class ClassroomStudent(db.Model):
    __tablename__ = 'classroom_students'
    
    id = db.Column(db.Integer, primary_key=True)
    classroom_id = db.Column(db.Integer, db.ForeignKey('classrooms.id'), nullable=False, index=True)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    joined_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    student = db.relationship('User', backref='classroom_memberships')
    
    __table_args__ = (db.UniqueConstraint('classroom_id', 'student_id', name='unique_classroom_student'),)


class Content(db.Model):
    __tablename__ = 'content'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(255), nullable=False)
    content_type = db.Column(db.String(20), nullable=False)  # pdf, txt
    file_path = db.Column(db.String(500), nullable=False)
    original_text = db.Column(db.Text)
    summary = db.Column(db.Text)
    summary_length = db.Column(db.String(20))  # short, medium, detailed
    flashcards = db.Column(JSON)  # JSON array of {term, definition}
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    assignments = db.relationship('ContentAssignment', backref='content', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Content {self.title}>'


class ContentAssignment(db.Model):
    __tablename__ = 'content_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    classroom_id = db.Column(db.Integer, db.ForeignKey('classrooms.id'), nullable=False, index=True)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False, index=True)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime)
    
    __table_args__ = (db.UniqueConstraint('classroom_id', 'content_id', name='unique_classroom_content'),)


class Quiz(db.Model):
    __tablename__ = 'quizzes'
    
    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(255), nullable=False, index=True)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=True)
    questions = db.Column(JSON, nullable=False)  # Array of question objects
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    results = db.relationship('QuizResult', backref='quiz', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Quiz {self.topic}>'


class QuizResult(db.Model):
    __tablename__ = 'quiz_results'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quizzes.id'), nullable=False, index=True)
    topic = db.Column(db.String(255), nullable=False, index=True)
    score = db.Column(db.Float, nullable=False)  # Percentage
    total_questions = db.Column(db.Integer, nullable=False)
    correct_answers = db.Column(db.Integer, nullable=False)
    answers = db.Column(JSON, nullable=False)  # User's answers with feedback
    difficulty_progression = db.Column(JSON)  # Track adaptive difficulty changes
    completed_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<QuizResult user={self.user_id} score={self.score}>'


class Conversation(db.Model):
    __tablename__ = 'conversations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    topic = db.Column(db.String(255))
    messages = db.Column(JSON, nullable=False)  # Array of {role, content, timestamp}
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Conversation user={self.user_id}>'


class TutorFeedback(db.Model):
    __tablename__ = 'tutor_feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    conversation_id = db.Column(db.Integer, db.ForeignKey('conversations.id'), nullable=False)
    message_index = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.String(10), nullable=False)  # thumbs_up, thumbs_down
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref='feedback_given')
    conversation = db.relationship('Conversation', backref='feedback')


class UserActivity(db.Model):
    __tablename__ = 'user_activity'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    activity_type = db.Column(db.String(50), nullable=False)  # quiz_completed, content_uploaded, etc.
    description = db.Column(db.String(500), nullable=False)
    activity_metadata = db.Column(JSON)  # Additional data (renamed from 'metadata')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    user = db.relationship('User', backref='activities')
    
    def __repr__(self):
        return f'<Activity {self.activity_type}>'