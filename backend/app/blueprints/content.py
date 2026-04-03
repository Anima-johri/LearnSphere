from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from app.models import Content, UserActivity, db
from app.utils.decorators import jwt_required_custom
from app.services.local_ai import generate_local_summary, generate_local_flashcards
import os
import PyPDF2
from datetime import datetime
content_bp = Blueprint('content', __name__, url_prefix='/api/v1/content')


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def extract_text_from_pdf(filepath):
    """Extract text from PDF file"""
    try:
        with open(filepath, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ''
            for page in reader.pages:
                text += page.extract_text()
            return text
    except Exception as e:
        raise Exception(f"Failed to extract PDF text: {str(e)}")


@content_bp.route('/upload', methods=['POST'])
@jwt_required_custom
def upload_content(current_user):
    """FR4.1: Content Upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    title = request.form.get('title', '')
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'File type not allowed. Use .txt or .pdf'}), 400
    
    try:
        # Secure filename
        filename = secure_filename(file.filename)
        timestamp = str(int(datetime.utcnow().timestamp()))
        unique_filename = f"{current_user.id}_{timestamp}_{filename}"
        
        # Save file
        upload_folder = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_folder, exist_ok=True)
        filepath = os.path.join(upload_folder, unique_filename)
        file.save(filepath)
        
        # Extract text
        file_ext = filename.rsplit('.', 1)[1].lower()
        if file_ext == 'pdf':
            text = extract_text_from_pdf(filepath)
        else:  # txt
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
        
        # Create content record
        content = Content(
            user_id=current_user.id,
            title=title or filename,
            content_type=file_ext,
            file_path=filepath,
            original_text=text
        )
        db.session.add(content)
        
        # Log activity
        activity = UserActivity(
            user_id=current_user.id,
            activity_type='content_uploaded',
            description=f'Uploaded {title or filename}',
            activity_metadata={'content_type': file_ext}
        )
        db.session.add(activity)
        
        db.session.commit()
        
        return jsonify({
            'message': 'File uploaded successfully',
            'content_id': content.id,
            'title': content.title,
            'content_type': content.content_type
        }), 201
    
    except Exception as e:
        db.session.rollback()
        if os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': f'Upload failed: {str(e)}'}), 500

@content_bp.route('/my-content', methods=['GET'])
@jwt_required_custom
def get_my_content(current_user):
    from app.models import Content

    contents = Content.query.filter_by(user_id=current_user.id).all()

    return jsonify({
        "content": [
            {
                "id": c.id,
                "title": c.title
            }
            for c in contents
        ]
    }), 200

@content_bp.route('/<int:content_id>/summarize', methods=['POST'])
@jwt_required_custom
def summarize_content(current_user, content_id):
    """FR4.2: Content Summarization"""
    data = request.get_json() or {}
    length = data.get('length', 'medium')  # short, medium, detailed
    
    if length not in ['short', 'medium', 'detailed']:
        length = 'medium'
    
    try:
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first()
        
        if not content:
            return jsonify({'error': 'Content not found'}), 404
        
        if not content.original_text:
            return jsonify({'error': 'No text available to summarize'}), 400
        
        # Generate summary
        summary = generate_local_summary(content.original_text, length)
        
        # Save summary
        content.summary = summary
        content.summary_length = length
        db.session.commit()
        
        return jsonify({
            'content_id': content_id,
            'summary': summary,
            'length': length
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Summarization failed: {str(e)}'}), 500


@content_bp.route('/<int:content_id>/flashcards', methods=['POST'])
@jwt_required_custom
def generate_flashcards(current_user, content_id):
    """FR4.3: Flashcard Generation"""
    data = request.get_json() or {}
    num_cards = data.get('num_cards', 10)
    
    try:
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first()
        
        if not content:
            return jsonify({'error': 'Content not found'}), 404
        
        text = content.summary or content.original_text
        if not text:
            return jsonify({'error': 'No text available'}), 400
        
        # Generate flashcards
      # Generate flashcards locally
        flashcards = generate_local_flashcards(text, num_cards)
        
        # Save flashcards
        content.flashcards = flashcards
        db.session.commit()
        
        return jsonify({
            'content_id': content_id,
            'flashcards': flashcards,
            'count': len(flashcards)
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Flashcard generation failed: {str(e)}'}), 500


@content_bp.route('/library', methods=['GET'])
@jwt_required_custom
def get_library(current_user):
    """FR4.4: Content Storage - Get user's content library"""
    try:
        contents = Content.query.filter_by(
            user_id=current_user.id
        ).order_by(Content.created_at.desc()).all()
        
        return jsonify({
            'contents': [
                {
                    'id': c.id,
                    'title': c.title,
                    'content_type': c.content_type,
                    'has_summary': c.summary is not None,
                    'has_flashcards': c.flashcards is not None,
                    'flashcard_count': len(c.flashcards) if c.flashcards else 0,
                    'created_at': c.created_at.isoformat()
                }
                for c in contents
            ]
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch library: {str(e)}'}), 500


@content_bp.route('/<int:content_id>', methods=['GET'])
@jwt_required_custom
def get_content(current_user, content_id):
    """Get specific content details"""
    try:
        content = Content.query.filter_by(
            id=content_id,
            user_id=current_user.id
        ).first()
        
        if not content:
            return jsonify({'error': 'Content not found'}), 404
        
        return jsonify({
            'id': content.id,
            'title': content.title,
            'content_type': content.content_type,
            'original_text': content.original_text,
            'summary': content.summary,
            'summary_length': content.summary_length,
            'flashcards': content.flashcards,
            'created_at': content.created_at.isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({'error': f'Failed to fetch content: {str(e)}'}), 500