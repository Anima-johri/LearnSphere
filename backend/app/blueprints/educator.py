from flask import Blueprint, request, jsonify
from app.models import Classroom, ClassroomStudent, Content, ContentAssignment, QuizResult, User, db
from app.utils.decorators import jwt_required_custom, role_required
import secrets
import string

educator_bp = Blueprint('educator', __name__, url_prefix='/api/v1/educator')


def generate_invite_code(length=8):
    """Generate unique classroom invite code"""
    chars = string.ascii_uppercase + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))


@educator_bp.route('/classrooms', methods=['POST'])
@role_required('Educator')
def create_classroom(current_user):
    """FR6.2: Classroom Management - Create"""
    data = request.get_json()
    
    if not data or 'name' not in data:
        return jsonify({'error': 'Classroom name required'}), 400
    
    name = data['name'].strip()
    description = data.get('description', '')
    
    try:
        # Generate unique invite code
        while True:
            invite_code = generate_invite_code()
            if not Classroom.query.filter_by(invite_code=invite_code).first():
                break
        
        classroom = Classroom(
            name=name,
            description=description,
            invite_code=invite_code,
            educator_id=current_user.id
        )
        db.session.add(classroom)
        db.session.commit()
        
        return jsonify({
            'message': 'Classroom created',
            'classroom': {
                'id': classroom.id,
                'name': classroom.name,
                'description': classroom.description,
                'invite_code': classroom.invite_code,
                'created_at': classroom.created_at.isoformat()
            }
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to create classroom: {str(e)}'}), 500


@educator_bp.route('/classrooms', methods=['GET'])
@role_required('Educator')
def get_classrooms(current_user):
    """FR6.2: Get all educator's classrooms"""
    try:
        classrooms = Classroom.query.filter_by(
            educator_id=current_user.id
        ).order_by(Classroom.created_at.desc()).all()
        
        return jsonify({
            'classrooms': [
                {
                    'id': c.id,
                    'name': c.name,
                    'description': c.description,
                    'invite_code': c.invite_code,
                    'student_count': c.students.count(),
                    'created_at': c.created_at.isoformat()
                }
                for c in classrooms
            ]
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch classrooms: {str(e)}'}), 500


@educator_bp.route('/classrooms/<int:classroom_id>/invite', methods=['POST'])
@role_required('Educator')
def invite_student(current_user, classroom_id):
    """FR6.3: Student Management - Invite via email"""
    data = request.get_json()
    
    if not data or 'email' not in data:
        return jsonify({'error': 'Student email required'}), 400
    
    email = data['email'].lower().strip()
    
    try:
        classroom = Classroom.query.filter_by(
            id=classroom_id,
            educator_id=current_user.id
        ).first()
        
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
        
        student = User.query.filter_by(email=email, role='Student').first()
        
        if not student:
            return jsonify({'error': 'Student not found'}), 404
        
        # Check if already member
        existing = ClassroomStudent.query.filter_by(
            classroom_id=classroom_id,
            student_id=student.id
        ).first()
        
        if existing:
            return jsonify({'error': 'Student already in classroom'}), 409
        
        membership = ClassroomStudent(
            classroom_id=classroom_id,
            student_id=student.id
        )
        db.session.add(membership)
        db.session.commit()
        
        return jsonify({
            'message': 'Student added to classroom',
            'student': {
                'id': student.id,
                'name': student.name,
                'email': student.email
            }
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to invite student: {str(e)}'}), 500


@educator_bp.route('/classrooms/<int:classroom_id>/students', methods=['GET'])
@role_required('Educator')
def get_classroom_students(current_user, classroom_id):
    """FR6.3: Get all students in classroom"""
    try:
        classroom = Classroom.query.filter_by(
            id=classroom_id,
            educator_id=current_user.id
        ).first()
        
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
        
        memberships = ClassroomStudent.query.filter_by(
            classroom_id=classroom_id
        ).all()
        
        return jsonify({
            'students': [
                {
                    'id': m.student.id,
                    'name': m.student.name,
                    'email': m.student.email,
                    'joined_at': m.joined_at.isoformat()
                }
                for m in memberships
            ]
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch students: {str(e)}'}), 500


@educator_bp.route('/classrooms/<int:classroom_id>/assign', methods=['POST'])
@role_required('Educator')
def assign_content(current_user, classroom_id):
    """FR6.4: Content Assignment"""
    data = request.get_json()
    
    if not data or 'content_id' not in data:
        return jsonify({'error': 'Content ID required'}), 400
    
    content_id = data['content_id']
    
    try:
        classroom = Classroom.query.filter_by(
            id=classroom_id,
            educator_id=current_user.id
        ).first()
        
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
        
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first()
        
        if not content:
            return jsonify({'error': 'Content not found'}), 404
        
        # Check if already assigned
        existing = ContentAssignment.query.filter_by(
            classroom_id=classroom_id,
            content_id=content_id
        ).first()
        
        if existing:
            return jsonify({'error': 'Content already assigned'}), 409
        
        assignment = ContentAssignment(
            classroom_id=classroom_id,
            content_id=content_id
        )
        db.session.add(assignment)
        db.session.commit()
        
        return jsonify({
            'message': 'Content assigned to classroom',
            'assignment_id': assignment.id
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to assign content: {str(e)}'}), 500


@educator_bp.route('/classrooms/<int:classroom_id>/analytics', methods=['GET'])
@role_required('Educator')
def get_classroom_analytics(current_user, classroom_id):
    """FR6.5: Aggregate Analytics"""
    try:
        classroom = Classroom.query.filter_by(
            id=classroom_id,
            educator_id=current_user.id
        ).first()
        
        if not classroom:
            return jsonify({'error': 'Classroom not found'}), 404
        
        # Get all student IDs
        student_ids = [m.student_id for m in classroom.students.all()]
        
        if not student_ids:
            return jsonify({
                'message': 'No students in classroom',
                'analytics': {}
            }), 200
        
        # Get all quiz results for classroom students
        results = QuizResult.query.filter(
            QuizResult.user_id.in_(student_ids)
        ).all()
        
        # Aggregate by topic
        topic_stats = {}
        for r in results:
            if r.topic not in topic_stats:
                topic_stats[r.topic] = {
                    'scores': [],
                    'student_count': set()
                }
            topic_stats[r.topic]['scores'].append(r.score)
            topic_stats[r.topic]['student_count'].add(r.user_id)
        
        aggregated = [
            {
                'topic': topic,
                'average_score': sum(data['scores']) / len(data['scores']),
                'total_attempts': len(data['scores']),
                'student_count': len(data['student_count']),
                'min_score': min(data['scores']),
                'max_score': max(data['scores'])
            }
            for topic, data in topic_stats.items()
        ]
        
        # Identify struggling areas (avg < 60%)
        struggling_topics = [
            t for t in aggregated if t['average_score'] < 60
        ]
        struggling_topics.sort(key=lambda x: x['average_score'])
        
        return jsonify({
            'classroom': {
                'id': classroom.id,
                'name': classroom.name,
                'student_count': len(student_ids)
            },
            'overall': {
                'total_quizzes': len(results),
                'average_score': sum(r.score for r in results) / len(results) if results else 0
            },
            'topic_analytics': aggregated,
            'struggling_topics': struggling_topics
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch analytics: {str(e)}'}), 500