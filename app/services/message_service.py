from app.models.chat_message import ChatMessage
from app import db
from datetime import datetime
from app.services.session_service import SessionService

class MessageService:
    """Service for managing chat messages"""
    
    @staticmethod
    def create_message(session_id, role, content, retrieved_notes=None):
        """Create a new message in a session"""
        message = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            retrieved_notes=retrieved_notes
        )
        db.session.add(message)
        db.session.commit()
        
        # Update parent session timestamp
        SessionService.update_session_timestamp(session_id)
        
        return message
    
    @staticmethod
    def get_session_messages(session_id, limit=None):
        """Get all messages for a session"""
        query = ChatMessage.query.filter_by(
            session_id=session_id
        ).order_by(ChatMessage.created_at.asc())
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    @staticmethod
    def get_recent_messages(session_id, limit=10):
        """Get the most recent messages from a session"""
        return ChatMessage.query.filter_by(
            session_id=session_id
        ).order_by(
            ChatMessage.created_at.desc()
        ).limit(limit).all()[::-1]  # Reverse to get chronological order
    
    @staticmethod
    def get_conversation_history(session_id, limit=10):
        """
        Get conversation history formatted for RAG context
        Returns list of dicts with role and content
        """
        messages = MessageService.get_recent_messages(session_id, limit)
        return [
            {
                'role': msg.role,
                'content': msg.content
            }
            for msg in messages
        ]
    
    @staticmethod
    def get_message(message_id):
        """Get a specific message by ID"""
        return ChatMessage.query.get(message_id)
    
    @staticmethod
    def delete_message(message_id):
        """Delete a specific message"""
        message = ChatMessage.query.get(message_id)
        if message:
            session_id = message.session_id
            db.session.delete(message)
            db.session.commit()
            
            # Update session timestamp
            SessionService.update_session_timestamp(session_id)
            return True
        return False
    
    @staticmethod
    def get_messages_with_retrieved_notes(session_id):
        """Get messages that have retrieved notes (assistant responses with sources)"""
        return ChatMessage.query.filter(
            ChatMessage.session_id == session_id,
            ChatMessage.retrieved_notes.isnot(None)
        ).order_by(ChatMessage.created_at.asc()).all()
    
    @staticmethod
    def search_messages(session_id, search_term):
        """Search messages in a session by content"""
        return ChatMessage.query.filter(
            ChatMessage.session_id == session_id,
            ChatMessage.content.contains(search_term)
        ).order_by(ChatMessage.created_at.asc()).all()
