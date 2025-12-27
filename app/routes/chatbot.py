from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app.services.chatbot_service import chatbot_service

bp = Blueprint('chatbot', __name__)


@bp.route('/api/chatbot/chat', methods=['POST'], endpoint='chat')
@login_required
def chat():
    """
    Chatbot API endpoint
    Accepts POST requests with JSON body containing 'message' and optional 'history'
    
    Example curl:
    curl -X POST http://localhost:5000/api/chatbot/chat \
      -H "Content-Type: application/json" \
      -H "Cookie: session=your_session_cookie" \
      -d '{"message": "What notes do I have about Python?"}'
    """
    try:
        data = request.get_json()
        
        if not data or 'message' not in data:
            return jsonify({
                'error': 'Missing "message" field in request body'
            }), 400
        
        user_query = data['message'].strip()
        conversation_history = data.get('history', [])
        
        if not user_query:
            return jsonify({
                'error': 'Message cannot be empty'
            }), 400
        
        # Generate response using RAG
        result = chatbot_service.generate_response(
            user_query=user_query,
            user_id=current_user.id,
            conversation_history=conversation_history
        )
        
        return jsonify({
            'response': result['response'],
            'sources': result['sources'],
            'error': result['error']
        }), 200 if not result['error'] else 500
        
    except Exception as e:
        return jsonify({
            'error': f'Internal server error: {str(e)}'
        }), 500


@bp.route('/api/chatbot/health', methods=['GET'], endpoint='health')
def health_check():
    """
    Health check endpoint to verify chatbot service is available
    """
    return jsonify({
        'status': 'ok',
        'model': chatbot_service.model_name,
        'provider': 'ollama' if not chatbot_service.use_huggingface and not chatbot_service.use_deepseek else ('huggingface' if chatbot_service.use_huggingface else 'deepseek')
    }), 200



