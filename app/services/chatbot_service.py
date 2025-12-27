import os
import requests
from typing import List, Dict, Optional
from app.services.opensearch_service import opensearch_service


class ChatbotService:
    """
    RAG (Retrieval Augmented Generation) Chatbot Service
    Uses OpenSearch for retrieval and Ollama (or other free LLM) for generation
    """
    
    def __init__(self):
        # Ollama configuration (default free model)
        self.ollama_base_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        self.model_name = os.getenv('CHATBOT_MODEL', 'llama3.1:8b')
        
        # Alternative: Hugging Face Inference API (free tier available)
        self.huggingface_api_key = os.getenv('HUGGINGFACE_API_KEY', None)
        self.use_huggingface = os.getenv('USE_HUGGINGFACE', 'false').lower() == 'true'
        
        # Alternative: DeepSeek API (free tier available)
        self.deepseek_api_key = os.getenv('DEEPSEEK_API_KEY', None)
        self.use_deepseek = os.getenv('USE_DEEPSEEK', 'false').lower() == 'true'
        
        # RAG configuration
        self.max_context_notes = int(os.getenv('MAX_CONTEXT_NOTES', '5'))
        self.max_context_length = int(os.getenv('MAX_CONTEXT_LENGTH', '2000'))
    
    def _retrieve_relevant_notes(self, query: str, user_id: int) -> List[Dict]:
        """
        Retrieve relevant notes from OpenSearch using hybrid search
        """
        try:
            results = opensearch_service.hybrid_search(
                query=query,
                user_id=user_id,
                size=self.max_context_notes
            )
            return results
        except Exception as e:
            print(f"Error retrieving notes: {e}")
            return []
    
    def _build_context(self, notes: List[Dict]) -> str:
        """
        Build context string from retrieved notes
        """
        context_parts = []
        total_length = 0
        
        for note in notes:
            note_text = f"Title: {note.get('title', '')}\nContent: {note.get('content', '')}\n"
            note_length = len(note_text)
            
            if total_length + note_length > self.max_context_length:
                break
            
            context_parts.append(note_text)
            total_length += note_length
        
        return "\n---\n".join(context_parts)
    
    def _build_prompt(self, user_query: str, context: str) -> str:
        """
        Build RAG prompt with context and user query
        """
        system_prompt = """You are a helpful assistant that answers questions based on the user's notes.
Use the provided context from the user's notes to answer their questions accurately.
If the context doesn't contain relevant information, say so politely.
Be concise and helpful."""
        
        prompt = f"""{system_prompt}

Context from user's notes:
{context}

User Question: {user_query}

Answer:"""
        
        return prompt
    
    def _call_ollama(self, prompt: str) -> Optional[str]:
        """
        Call Ollama API (free, local deployment)
        """
        try:
            url = f"{self.ollama_base_url}/api/generate"
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False
            }
            
            response = requests.post(url, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result.get('response', '')
        except requests.exceptions.RequestException as e:
            print(f"Error calling Ollama: {e}")
            return None
    
    def _call_huggingface(self, prompt: str) -> Optional[str]:
        """
        Call Hugging Face Inference API (free tier available)
        """
        if not self.huggingface_api_key:
            return None
        
        try:
            # Using a free model like mistralai/Mistral-7B-Instruct-v0.2
            model = os.getenv('HF_MODEL', 'mistralai/Mistral-7B-Instruct-v0.2')
            url = f"https://api-inference.huggingface.co/models/{model}"
            headers = {"Authorization": f"Bearer {self.huggingface_api_key}"}
            payload = {"inputs": prompt}
            
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            if isinstance(result, list) and len(result) > 0:
                return result[0].get('generated_text', '')
            return str(result)
        except requests.exceptions.RequestException as e:
            print(f"Error calling Hugging Face: {e}")
            return None
    
    def _call_deepseek(self, prompt: str) -> Optional[str]:
        """
        Call DeepSeek API (free tier available)
        """
        if not self.deepseek_api_key:
            return None
        
        try:
            url = "https://api.deepseek.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.deepseek_api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 1000
            }
            
            response = requests.post(url, headers=headers, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result['choices'][0]['message']['content']
        except requests.exceptions.RequestException as e:
            print(f"Error calling DeepSeek: {e}")
            return None
    
    def generate_response(self, user_query: str, user_id: int, conversation_history: Optional[List[Dict]] = None) -> Dict:
        """
        Generate chatbot response using RAG
        
        Args:
            user_query: User's question
            user_id: User ID for filtering notes
            conversation_history: Optional conversation history for context
        
        Returns:
            Dict with 'response', 'sources', and 'error' keys
        """
        try:
            # Step 1: Retrieve relevant notes
            relevant_notes = self._retrieve_relevant_notes(user_query, user_id)
            
            if not relevant_notes:
                return {
                    'response': "I couldn't find any relevant notes to answer your question. Please try rephrasing or check if you have notes on this topic.",
                    'sources': [],
                    'error': None
                }
            
            # Step 2: Build context from notes
            context = self._build_context(relevant_notes)
            
            # Step 3: Build prompt
            prompt = self._build_prompt(user_query, context)
            
            # Step 4: Generate response using selected model
            response_text = None
            
            if self.use_deepseek:
                response_text = self._call_deepseek(prompt)
            elif self.use_huggingface:
                response_text = self._call_huggingface(prompt)
            else:
                # Default to Ollama
                response_text = self._call_ollama(prompt)
            
            if not response_text:
                return {
                    'response': "Sorry, I'm having trouble generating a response. Please check your model configuration.",
                    'sources': [{'title': note.get('title'), 'note_id': note.get('note_id')} for note in relevant_notes],
                    'error': 'Model API call failed'
                }
            
            # Step 5: Prepare sources
            sources = [
                {
                    'title': note.get('title', 'Untitled'),
                    'note_id': note.get('note_id'),
                    'score': note.get('score', 0)
                }
                for note in relevant_notes
            ]
            
            return {
                'response': response_text.strip(),
                'sources': sources,
                'error': None
            }
            
        except Exception as e:
            print(f"Error generating chatbot response: {e}")
            import traceback
            traceback.print_exc()
            return {
                'response': "Sorry, an error occurred while processing your request.",
                'sources': [],
                'error': str(e)
            }


# Singleton instance
chatbot_service = ChatbotService()



