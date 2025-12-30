from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from app.services.session_service import SessionService
from app.services.message_service import MessageService
from app.services.rag_service import rag_service
from app.services.note_service import NoteService
from app.models.note import Note

bp = Blueprint('chatbot', __name__)



@bp.route('/api/chat/sessions', methods=['POST'])
@login_required
def create_session():
    """Create a new chat session"""
    session = SessionService.create_session(current_user.id)
    return jsonify(session.to_dict()), 201

@bp.route('/api/chat/sessions', methods=['GET'])
@login_required
def get_sessions():
    """Get all chat sessions for the current user"""
    sessions = SessionService.get_user_sessions(current_user.id)
    return jsonify([s.to_dict() for s in sessions])

@bp.route('/api/chat/sessions/<int:session_id>', methods=['GET'])
@login_required
def get_session(session_id):
    """Get a specific session with all messages"""
    session = SessionService.get_session_with_messages(session_id, current_user.id)
    
    if not session:
        return jsonify({'error': 'Session not found'}), 404
    
    return jsonify({
        'session': session.to_dict(),
        'messages': [m.to_dict() for m in session.messages]
    })

@bp.route('/api/chat/sessions/<int:session_id>/messages', methods=['POST'])
@login_required
def send_message(session_id):
    """Send a message and get RAG response"""
    # Validate session ownership
    if not SessionService.validate_session_ownership(session_id, current_user.id):
        return jsonify({'error': 'Session not found'}), 404
    
    data = request.get_json()
    user_message = data.get('message', '').strip()
    
    if not user_message:
        return jsonify({'error': 'Message cannot be empty'}), 400
    
    # Save user message
    user_msg = MessageService.create_message(
        session_id=session_id,
        role='user',
        content=user_message
    )
    
    # Perform RAG search and generation
    result = rag_service.search_and_generate(
        query=user_message,
        user_id=current_user.id,
        session_id=session_id
    )
    
    if not result['success']:
        return jsonify({'error': 'Failed to generate response'}), 500
    
    # Save assistant response
    assistant_msg = MessageService.create_message(
        session_id=session_id,
        role='assistant',
        content=result['answer'] or "I couldn't find relevant information in your notes.",
        retrieved_notes=result['retrieved_notes']
    )
    
    return jsonify({
        'user_message': user_msg.to_dict(),
        'assistant_message': assistant_msg.to_dict()
    })

@bp.route('/api/chat/sessions/<int:session_id>', methods=['DELETE'])
@login_required
def delete_session(session_id):
    """Delete a chat session"""
    success = SessionService.delete_session(session_id, current_user.id)
    
    if not success:
        return jsonify({'error': 'Session not found'}), 404
    
    return '', 204

@bp.route('/api/chat/messages/<int:message_id>', methods=['DELETE'])
@login_required
def delete_message(message_id):
    """Delete a specific message"""
    message = MessageService.get_message(message_id)
    
    if not message:
        return jsonify({'error': 'Message not found'}), 404
    
    # Verify session ownership
    if not SessionService.validate_session_ownership(message.session_id, current_user.id):
        return jsonify({'error': 'Unauthorized'}), 403
    
    MessageService.delete_message(message_id)
    return '', 204

@bp.route('/api/chatbot/sources')
@login_required
def view_sources():
    """View source notes used in chatbot responses"""
    note_ids_str = request.args.get('note_ids', '')
    
    if not note_ids_str:
        return render_template('chatbot_sources.html', notes=[], error='No note IDs provided')
    
    try:
        note_ids = [int(id.strip()) for id in note_ids_str.split(',') if id.strip()]
        
        if not note_ids:
            return render_template('chatbot_sources.html', notes=[], error='Invalid note IDs')
        
        # Get notes that belong to the user
        notes = Note.query.filter(
            Note.id.in_(note_ids),
            Note.user_id == current_user.id,
            Note.is_deleted == False
        ).all()
        
        return render_template('chatbot_sources.html', notes=notes)
    except (ValueError, Exception) as e:
        return render_template('chatbot_sources.html', notes=[], error=f'Error loading notes: {str(e)}')