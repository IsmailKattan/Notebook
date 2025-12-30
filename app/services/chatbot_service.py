import os
from google import genai
from app.services.opensearch_service import opensearch_service
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app import db
from datetime import datetime

class ChatbotService:
    
    def __init__(self):
        # Configure Gemini API using new API format
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        self.client = genai.Client(api_key=api_key)
        model_name = os.getenv('GEMINI_MODEL', 'gemini-2.0-flash-exp')
        self.model_name = model_name
    
    def get_or_create_session(self, user_id):
        """Get the most recent active session or create a new one"""
        session = ChatSession.query.filter_by(user_id=user_id)\
            .order_by(ChatSession.updated_at.desc())\
            .first()
        
        if not session:
            session = ChatSession(user_id=user_id)
            db.session.add(session)
            db.session.commit()
        
        return session
    
    def get_chat_history(self, session_id, limit=20):
        """Retrieve chat history for a session"""
        messages = ChatMessage.query.filter_by(session_id=session_id)\
            .order_by(ChatMessage.created_at.asc())\
            .limit(limit)\
            .all()
        
        return [msg.to_dict() for msg in messages]
    
    def search_relevant_notes(self, query, user_id, size=5):
        """Use hybrid search to find relevant notes"""
        results = opensearch_service.hybrid_search(query, user_id, size=size)
        return results
    
    def format_notes_context(self, notes):
        """Format retrieved notes as context for the AI"""
        if not notes:
            return "No relevant notes found."
        
        context = "Relevant notes from your collection:\n\n"
        for i, note in enumerate(notes, 1):
            context += f"Note {i}:\n"
            context += f"Title: {note.get('title', 'N/A')}\n"
            context += f"Content: {note.get('content', 'N/A')[:500]}\n"  # Limit content length
            if note.get('category'):
                context += f"Category: {note.get('category')}\n"
            if note.get('tags'):
                context += f"Tags: {note.get('tags')}\n"
            context += "\n---\n\n"
        
        return context
    
    def chat(self, user_id, question, session_id=None, create_new_session=False):
        """
        Main chat function that:
        1. Retrieves relevant notes using hybrid search
        2. Formats context
        3. Gets chat history
        4. Calls Gemini API
        5. Saves messages to database
        
        Args:
            user_id: User ID
            question: User's question
            session_id: Optional session ID to continue existing session
            create_new_session: If True, create a new session regardless of session_id
        """
        try:
            # Get or create session
            if create_new_session:
                # Explicitly create a new session
                session = self.create_new_session(user_id)
            elif session_id:
                # Try to use existing session
                session = ChatSession.query.get(session_id)
                if not session or session.user_id != user_id:
                    # Invalid session, create a new one
                    session = self.create_new_session(user_id)
            else:
                # No session_id provided, get or create most recent session
                session = self.get_or_create_session(user_id)
            
            # Search for relevant notes
            relevant_notes = self.search_relevant_notes(question, user_id, size=5)
            
            # Format notes as context
            notes_context = self.format_notes_context(relevant_notes)
            
            # Get chat history
            history = self.get_chat_history(session.id, limit=10)
            
            # Build system prompt
            system_prompt = """You are a helpful AI assistant that helps users find and discuss information from their personal notes. 
When answering questions, refer to the relevant notes provided in the context. 
If the context doesn't contain relevant information, let the user know politely.
Always be concise and helpful. Format your responses in a clear, readable way."""
            
            # Build the message with context
            context_message = f"{system_prompt}\n\n{notes_context}\n\n"
            print(f"Context message: {context_message}")
            
            # Use Gemini Chat API for conversation management
            try:
                # Create chat instance (no name parameter in new API)
                chat = self.client.chats.create(model=self.model_name)
                
                # Build the message with context
                if not history:
                    # Send context and question together for new conversations
                    full_message = f"{context_message}User question: {question}"
                else:
                    # For existing conversations, include context and recent history
                    history_context = ""
                    for msg in history[-4:]:  # Last 2 exchanges (4 messages)
                        role_prefix = "User" if msg['role'] == 'user' else "Assistant"
                        history_context += f"{role_prefix}: {msg['content']}\n\n"
                    full_message = f"{context_message}{history_context}User: {question}"
                
                # Use send_message_stream() to get streaming response
                response_stream = chat.send_message_stream(full_message)
                print(f"Response stream: {response_stream}")
                
                # Get the response text from stream
                # send_message_stream() returns a stream, we need to collect all chunks
                assistant_response = ""
                chunk_count = 0
                try:
                    # Iterate through the stream and collect text from each chunk
                    for chunk in response_stream:
                        chunk_count += 1
                        # Debug: print chunk structure
                        if chunk_count == 1:
                            print(f"First chunk type: {type(chunk)}, attributes: {dir(chunk)}")
                        
                        # Try different ways to extract text
                        if hasattr(chunk, 'text') and chunk.text:
                            assistant_response += chunk.text
                        elif hasattr(chunk, 'content') and chunk.content:
                            assistant_response += chunk.content
                        elif hasattr(chunk, 'parts') and chunk.parts:
                            for part in chunk.parts:
                                if hasattr(part, 'text') and part.text:
                                    assistant_response += part.text
                                elif hasattr(part, 'content') and part.content:
                                    assistant_response += part.content
                        elif isinstance(chunk, str):
                            assistant_response += chunk
                        else:
                            # Try to convert to string
                            chunk_str = str(chunk)
                            if chunk_str and chunk_str != "None":
                                assistant_response += chunk_str
                    
                    print(f"Collected {chunk_count} chunks, response length: {len(assistant_response)}")
                    
                except Exception as stream_error:
                    print(f"Error reading stream: {stream_error}")
                    import traceback
                    traceback.print_exc()
                    # Try alternative access methods
                    if hasattr(response_stream, 'text'):
                        assistant_response = response_stream.text
                    elif hasattr(response_stream, 'content'):
                        assistant_response = response_stream.content
                    else:
                        assistant_response = str(response_stream)
                
                # Ensure we have a response - if empty, try non-streaming method
                if not assistant_response or assistant_response.strip() == "":
                    print(f"Warning: Empty response after processing {chunk_count} chunks, trying non-streaming method")
                    try:
                        # Try non-streaming send_message() as fallback
                        response = chat.send_message(full_message)
                        if hasattr(response, 'text'):
                            assistant_response = response.text
                        elif hasattr(response, 'content'):
                            assistant_response = response.content
                        elif hasattr(response, 'parts') and response.parts:
                            for part in response.parts:
                                if hasattr(part, 'text'):
                                    assistant_response += part.text
                        else:
                            assistant_response = str(response)
                    except Exception as non_stream_error:
                        print(f"Non-streaming method also failed: {non_stream_error}")
                        assistant_response = "I apologize, but I didn't receive a valid response. Please try again."
                
            except Exception as e:
                # Fallback: use models.generate_content for simple prompt-based approach
                print(f"Gemini chat API error, using fallback: {e}")
                try:
                    # Build prompt with context and history
                    prompt_parts = [f"{system_prompt}\n\n{notes_context}\n\n"]
                    
                    # Add recent history (last few exchanges)
                    for msg in history[-6:]:  # Last 3 exchanges (6 messages)
                        role = "user" if msg['role'] == 'user' else "assistant"
                        prompt_parts.append(f"{role}: {msg['content']}")
                    
                    # Add current question
                    prompt_parts.append(f"user: {question}")
                    
                    # Join prompt
                    full_prompt = "\n".join(prompt_parts)
                    
                    # Use models.generate_content as fallback
                    response_stream = self.client.models.generate_content(
                        model=self.model_name,
                        contents=full_prompt
                    )
                    
                    # Collect response from stream
                    assistant_response = ""
                    for chunk in response_stream:
                        if hasattr(chunk, 'text'):
                            assistant_response += chunk.text
                        elif hasattr(chunk, 'parts') and chunk.parts:
                            for part in chunk.parts:
                                if hasattr(part, 'text'):
                                    assistant_response += part.text
                    
                    # If we got nothing, try alternative access
                    if not assistant_response:
                        if hasattr(response_stream, 'text'):
                            assistant_response = response_stream.text
                        elif hasattr(response_stream, 'parts') and response_stream.parts:
                            assistant_response = response_stream.parts[0].text if hasattr(response_stream.parts[0], 'text') else str(response_stream)
                        else:
                            assistant_response = str(response_stream)
                            
                except Exception as e2:
                    # Handle API errors
                    print(f"Gemini API error: {e2}")
                    import traceback
                    traceback.print_exc()
                    assistant_response = f"I apologize, but I encountered an error while processing your request. Please try again. Error: {str(e2)}"
            
            # Save user message
            user_message = ChatMessage(
                session_id=session.id,
                role='user',
                content=question,
                retrieved_notes=[note.get('note_id') for note in relevant_notes] if relevant_notes else None
            )
            db.session.add(user_message)
            
            # Save assistant message
            assistant_message = ChatMessage(
                session_id=session.id,
                role='assistant',
                content=assistant_response,
                retrieved_notes=[note.get('note_id') for note in relevant_notes] if relevant_notes else None
            )
            db.session.add(assistant_message)
            
            # Update session timestamp
            session.updated_at = datetime.utcnow()
            
            db.session.commit()
            
            # Format response with sources
            return {
                'response': assistant_response,
                'sources': relevant_notes,
                'session_id': session.id,
                'context_notes_count': len(relevant_notes)
            }
            
        except Exception as e:
            db.session.rollback()
            print(f"Chat error: {e}")
            import traceback
            traceback.print_exc()
            raise Exception(f"Error generating response: {str(e)}")
    
    def get_session_history(self, user_id, session_id=None):
        """Get full chat history for a session"""
        if session_id:
            session = ChatSession.query.get(session_id)
            if session and session.user_id == user_id:
                return self.get_chat_history(session_id)
        
        # Get most recent session
        session = self.get_or_create_session(user_id)
        return self.get_chat_history(session.id)
    
    def get_user_sessions(self, user_id):
        """Get all chat sessions for a user"""
        sessions = ChatSession.query.filter_by(user_id=user_id)\
            .order_by(ChatSession.updated_at.desc())\
            .all()
        
        return [session.to_dict() for session in sessions]

# Initialize service lazily to handle missing API key gracefully
chatbot_service = None

def get_chatbot_service():
    """Get or initialize chatbot service"""
    global chatbot_service
    if chatbot_service is None:
        try:
            chatbot_service = ChatbotService()
        except ValueError as e:
            print(f"Warning: Chatbot service not available: {e}")
            raise
    return chatbot_service

