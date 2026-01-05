from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from flask_restx import Namespace, Resource, fields, marshal_with
from app.services.session_service import SessionService
from app.services.message_service import MessageService
from app.services.rag_service import rag_service
from app.services.note_service import NoteService
from app.models.note import Note

# Blueprint for HTML routes
bp = Blueprint('chatbot', __name__)

# Flask-RESTX Namespace for API documentation
api = Namespace('chat', description='Chat session and message management API')

# Request/Response Models
session_model = api.model('ChatSession', {
    'id': fields.Integer(required=True, description='Session ID'),
    'user_id': fields.Integer(required=True, description='User ID'),
    'created_at': fields.String(required=True, description='Creation timestamp (ISO format)'),
    'updated_at': fields.String(required=True, description='Last update timestamp (ISO format)')
})

message_model = api.model('ChatMessage', {
    'id': fields.Integer(required=True, description='Message ID'),
    'session_id': fields.Integer(required=True, description='Session ID'),
    'role': fields.String(required=True, description='Message role (user or assistant)', enum=['user', 'assistant']),
    'content': fields.String(required=True, description='Message content'),
    'retrieved_notes': fields.Raw(description='Retrieved notes (JSON array)'),
    'created_at': fields.String(required=True, description='Creation timestamp (ISO format)')
})

session_with_messages_model = api.model('SessionWithMessages', {
    'session': fields.Nested(session_model, description='Session information'),
    'messages': fields.List(fields.Nested(message_model), description='List of messages in the session')
})

message_response_model = api.model('MessageResponse', {
    'user_message': fields.Nested(message_model, description='User message'),
    'assistant_message': fields.Nested(message_model, description='Assistant response message')
})

error_model = api.model('Error', {
    'error': fields.String(required=True, description='Error message')
})

send_message_model = api.model('SendMessage', {
    'message': fields.String(required=True, description='User message content', example='What notes do I have about Python?')
})

# API Resources
@api.route('/sessions')
class SessionList(Resource):
    @api.doc('create_session', security='cookieAuth')
    @api.marshal_with(session_model, code=201, description='Session created successfully')
    @api.response(401, 'Unauthorized - User not logged in')
    @login_required
    def post(self):
        """
        Create a new chat session
        
        Creates a new chat session for the authenticated user.
        Returns the created session with its ID and timestamps.
        """
        session = SessionService.create_session(current_user.id)
        return session.to_dict(), 201

    @api.doc('list_sessions', security='cookieAuth')
    @api.marshal_list_with(session_model, description='List of user sessions')
    @api.response(401, 'Unauthorized - User not logged in')
    @login_required
    def get(self):
        """
        Get all chat sessions for the current user
        
        Returns a list of all chat sessions belonging to the authenticated user,
        ordered by most recent first.
        """
        sessions = SessionService.get_user_sessions(current_user.id)
        return [s.to_dict() for s in sessions]


@api.route('/sessions/<int:session_id>')
@api.param('session_id', 'The session identifier')
class Session(Resource):
    @api.doc('get_session', security='cookieAuth')
    @api.marshal_with(session_with_messages_model, description='Session with all messages')
    @api.response(404, 'Session not found', error_model)
    @api.response(401, 'Unauthorized - User not logged in')
    @login_required
    def get(self, session_id):
        """
        Get a specific session with all messages
        
        Retrieves a chat session and all its associated messages.
        Only sessions belonging to the authenticated user can be accessed.
        """
        session = SessionService.get_session_with_messages(session_id, current_user.id)
        
        if not session:
            api.abort(404, 'Session not found')
        
        return {
            'session': session.to_dict(),
            'messages': [m.to_dict() for m in session.messages]
        }

    @api.doc('delete_session', security='cookieAuth')
    @api.response(204, 'Session deleted successfully')
    @api.response(404, 'Session not found', error_model)
    @api.response(401, 'Unauthorized - User not logged in')
    @login_required
    def delete(self, session_id):
        """
        Delete a chat session
        
        Permanently deletes a chat session and all its associated messages.
        Only sessions belonging to the authenticated user can be deleted.
        """
        success = SessionService.delete_session(session_id, current_user.id)
        
        if not success:
            api.abort(404, 'Session not found')
        
        return '', 204


@api.route('/sessions/<int:session_id>/messages')
@api.param('session_id', 'The session identifier')
class SessionMessages(Resource):
    @api.doc('send_message', security='cookieAuth')
    @api.expect(send_message_model, validate=True)
    @api.marshal_with(message_response_model, code=200, description='Message sent and response received')
    @api.response(400, 'Bad request - Message cannot be empty', error_model)
    @api.response(404, 'Session not found', error_model)
    @api.response(500, 'Failed to generate response', error_model)
    @api.response(401, 'Unauthorized - User not logged in')
    @login_required
    def post(self, session_id):
        """
        Send a message and get RAG response
        
        Sends a user message to the chatbot and receives an AI-generated response
        based on the user's notes using RAG (Retrieval Augmented Generation).
        
        The message is saved to the session, and the assistant's response
        includes retrieved notes that were used to generate the answer.
        """
        # Validate session ownership
        if not SessionService.validate_session_ownership(session_id, current_user.id):
            api.abort(404, 'Session not found')
        
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            api.abort(400, 'Message cannot be empty')
        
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
            api.abort(500, 'Failed to generate response')
        
        # Save assistant response
        assistant_msg = MessageService.create_message(
            session_id=session_id,
            role='assistant',
            content=result['answer'] or "I couldn't find relevant information in your notes.",
            retrieved_notes=result['retrieved_notes']
        )
        
        return {
            'user_message': user_msg.to_dict(),
            'assistant_message': assistant_msg.to_dict()
        }


@api.route('/messages/<int:message_id>')
@api.param('message_id', 'The message identifier')
class Message(Resource):
    @api.doc('delete_message', security='cookieAuth')
    @api.response(204, 'Message deleted successfully')
    @api.response(404, 'Message not found', error_model)
    @api.response(403, 'Unauthorized - Message does not belong to user', error_model)
    @api.response(401, 'Unauthorized - User not logged in')
    @login_required
    def delete(self, message_id):
        """
        Delete a specific message
        
        Permanently deletes a chat message from a session.
        Only messages from sessions belonging to the authenticated user can be deleted.
        """
        message = MessageService.get_message(message_id)
        
        if not message:
            api.abort(404, 'Message not found')
        
        # Verify session ownership
        if not SessionService.validate_session_ownership(message.session_id, current_user.id):
            api.abort(403, 'Unauthorized')
        
        MessageService.delete_message(message_id)
        return '', 204


# HTML Routes (kept separate from API)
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
