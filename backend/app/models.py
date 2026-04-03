from datetime import datetime
from sqlalchemy.dialects.postgresql import JSON
from app import db


# ================= USER =================
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='Student')
    profile_picture = db.Column(db.String(255))
    is_verified = db.Column(db.Boolean, default=False)
    verification_token = db.Column(db.String(255))
    reset_token = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    enrollments = db.relationship('Enrollment', backref='user', lazy='dynamic')
    questions_asked = db.relationship('ForumQuestion', backref='student', lazy='dynamic', foreign_keys='ForumQuestion.student_id')
    answers_given = db.relationship('ForumAnswer', backref='teacher', lazy='dynamic', foreign_keys='ForumAnswer.teacher_id')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'role': self.role,
            'is_verified': self.is_verified
        }


# ================= COURSE =================
class Course(db.Model):
    __tablename__ = 'courses'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    instructor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    thumbnail = db.Column(db.String(500))
    category = db.Column(db.String(100))
    level = db.Column(db.String(50))
    is_published = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    modules = db.relationship('CourseModule', backref='course', lazy='dynamic', cascade='all, delete-orphan')
    enrollments = db.relationship('Enrollment', backref='course', lazy='dynamic', cascade='all, delete-orphan')
    forum_questions = db.relationship('ForumQuestion', backref='course', lazy='dynamic', cascade='all, delete-orphan')

    def to_dict(self, include_modules=False):
        data = {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'category': self.category,
            'level': self.level,
            'is_published': self.is_published
        }
        if include_modules:
            data['modules'] = [m.to_dict() for m in self.modules]
        return data


# ================= MODULE =================
class CourseModule(db.Model):
    __tablename__ = 'course_modules'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    content = db.Column(db.Text)
    order = db.Column(db.Integer, default=0)
    video_url = db.Column(db.String(500))
    resources = db.Column(JSON)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'order': self.order
        }


# ================= ENROLLMENT =================
class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    progress = db.Column(db.Float, default=0.0)
    last_accessed = db.Column(db.DateTime, default=datetime.utcnow)
    completed_modules = db.Column(JSON, default=list)

    __table_args__ = (db.UniqueConstraint('user_id', 'course_id', name='unique_enrollment'),)
    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "course_id": self.course_id,
            "progress": self.progress,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


# ================= FORUM =================
class ForumQuestion(db.Model):
    __tablename__ = 'forum_questions'
    
    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    question_text = db.Column(db.Text, nullable=False)
    is_answered = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    answers = db.relationship('ForumAnswer', backref='question', lazy=True, cascade='all, delete-orphan')

    def to_dict(self, include_answers=False):
        data = {
            'id': self.id,
            'title': self.title,
            'question_text': self.question_text,
            'student_name': self.student.name,
            'created_at': self.created_at.strftime("%d %b %Y, %I:%M %p")
        }

        if include_answers:
            data['answers'] = [a.to_dict() for a in self.answers]

        return data


class ForumAnswer(db.Model):
    __tablename__ = 'forum_answers'
    
    id = db.Column(db.Integer, primary_key=True)
    question_id = db.Column(db.Integer, db.ForeignKey('forum_questions.id'), nullable=False)
    teacher_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    answer_text = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "answer_text": self.answer_text,
            "teacher_name": self.teacher.name,
            "created_at": self.created_at.strftime("%d %b %Y, %I:%M %p")
        }


# ================= QUIZ QUESTIONS (FIXED) =================
class QuizQuestion(db.Model):
    __tablename__ = "quiz_question"

    id = db.Column(db.Integer, primary_key=True)
    course_id = db.Column(db.Integer, db.ForeignKey('courses.id'), nullable=False)

    question_text = db.Column(db.Text)

    option_a = db.Column(db.Text, nullable=False)
    option_b = db.Column(db.Text, nullable=False)
    option_c = db.Column(db.Text, nullable=False)
    option_d = db.Column(db.Text, nullable=False)

    correct_answer = db.Column(db.String(1), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "question": self.question_text,
            "options": [
                self.option_a,
                self.option_b,
                self.option_c,
                self.option_d
            ],
            "correct_answer": self.correct_answer
        }


# ================= CLASSROOM =================
class Classroom(db.Model):
    __tablename__ = 'classrooms'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    invite_code = db.Column(db.String(20), unique=True, nullable=False)
    educator_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    students = db.relationship('ClassroomStudent', backref='classroom', lazy='dynamic')


class ClassroomStudent(db.Model):
    __tablename__ = 'classroom_students'
    
    id = db.Column(db.Integer, primary_key=True)
    classroom_id = db.Column(db.Integer, db.ForeignKey('classrooms.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)


# ================= CONTENT =================
class Content(db.Model):
    __tablename__ = 'content'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(255))
    file_path = db.Column(db.String(500))
    file_path = db.Column(db.String(500))
    content_type = db.Column(db.String(50))   # ✅ ADD
    original_text = db.Column(db.Text)        # ✅ ADD
    
    summary = db.Column(db.Text)              # ✅ ADD
    summary_length = db.Column(db.String(20)) # ✅ ADD
    
    flashcards = db.Column(db.JSON)           # ✅ ADD
    
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())  # ✅ ADD

class ContentAssignment(db.Model):
    __tablename__ = 'content_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    classroom_id = db.Column(db.Integer, db.ForeignKey('classrooms.id'), nullable=False)
    content_id = db.Column(db.Integer, db.ForeignKey('content.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    due_date = db.Column(db.DateTime)

    __table_args__ = (
        db.UniqueConstraint('classroom_id', 'content_id', name='unique_classroom_content'),
    )
# ================= QUIZ =================
class Quiz(db.Model):
    __tablename__ = 'quizzes'
    
    id = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(255))
    questions = db.Column(JSON)


class QuizResult(db.Model):
    __tablename__ = 'quiz_results'

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    topic = db.Column(db.String(255), nullable=True)

    score = db.Column(db.Float, nullable=False)

    total_questions = db.Column(db.Integer, nullable=False)

    correct_answers = db.Column(db.Integer, nullable=False)

    answers = db.Column(db.JSON, nullable=True)

    difficulty_progression = db.Column(db.JSON, nullable=True)

    completed_at = db.Column(db.DateTime, default=db.func.current_timestamp())

    # relationship (optional but good)
    user = db.relationship('User', backref='quiz_results')


# ================= CHAT =================
class Conversation(db.Model):
    __tablename__ = 'conversations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    messages = db.Column(JSON)


class TutorFeedback(db.Model):
    __tablename__ = 'tutor_feedback'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer)
    rating = db.Column(db.String(10))


class UserActivity(db.Model):
    __tablename__ = 'user_activity'
    
    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))

    activity_type = db.Column(db.String(50))

    description = db.Column(db.String(255))   # ✅ ADD THIS

    activity_metadata = db.Column(db.JSON)    # ✅ ADD THIS

    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())  # ✅ ADD THIS