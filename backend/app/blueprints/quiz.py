from flask import Blueprint, request, jsonify
from app.models import Quiz, QuizResult, Content, UserActivity, db
from app.utils.decorators import jwt_required_custom
from app.services.ai_gateway import ai_gateway
from datetime import datetime
from app.services.local_ai import generate_local_quiz
quiz_bp = Blueprint('quiz', __name__, url_prefix='/api/v1/quiz')


@quiz_bp.route('/generate', methods=['POST'])
@jwt_required_custom
def generate_quiz(current_user):
    """
    FR3.1: Quiz Generation
    FR3.2: Multiple Question Types
    """
    data = request.get_json()
    
    if not data or 'topic' not in data:
        return jsonify({'error': 'Topic required'}), 400
    
    topic = data['topic']
    content_id = data.get('content_id')
    difficulty = data.get('difficulty', 'medium')
    num_questions = data.get('num_questions', 10)
    
    # Validate difficulty
    if difficulty not in ['easy', 'medium', 'hard']:
        difficulty = 'medium'
    
    # Validate number of questions
    if not isinstance(num_questions, int) or num_questions < 1 or num_questions > 20:
        num_questions = 10
    
    try:
        content_text = None
        
        # If content_id provided, get content for context
        if content_id:
            content = Content.query.filter_by(
                id=content_id,
                user_id=current_user.id
            ).first()
            
            if content:
                content_text = content.original_text or content.summary
        
        # Generate questions using AI
        questions = generate_local_quiz(
            topic=topic,
            text=content_text,
            difficulty=difficulty,
            num_questions=num_questions
        )
        
        # Create quiz record
        quiz = Quiz(
            topic=topic,
            content_id=content_id,
            questions=questions
        )
        db.session.add(quiz)
        db.session.commit()
        
        # Return questions without correct answers
        safe_questions = []
        for idx, q in enumerate(questions):
            safe_q = {
                'id': idx,
                'question': q.get('question', 'Question text missing'),
                'type': q.get('type', 'multiple_choice'),
                'options': q.get('options', []),
                'difficulty': q.get('difficulty', difficulty)
            }
            safe_questions.append(safe_q)
        
        return jsonify({
            'quiz_id': quiz.id,
            'topic': topic,
            'questions': safe_questions,
            'total_questions': len(safe_questions)
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to generate quiz: {str(e)}'}), 500


@quiz_bp.route('/submit', methods=['POST'])
@jwt_required_custom
def submit_quiz(current_user):
    """
    FR3.3: Adaptive Difficulty (tracks performance)
    FR3.4: Immediate Feedback
    FR3.5: Quiz Review
    
    Implements the sequence diagram flow
    """
    data = request.get_json()
    
    required = ['quiz_id', 'answers']
    for field in required:
        if field not in data:
            return jsonify({'error': f'Missing field: {field}'}), 400
    
    quiz_id = data['quiz_id']
    user_answers = data['answers']  # List of {question_id, answer}
    
    try:
        # Fetch quiz
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            return jsonify({'error': 'Quiz not found'}), 404
        
        # Grade answers and prepare feedback
        results = []
        correct_count = 0
        difficulty_progression = []
        current_difficulty = 'medium'
        
        for idx, user_ans in enumerate(user_answers):
            question_id = user_ans.get('question_id')
            answer = user_ans.get('answer', '').strip()
            
            if question_id >= len(quiz.questions):
                continue
            
            question = quiz.questions[question_id]
            correct_answer = question['correct_answer']
            
            # Check if correct
            is_correct = False
            if question['type'] == 'short_answer':
                # Case-insensitive comparison for short answer
                is_correct = answer.lower() == correct_answer.lower()
            else:
                is_correct = answer == correct_answer
            
            if is_correct:
                correct_count += 1
            
            # Calculate running score for adaptive difficulty
            running_score = (correct_count / (idx + 1)) * 100
            new_difficulty = ai_gateway.adjust_quiz_difficulty(
                running_score,
                current_difficulty
            )
            
            if new_difficulty != current_difficulty:
                difficulty_progression.append({
                    'question': idx,
                    'old': current_difficulty,
                    'new': new_difficulty,
                    'score': running_score
                })
                current_difficulty = new_difficulty
            
            # Prepare result for this question
            result = {
                'question_id': question_id,
                'question': question['question'],
                'type': question['type'],
                'user_answer': answer,
                'correct_answer': correct_answer,
                'is_correct': is_correct,
                'explanation': question.get('explanation', ''),
                'difficulty': question.get('difficulty', 'medium')
            }
            
            if question['type'] != 'short_answer':
                result['options'] = question.get('options', [])
            
            results.append(result)
        
        # Calculate final score
        total_questions = len(results)
        score = (correct_count / total_questions * 100) if total_questions > 0 else 0
        
        # Save result
        quiz_result = QuizResult(
            user_id=current_user.id,
            quiz_id=quiz_id,
            topic=quiz.topic,
            score=score,
            total_questions=total_questions,
            correct_answers=correct_count,
            answers=results,
            difficulty_progression=difficulty_progression
        )
        db.session.add(quiz_result)
        
        # Log activity
        activity = UserActivity(
            user_id=current_user.id,
            activity_type='quiz_completed',
            description=f'Completed quiz on {quiz.topic} with score {score:.1f}%',
            activity_metadata={
                'quiz_id': quiz_id,
                'score': score,
                'topic': quiz.topic
            }
        )
        db.session.add(activity)
        
        db.session.commit()
        
        return jsonify({
            'result_id': quiz_result.id,
            'score': score,
            'correct_answers': correct_count,
            'total_questions': total_questions,
            'results': results,
            'difficulty_progression': difficulty_progression,
            'completed_at': quiz_result.completed_at.isoformat()
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Failed to submit quiz: {str(e)}'}), 500


@quiz_bp.route('/results/<int:result_id>', methods=['GET'])
@jwt_required_custom
def get_quiz_result(current_user, result_id):
    """FR3.5: Quiz Review - Get detailed result"""
    try:
        result = QuizResult.query.filter_by(
            id=result_id,
            user_id=current_user.id
        ).first()
        
        if not result:
            return jsonify({'error': 'Result not found'}), 404
        
        return jsonify({
            'id': result.id,
            'topic': result.topic,
            'score': result.score,
            'correct_answers': result.correct_answers,
            'total_questions': result.total_questions,
            'answers': result.answers,
            'difficulty_progression': result.difficulty_progression,
            'completed_at': result.completed_at.isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch result: {str(e)}'}), 500


@quiz_bp.route('/results', methods=['GET'])
@jwt_required_custom
def get_all_results(current_user):
    """Get all quiz results for user"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        topic = request.args.get('topic', None)
        
        query = QuizResult.query.filter_by(user_id=current_user.id)
        
        if topic:
            query = query.filter_by(topic=topic)
        
        results = query.order_by(QuizResult.completed_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'results': [
                {
                    'id': r.id,
                    'topic': r.topic,
                    'score': r.score,
                    'correct_answers': r.correct_answers,
                    'total_questions': r.total_questions,
                    'completed_at': r.completed_at.isoformat()
                }
                for r in results.items
            ],
            'total': results.total,
            'page': page,
            'per_page': per_page,
            'pages': results.pages
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch results: {str(e)}'}), 500