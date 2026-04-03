"""
Course Management Blueprint
Handles course creation, enrollment, and access control
"""

from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models import Course, CourseModule, Enrollment, User
from app.utils.decorators import jwt_required_custom
import logging
from datetime import datetime, timezone
logger = logging.getLogger(__name__)

courses_bp = Blueprint('courses', __name__)


@courses_bp.route('/explore', methods=['GET'])
def explore_courses():
    """
    Get all published courses for exploration
    Query params: category, level, search
    """
    try:
        # Get query parameters
        category = request.args.get('category')
        level = request.args.get('level')
        search = request.args.get('search', '').strip()
        
        # Build query
        query = Course.query.filter_by(is_published=True)
        
        if category:
            query = query.filter_by(category=category)
        
        if level:
            query = query.filter_by(level=level)
        
        if search:
            query = query.filter(
                db.or_(
                    Course.title.ilike(f'%{search}%'),
                    Course.description.ilike(f'%{search}%')
                )
            )
        
        courses = query.order_by(Course.created_at.desc()).all()
        
        return jsonify({
            'courses': [course.to_dict() for course in courses],
            'total': len(courses)
        }), 200
        
    except Exception as e:
        logger.error(f"Error in explore_courses: {str(e)}")
        return jsonify({'error': 'Failed to fetch courses'}), 500


@courses_bp.route('/my-courses', methods=['GET'])
@jwt_required_custom
def get_my_courses(current_user):
    """Get all courses the user is enrolled in"""
    try:
        enrollments = Enrollment.query.filter_by(user_id=current_user.id).all()
        
        courses = []
        for enrollment in enrollments:
            course_data = enrollment.course.to_dict()
            course_data['enrollment'] = {
                'enrolled_at': enrollment.enrolled_at.isoformat(),
                'progress': enrollment.progress,
                'last_accessed': enrollment.last_accessed.isoformat() if enrollment.last_accessed else None
            }
            courses.append(course_data)
        
        return jsonify({
            'courses': courses,
            'total': len(courses)
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_my_courses: {str(e)}")
        return jsonify({'error': 'Failed to fetch enrolled courses'}), 500


@courses_bp.route('/<int:course_id>', methods=['GET'])
@jwt_required_custom
def get_course_details(current_user, course_id):
    """
    Get detailed course information
    Only accessible if user is enrolled or is the instructor
    """
    try:
        course = Course.query.get(course_id)
        
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        # Check access: enrolled student or instructor
        is_enrolled = Enrollment.query.filter_by(
            user_id=current_user.id,
            course_id=course_id
        ).first() is not None
        
        is_instructor = course.instructor_id == current_user.id
        
        if not is_enrolled and not is_instructor and not course.is_published:
            return jsonify({'error': 'Access denied. Please enroll in this course.'}), 403
        
        # Get course with modules
        course_data = course.to_dict(include_modules=True)
        course_data['has_access'] = is_enrolled or is_instructor
        course_data['is_instructor'] = is_instructor
        
        # If enrolled, include progress
        if is_enrolled:
            enrollment = Enrollment.query.filter_by(
                user_id=current_user.id,
                course_id=course_id
            ).first()
            course_data['enrollment'] = {
    "progress": enrollment.progress if enrollment else 0,
    "completed_modules": enrollment.completed_modules if isinstance(enrollment.completed_modules, list) else []

    }
        
        return jsonify(course_data), 200
        
    except Exception as e:
        logger.error(f"Error in get_course_details: {str(e)}")
        return jsonify({'error': 'Failed to fetch course details'}), 500


@courses_bp.route('/<int:course_id>/enroll', methods=['POST'])
@jwt_required_custom
def enroll_in_course(current_user, course_id):
    """Enroll user in a course"""
    try:
        course = Course.query.get(course_id)
        
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        if not course.is_published:
            return jsonify({'error': 'This course is not available for enrollment'}), 400
        
        # Check if already enrolled
        existing_enrollment = Enrollment.query.filter_by(
            user_id=current_user.id,
            course_id=course_id
        ).first()
        
        if existing_enrollment:
            return jsonify({'error': 'Already enrolled in this course'}), 400
        
        # Create enrollment
        enrollment = Enrollment(
            user_id=current_user.id,
            course_id=course_id
        )
        
        db.session.add(enrollment)
        db.session.commit()
        
        logger.info(f"User {current_user.id} enrolled in course {course_id}")
        
        return jsonify({
            'message': 'Successfully enrolled in course',
            'enrollment': enrollment.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error in enroll_in_course: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to enroll in course'}), 500


@courses_bp.route('/<int:course_id>/modules/<int:module_id>/complete', methods=['POST'])
@jwt_required_custom
def complete_module(current_user, course_id, module_id):
    try:
        enrollment = Enrollment.query.filter_by(
            user_id=current_user.id,
            course_id=course_id
        ).first()

        if not enrollment:
            return jsonify({'error': 'Not enrolled in this course'}), 403

        module = CourseModule.query.filter_by(
            id=module_id,
            course_id=course_id
        ).first()

        if not module:
            return jsonify({'error': 'Module not found'}), 404

        # ✅ FORCE SAFE LIST
        completed = list(enrollment.completed_modules or [])

        if module_id not in completed:
            completed.append(module_id)

        # ✅ IMPORTANT: reassign NEW list (forces DB update)
        enrollment.completed_modules = completed

        # ✅ calculate progress
        total_modules = CourseModule.query.filter_by(course_id=course_id).count()

        enrollment.progress = (
            (len(completed) / total_modules) * 100
            if total_modules > 0 else 0
        )

        enrollment.last_accessed = datetime.now(timezone.utc)

        db.session.commit()

        return jsonify({
            'message': 'Module marked as completed',
            'progress': enrollment.progress,
            'completed_modules': completed
        }), 200

    except Exception as e:
        logger.error(f"Error in complete_module: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to update module completion'}), 500


# Teacher Routes

@courses_bp.route('/create', methods=['POST'])
@jwt_required_custom
def create_course(current_user):
    """Create a new course (teachers only)"""
    try:
        # Check if user is a teacher
        if current_user.role != 'Educator' and current_user.role != 'Admin':
            return jsonify({'error': 'Only teachers can create courses'}), 403
        
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['title', 'description']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Create course
        course = Course(
            title=data['title'],
            description=data['description'],
            instructor_id=current_user.id,
            category=data.get('category'),
            level=data.get('level', 'Beginner'),
            duration=data.get('duration', 0),
            price=data.get('price', 0.0),
            thumbnail=data.get('thumbnail'),
            is_published=data.get('is_published', False)
        )
        
        db.session.add(course)
        db.session.commit()
        
        logger.info(f"Course created: {course.id} by user {current_user.id}")
        
        return jsonify({
            'message': 'Course created successfully',
            'course': course.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error in create_course: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to create course'}), 500


@courses_bp.route('/<int:course_id>/modules', methods=['POST'])
@jwt_required_custom
def add_module(current_user, course_id):
    """Add a module to a course (instructor only)"""
    try:
        course = Course.query.get(course_id)
        
        if not course:
            return jsonify({'error': 'Course not found'}), 404
        
        if course.instructor_id != current_user.id:
            return jsonify({'error': 'Only the course instructor can add modules'}), 403
        
        data = request.get_json()
        
        if 'title' not in data:
            return jsonify({'error': 'Module title is required'}), 400
        
        # Get next order number
        max_order = db.session.query(db.func.max(CourseModule.order)).filter_by(
            course_id=course_id
        ).scalar() or 0
        
        module = CourseModule(
            course_id=course_id,
            title=data['title'],
            description=data.get('description'),
            content=data.get('content'),
            order=max_order + 1,
            video_url=data.get('video_url'),
            duration=data.get('duration', 0),
            resources=data.get('resources', [])
        )
        
        db.session.add(module)
        db.session.commit()
        
        return jsonify({
            'message': 'Module added successfully',
            'module': module.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"Error in add_module: {str(e)}")
        db.session.rollback()
        return jsonify({'error': 'Failed to add module'}), 500


@courses_bp.route('/teaching', methods=['GET'])
@jwt_required_custom
def get_teaching_courses(current_user):
    """Get all courses taught by the current user"""
    try:
        if current_user.role not in ['teacher', 'admin']:
            return jsonify({'error': 'Access denied'}), 403
        
        courses = Course.query.filter_by(instructor_id=current_user.id).all()
        
        return jsonify({
            'courses': [course.to_dict() for course in courses],
            'total': len(courses)
        }), 200
        
    except Exception as e:
        logger.error(f"Error in get_teaching_courses: {str(e)}")
        return jsonify({'error': 'Failed to fetch teaching courses'}), 500