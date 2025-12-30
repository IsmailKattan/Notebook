from app.models.chat_session import ChatSession
from app import db
from datetime import datetime
from sqlalchemy.orm import joinedload

class SessionService:
    """Service for managing chat sessions"""
    
    @staticmethod
    def create_session(user_id):
        """Create a new chat session for a user"""
        session = ChatSession(user_id=user_id)
        db.session.add(session)
        db.session.commit()
        return session
    
    @staticmethod
    def get_session(session_id, user_id):
        """Get a specific session, ensuring it belongs to the user"""
        return ChatSession.query.filter_by(
            id=session_id,
            user_id=user_id
        ).first()
    
    @staticmethod
    def get_session_with_messages(session_id, user_id):
        """Get a session with all its messages loaded"""
        return ChatSession.query.filter_by(
            id=session_id,
            user_id=user_id
        ).options(joinedload(ChatSession.messages)).first()
    
    @staticmethod
    def get_user_sessions(user_id, limit=50):
        """Get all sessions for a user, ordered by most recent"""
        return ChatSession.query.filter_by(
            user_id=user_id
        ).order_by(
            ChatSession.updated_at.desc()
        ).limit(limit).all()
    
    @staticmethod
    def update_session_timestamp(session_id):
        """Update the session's updated_at timestamp"""
        session = ChatSession.query.get(session_id)
        if session:
            session.updated_at = datetime.utcnow()
            db.session.commit()
        return session
    
    @staticmethod
    def delete_session(session_id, user_id):
        """Delete a session (cascades to messages)"""
        session = ChatSession.query.filter_by(
            id=session_id,
            user_id=user_id
        ).first()
        
        if session:
            db.session.delete(session)
            db.session.commit()
            return True
        return False
    
    @staticmethod
    def get_session_message_count(session_id):
        """Get the number of messages in a session"""
        from models import ChatMessage
        return ChatMessage.query.filter_by(session_id=session_id).count()
    
    @staticmethod
    def validate_session_ownership(session_id, user_id):
        """Check if a session belongs to a user"""
        session = ChatSession.query.filter_by(
            id=session_id,
            user_id=user_id
        ).first()
        return session is not None