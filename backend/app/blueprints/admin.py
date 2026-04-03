"""
Admin Blueprint
Complete admin dashboard for managing all system resources
"""

from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import (
    User, Course, CourseModule, Enrollment, 
    ForumQuestion, ForumAnswer, Content, 
    Classroom, Quiz, QuizResult, UserActivity
)
from app.utils.decorators import jwt_required_custom
from datetime import datetime, timedelta
from sqlalchemy import func, desc
import logging

logger = logging.getLogger(__name__)

system_admin_bp = Blueprint('system_admin', __name__)


from functools import wraps

def require_admin(f):
    @wraps(f)  # 🔥 THIS FIXES EVERYTHING
    def admin_check_wrapper(current_user, *args, **kwargs): 
        if current_user.role != 'Admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(current_user, *args, **kwargs)
    return admin_check_wrapper


# ==================== DASHBOARD OVERVIEW ====================

@system_admin_bp.route('/dashboard', methods=['GET'])
@jwt_required_custom
@require_admin
def get_dashboard_stats(current_user):
    """Get comprehensive dashboard statistics"""
    try:
        # User Statistics
        total_users = User.query.count()
        students = User.query.filter_by(role='Student').count()
        educators = User.query.filter_by(role='Educator').count()
        verified_users = User.query.filter_by(is_verified=True).count()
        
        # Recent registrations (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        recent_users = User.query.filter(User.created_at >= thirty_days_ago).count()
        
        # Course Statistics
        total_courses = Course.query.count()
        published_courses = Course.query.filter_by(is_published=True).count()
        draft_courses = Course.query.filter_by(is_published=False).count()
        
        # Enrollment Statistics
        total_enrollments = Enrollment.query.count()
        active_enrollments = Enrollment.query.filter(
            Enrollment.last_accessed >= datetime.utcnow() - timedelta(days=7)
        ).count()
        
        # Content Statistics
        total_content = Content.query.count()
        total_quizzes = Quiz.query.count()
        total_quiz_attempts = QuizResult.query.count()
        
        # Forum Statistics
        total_questions = ForumQuestion.query.count()
        answered_questions = ForumQuestion.query.filter_by(is_answered=True).count()
        unanswered_questions = total_questions - answered_questions
        
        # Classroom Statistics
        total_classrooms = Classroom.query.count()
        
        # Recent Activity (last 7 days)
        seven_days_ago = datetime.utcnow() - timedelta(days=7)
        recent_activity = UserActivity.query.filter(
            UserActivity.created_at >= seven_days_ago
        ).count()
        
        # Top performing students (by quiz scores)
        top_students = db.session.query(
            User.id, User.name, func.avg(QuizResult.score).label('avg_score')
        ).join(QuizResult).group_by(User.id, User.name).order_by(
            desc('avg_score')
        ).limit(5).all()
        
        # Most enrolled courses
        popular_courses = db.session.query(
            Course.id, Course.title, func.count(Enrollment.id).label('enrollment_count')
        ).join(Enrollment).group_by(Course.id, Course.title).order_by(
            desc('enrollment_count')
        ).limit(5).all()
        
        return jsonify({
            'users': {
                'total': total_users,
                'students': students,
                'educators': educators,
                'verified': verified_users,
                'recent_registrations': recent_users
            },
            'courses': {
                'total': total_courses,
                'published': published_courses,
                'drafts': draft_courses
            },
            'enrollments': {
                'total': total_enrollments,
                'active': active_enrollments
            },
            'content': {
                'total_content': total_content,
                'total_quizzes': total_quizzes,
                'quiz_attempts': total_quiz_attempts
            },
            'forum': {
                'total_questions': total_questions,
                'answered': answered_questions,
                'unanswered': unanswered_questions
            },
            'classrooms': {
                'total': total_classrooms
            },
            'activity': {
                'recent_activity_count': recent_activity
            },
            'insights': {
                'top_students': [
                    {'id': s[0], 'name': s[1], 'avg_score': round(s[2], 2)}
                    for s in top_students
                ],
                'popular_courses': [
                    {'id': c[0], 'title': c[1], 'enrollments': c[2]}
                    for c in popular_courses
                ]
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_dashboard_stats: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard stats'}), 500


# ==================== USER MANAGEMENT ====================

@system_admin_bp.route('/users', methods=['GET'])
@jwt_required_custom
@require_admin
def get_all_users(current_user):
    """Get all users with pagination and filters"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        role = request.args.get('role')  # Student, Educator, Admin
        search = request.args.get('search', '').strip()
        verified = request.args.get('verified')  # true, false
        
        query = User.query
        
        # Apply filters
        if role:
            query = query.filter_by(role=role)
        
        if verified is not None:
            is_verified = verified.lower() == 'true'
            query = query.filter_by(is_verified=is_verified)
        
        if search:
            query = query.filter(
                db.or_(
                    User.name.ilike(f'%{search}%'),
                    User.email.ilike(f'%{search}%')
                )
            )
        
        # Paginate
        pagination = query.order_by(User.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        users = []
        for user in pagination.items:
            user_data = user.to_dict()
            user_data['enrollment_count'] = user.enrollments.count()
            user_data['questions_count'] = user.questions_asked.count()
            user_data['created_at'] = user.created_at.isoformat()
            users.append(user_data)
        
        return jsonify({
            'users': users,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages,
            'has_next': pagination.has_next,
            'has_prev': pagination.has_prev
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_all_users: {str(e)}")
        return jsonify({'error': 'Failed to fetch users'}), 500


@system_admin_bp.route('/users/<int:user_id>', methods=['GET'])
@jwt_required_custom
@require_admin
def get_user_detail(current_user, user_id):
    """Get detailed user information"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Get user stats
        enrollments = Enrollment.query.filter_by(user_id=user_id).all()
        questions = ForumQuestion.query.filter_by(student_id=user_id).all()
        answers = ForumAnswer.query.filter_by(teacher_id=user_id).all()
        quiz_results = QuizResult.query.filter_by(user_id=user_id).all()
        content_created = Content.query.filter_by(user_id=user_id).all()
        
        avg_quiz_score = db.session.query(
            func.avg(QuizResult.score)
        ).filter_by(user_id=user_id).scalar() or 0
        
        user_data = user.to_dict()
        user_data.update({
            'created_at': user.created_at.isoformat(),
            'updated_at': user.updated_at.isoformat(),
            'profile_picture': user.profile_picture,
            'stats': {
                'enrollments_count': len(enrollments),
                'questions_asked': len(questions),
                'answers_given': len(answers),
                'quiz_attempts': len(quiz_results),
                'avg_quiz_score': round(avg_quiz_score, 2),
                'content_created': len(content_created)
            },
            'enrollments': [
                {
                    'course_id': e.course_id,
                    'course_title': e.course.title,
                    'progress': e.progress,
                    'enrolled_at': e.enrolled_at.isoformat()
                }
                for e in enrollments
            ]
        })
        
        return jsonify(user_data), 200
        
    except Exception as e:
        logger.error(f"Error in get_user_detail: {str(e)}")
        return jsonify({'error': 'Failed to fetch user details'}), 500


@system_admin_bp.route('/users/<int:user_id>', methods=['PUT'])
@jwt_required_custom
@require_admin
def update_user(current_user, user_id):
    """Update user information"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update allowed fields
        if 'name' in data:
            user.name = data['name']
        if 'email' in data:
            # Check if email already exists
            existing = User.query.filter_by(email=data['email']).first()
            if existing and existing.id != user_id:
                return jsonify({'error': 'Email already exists'}), 400
            user.email = data['email']
        if 'role' in data and data['role'] in ['Student', 'Educator', 'Admin']:
            user.role = data['role']
        if 'is_verified' in data:
            user.is_verified = data['is_verified']
        
        user.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"User {user_id} updated by admin {current_user.id}")
        
        return jsonify({
            'message': 'User updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error in update_user: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to update user'}), 500


@system_admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@jwt_required_custom
@require_admin
def delete_user(current_user, user_id):
    """Delete a user and all associated data"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Prevent self-deletion
        if user_id == current_user.id:
            return jsonify({'error': 'Cannot delete your own account'}), 400
        
        user_email = user.email
        db.session.delete(user)
        db.session.commit()
        
        logger.info(f"User {user_email} deleted by admin {current_user.id}")
        
        return jsonify({'message': 'User deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error in delete_user: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to delete user'}), 500


# ==================== COURSE MANAGEMENT ====================

@system_admin_bp.route('/courses', methods=['GET'])
@jwt_required_custom
@require_admin
def get_all_courses(current_user):
    """Get all courses with filters"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        published = request.args.get('published')  # true, false
        search = request.args.get('search', '').strip()
        category = request.args.get('category')
        
        query = Course.query
        
        if published is not None:
            is_published = published.lower() == 'true'
            query = query.filter_by(is_published=is_published)
        
        if category:
            query = query.filter_by(category=category)
        
        if search:
            query = query.filter(
                db.or_(
                    Course.title.ilike(f'%{search}%'),
                    Course.description.ilike(f'%{search}%')
                )
            )
        
        pagination = query.order_by(Course.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        courses = []
        for course in pagination.items:
            course_data = course.to_dict()
            course_data.update({
                'instructor_name': User.query.get(course.instructor_id).name,
                'modules_count': course.modules.count(),
                'enrollments_count': course.enrollments.count(),
                'created_at': course.created_at.isoformat()
            })
            courses.append(course_data)
        
        return jsonify({
            'courses': courses,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_all_courses: {str(e)}")
        return jsonify({'error': 'Failed to fetch courses'}), 500


@system_admin_bp.route('/courses/<int:course_id>', methods=['GET'])
@jwt_required_custom
@require_admin
def get_course_detail(current_user, course_id):
    """Get detailed course information"""
    try:
        course = Course.query.get(course_id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        course_data = course.to_dict(include_modules=True)
        course_data.update({
            'instructor': User.query.get(course.instructor_id).to_dict(),
            'enrollments_count': course.enrollments.count(),
            'questions_count': course.forum_questions.count(),
            'created_at': course.created_at.isoformat(),
            'enrollments': [
                {
                    'user_id': e.user_id,
                    'user_name': e.user.name,
                    'progress': e.progress,
                    'enrolled_at': e.enrolled_at.isoformat()
                }
                for e in course.enrollments.all()
            ]
        })
        
        return jsonify(course_data), 200
        
    except Exception as e:
        logger.error(f"Error in get_course_detail: {str(e)}")
        return jsonify({'error': 'Failed to fetch course details'}), 500


@system_admin_bp.route('/courses', methods=['POST'])
@jwt_required_custom
@require_admin
def create_course(current_user):
    """Create a new course"""
    try:
        data = request.get_json()
        
        required_fields = ['title', 'instructor_id']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Verify instructor exists and is an educator
        instructor = User.query.get(data['instructor_id'])
        if not instructor:
            return jsonify({'error': 'Instructor not found'}), 404
        if instructor.role not in ['Educator', 'Admin']:
            return jsonify({'error': 'User must be an Educator to teach courses'}), 400
        
        course = Course(
            title=data['title'],
            description=data.get('description'),
            instructor_id=data['instructor_id'],
            category=data.get('category'),
            level=data.get('level', 'Beginner'),
            thumbnail=data.get('thumbnail'),
            is_published=data.get('is_published', False)
        )
        
        db.session.add(course)
        db.session.commit()
        
        logger.info(f"Course {course.id} created by admin {current_user.id}")
        
        return jsonify({
            'message': 'Course created successfully',
            'course': course.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error in create_course: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to create course'}), 500


@system_admin_bp.route('/courses/<int:course_id>', methods=['PUT'])
@jwt_required_custom
@require_admin
def update_course(current_user, course_id):
    """Update course information"""
    try:
        course = Course.query.get(course_id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        data = request.get_json()
        
        # Update fields
        if 'title' in data:
            course.title = data['title']
        if 'description' in data:
            course.description = data['description']
        if 'category' in data:
            course.category = data['category']
        if 'level' in data:
            course.level = data['level']
        if 'thumbnail' in data:
            course.thumbnail = data['thumbnail']
        if 'is_published' in data:
            course.is_published = data['is_published']
        if 'instructor_id' in data:
            instructor = User.query.get(data['instructor_id'])
            if not instructor or instructor.role not in ['Educator', 'Admin']:
                return jsonify({'error': 'Invalid instructor'}), 400
            course.instructor_id = data['instructor_id']
        
        db.session.commit()
        
        logger.info(f"Course {course_id} updated by admin {current_user.id}")
        
        return jsonify({
            'message': 'Course updated successfully',
            'course': course.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error in update_course: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to update course'}), 500


@system_admin_bp.route('/courses/<int:course_id>', methods=['DELETE'])
@jwt_required_custom
@require_admin
def delete_course(current_user, course_id):
    """Delete a course and all associated data"""
    try:
        course = Course.query.get(course_id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        course_title = course.title
        db.session.delete(course)
        db.session.commit()
        
        logger.info(f"Course '{course_title}' deleted by admin {current_user.id}")
        
        return jsonify({'message': 'Course deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error in delete_course: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to delete course'}), 500


# ==================== MODULE MANAGEMENT ====================

@system_admin_bp.route('/courses/<int:course_id>/modules', methods=['POST'])
@jwt_required_custom
@require_admin
def add_module_to_course(current_user, course_id):
    """Add a module to a course"""
    try:
        course = Course.query.get(course_id)
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        data = request.get_json()
        
        if 'title' not in data:
            return jsonify({'error': 'Module title is required'}), 400
        
        # Get next order number
        max_order = db.session.query(func.max(CourseModule.order)).filter_by(
            course_id=course_id
        ).scalar() or 0
        
        module = CourseModule(
            course_id=course_id,
            title=data['title'],
            content=data.get('content'),
            order=data.get('order', max_order + 1),
            video_url=data.get('video_url'),
            resources=data.get('resources', [])
        )
        
        db.session.add(module)
        db.session.commit()
        
        logger.info(f"Module added to course {course_id} by admin {current_user.id}")
        
        return jsonify({
            'message': 'Module added successfully',
            'module': module.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error in add_module_to_course: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to add module'}), 500


@system_admin_bp.route('/modules/<int:module_id>', methods=['PUT'])
@jwt_required_custom
@require_admin
def update_module(current_user, module_id):
    """Update a course module"""
    try:
        module = CourseModule.query.get(module_id)
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        data = request.get_json()
        
        if 'title' in data:
            module.title = data['title']
        if 'content' in data:
            module.content = data['content']
        if 'order' in data:
            module.order = data['order']
        if 'video_url' in data:
            module.video_url = data['video_url']
        if 'resources' in data:
            module.resources = data['resources']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Module updated successfully',
            'module': module.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Error in update_module: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to update module'}), 500


@system_admin_bp.route('/modules/<int:module_id>', methods=['DELETE'])
@jwt_required_custom
@require_admin
def delete_module(current_user, module_id):
    """Delete a course module"""
    try:
        module = CourseModule.query.get(module_id)
        if not module:
            return jsonify({'error': 'Module not found'}), 404
        
        db.session.delete(module)
        db.session.commit()
        
        return jsonify({'message': 'Module deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error in delete_module: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to delete module'}), 500


# ==================== FORUM/Q&A MANAGEMENT ====================

@system_admin_bp.route('/questions', methods=['GET'])
@jwt_required_custom
@require_admin
def get_all_questions(current_user):
    """Get all forum questions with filters"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        answered = request.args.get('answered')  # true, false
        course_id = request.args.get('course_id', type=int)
        
        query = ForumQuestion.query
        
        if answered is not None:
            is_answered = answered.lower() == 'true'
            query = query.filter_by(is_answered=is_answered)
        
        if course_id:
            query = query.filter_by(course_id=course_id)
        
        pagination = query.order_by(ForumQuestion.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        questions = []
        for q in pagination.items:
            question_data = {
                'id': q.id,
                'course_id': q.course_id,
                'course_title': q.course.title,
                'student_id': q.student_id,
                'student_name': q.student.name,
                'title': q.title,
                'question_text': q.question_text,
                'is_answered': q.is_answered,
                'answers_count': q.answers.count(),
                'created_at': q.created_at.isoformat()
            }
            questions.append(question_data)
        
        return jsonify({
            'questions': questions,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_all_questions: {str(e)}")
        return jsonify({'error': 'Failed to fetch questions'}), 500


@system_admin_bp.route('/questions/<int:question_id>', methods=['GET'])
@jwt_required_custom
@require_admin
def get_question_detail(current_user, question_id):
    """Get question with all answers"""
    try:
        question = ForumQuestion.query.get(question_id)
        if not question:
            return jsonify({'error': 'Question not found'}), 404
        
        answers = []
        for answer in question.answers.all():
            answers.append({
                'id': answer.id,
                'teacher_id': answer.teacher_id,
                'teacher_name': answer.teacher.name,
                'answer_text': answer.answer_text,
                'created_at': answer.created_at.isoformat()
            })
        
        return jsonify({
            'id': question.id,
            'course_id': question.course_id,
            'course_title': question.course.title,
            'student_id': question.student_id,
            'student_name': question.student.name,
            'title': question.title,
            'question_text': question.question_text,
            'is_answered': question.is_answered,
            'created_at': question.created_at.isoformat(),
            'answers': answers
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_question_detail: {str(e)}")
        return jsonify({'error': 'Failed to fetch question details'}), 500


@system_admin_bp.route('/questions/<int:question_id>', methods=['DELETE'])
@jwt_required_custom
@require_admin
def delete_question(current_user, question_id):
    """Delete a question and all its answers"""
    try:
        question = ForumQuestion.query.get(question_id)
        if not question:
            return jsonify({'error': 'Question not found'}), 404
        
        db.session.delete(question)
        db.session.commit()
        
        logger.info(f"Question {question_id} deleted by admin {current_user.id}")
        
        return jsonify({'message': 'Question deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error in delete_question: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to delete question'}), 500


@system_admin_bp.route('/answers/<int:answer_id>', methods=['DELETE'])
@jwt_required_custom
@require_admin
def delete_answer(current_user, answer_id):
    """Delete an answer"""
    try:
        answer = ForumAnswer.query.get(answer_id)
        if not answer:
            return jsonify({'error': 'Answer not found'}), 404
        
        # Update question's answered status if this was the only answer
        question = answer.question
        db.session.delete(answer)
        
        if question.answers.count() == 0:
            question.is_answered = False
        
        db.session.commit()
        
        return jsonify({'message': 'Answer deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error in delete_answer: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to delete answer'}), 500


# ==================== CONTENT MANAGEMENT ====================

@system_admin_bp.route('/content', methods=['GET'])
@jwt_required_custom
@require_admin
def get_all_content(current_user):
    """Get all uploaded content"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        content_type = request.args.get('type')  # pdf, txt
        
        query = Content.query
        
        if content_type:
            query = query.filter_by(content_type=content_type)
        
        pagination = query.order_by(Content.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        content_list = []
        for content in pagination.items:
            content_data = {
                'id': content.id,
                'user_id': content.user_id,
                'user_name': User.query.get(content.user_id).name,
                'title': content.title,
                'content_type': content.content_type,
                'has_summary': content.summary is not None,
                'has_flashcards': content.flashcards is not None,
                'created_at': content.created_at.isoformat()
            }
            content_list.append(content_data)
        
        return jsonify({
            'content': content_list,
            'total': pagination.total,
            'page': page,
            'per_page': per_page,
            'pages': pagination.pages
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_all_content: {str(e)}")
        return jsonify({'error': 'Failed to fetch content'}), 500


@system_admin_bp.route('/content/<int:content_id>', methods=['DELETE'])
@jwt_required_custom
@require_admin
def delete_content(current_user, content_id):
    """Delete content"""
    try:
        content = Content.query.get(content_id)
        if not content:
            return jsonify({'error': 'Content not found'}), 404
        
        # Delete associated file
        import os
        if os.path.exists(content.file_path):
            os.remove(content.file_path)
        
        db.session.delete(content)
        db.session.commit()
        
        logger.info(f"Content {content_id} deleted by admin {current_user.id}")
        
        return jsonify({'message': 'Content deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error in delete_content: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to delete content'}), 500


# ==================== ANALYTICS ====================

@system_admin_bp.route('/analytics/users', methods=['GET'])
@jwt_required_custom
@require_admin
def get_user_analytics(current_user):
    """Get user registration and activity analytics"""
    try:
        days = request.args.get('days', 30, type=int)
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Daily registrations
        daily_registrations = db.session.query(
            func.date(User.created_at).label('date'),
            func.count(User.id).label('count')
        ).filter(
            User.created_at >= start_date
        ).group_by(
            func.date(User.created_at)
        ).all()
        
        # Role distribution
        role_distribution = db.session.query(
            User.role,
            func.count(User.id).label('count')
        ).group_by(User.role).all()
        
        return jsonify({
            'daily_registrations': [
                {'date': str(r[0]), 'count': r[1]}
                for r in daily_registrations
            ],
            'role_distribution': [
                {'role': r[0], 'count': r[1]}
                for r in role_distribution
            ]
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_user_analytics: {str(e)}")
        return jsonify({'error': 'Failed to fetch user analytics'}), 500


@system_admin_bp.route('/analytics/courses', methods=['GET'])
@jwt_required_custom
@require_admin
def get_course_analytics(current_user):
    """Get course enrollment and completion analytics"""
    try:
        # Top courses by enrollment
        top_courses = db.session.query(
            Course.id, Course.title, func.count(Enrollment.id).label('enrollments')
        ).join(Enrollment).group_by(Course.id, Course.title).order_by(
            desc('enrollments')
        ).limit(10).all()
        
        # Average completion rate
        avg_progress = db.session.query(
            func.avg(Enrollment.progress)
        ).scalar() or 0
        
        # Enrollments by category
        category_enrollments = db.session.query(
            Course.category,
            func.count(Enrollment.id).label('enrollments')
        ).join(Enrollment).group_by(Course.category).all()
        
        return jsonify({
            'top_courses': [
                {'id': c[0], 'title': c[1], 'enrollments': c[2]}
                for c in top_courses
            ],
            'avg_completion_rate': round(avg_progress, 2),
            'category_enrollments': [
                {'category': c[0] or 'Uncategorized', 'enrollments': c[1]}
                for c in category_enrollments
            ]
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_course_analytics: {str(e)}")
        return jsonify({'error': 'Failed to fetch course analytics'}), 500