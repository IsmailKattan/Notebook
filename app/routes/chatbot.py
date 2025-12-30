from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from app.services.chatbot_service import get_chatbot_service
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app import db

bp = Blueprint('chatbot', __name__)

@bp.route('/api/chatbot/chat', methods=['POST'])
@login_required
def chat():
    """Main chat endpoint"""
    try:
        chatbot_service = get_chatbot_service()
        
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({'error': 'Question is required'}), 400
        
        session_id = data.get('session_id')
        create_new_session = data.get('create_new_session', False)
        
        # Call chatbot service
        result = chatbot_service.chat(
            user_id=current_user.id,
            question=question,
            session_id=session_id,
            create_new_session=create_new_session
        )
        
        return jsonify(result), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/chatbot/history', methods=['GET'])
@login_required
def get_history():
    """Get chat history for current session"""
    try:
        chatbot_service = get_chatbot_service()
        
        session_id = request.args.get('session_id', type=int)
        history = chatbot_service.get_session_history(
            user_id=current_user.id,
            session_id=session_id
        )
        
        # Get the session ID from the history or create/get one
        from app.models.chat_session import ChatSession
        if session_id:
            session = ChatSession.query.get(session_id)
        else:
            session = chatbot_service.get_or_create_session(current_user.id)
        
        return jsonify({
            'history': history,
            'session_id': session.id if session else None
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/chatbot/sessions', methods=['GET'])
@login_required
def get_sessions():
    """Get all chat sessions for the user"""
    try:
        chatbot_service = get_chatbot_service()
        
        sessions = chatbot_service.get_user_sessions(current_user.id)
        return jsonify({'sessions': sessions}), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/chatbot/sessions/new', methods=['POST'])
@login_required
def create_new_session():
    """Create a new chat session"""
    try:
        chatbot_service = get_chatbot_service()
        
        session = chatbot_service.create_new_session(current_user.id)
        return jsonify({'session_id': session.id}), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/chatbot/sources', methods=['GET'])
@login_required
def get_sources():
    """Get sources/notes referenced in chat"""
    try:
        note_ids = request.args.get('note_ids', '').split(',')
        note_ids = [int(nid) for nid in note_ids if nid.strip().isdigit()]
        
        if not note_ids:
            return render_template('chatbot_sources.html', sources=[])
        
        # Get notes from database
        from app.models.note import Note
        notes = Note.query.filter(
            Note.id.in_(note_ids),
            Note.user_id == current_user.id,
            Note.is_deleted == False
        ).all()
        
        notes_data = [{
            'id': note.id,
            'title': note.title,
            'content': note.content,
            'category_name': note.category_name,
            'tags': note.tags,
            'color': note.color,
            'created_at': note.created_at,
            'is_favorite': note.is_favorite
        } for note in notes]
        
        return render_template('chatbot_sources.html', notes=notes_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/api/chatbot/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({'status': 'ok'}), 200

