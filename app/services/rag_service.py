from app.services.message_service import MessageService
from opensearchpy import OpenSearch
import os

class RAGChatService:
    def __init__(self):
        self.client = OpenSearch(
            hosts=[{
                'host': os.getenv('OPENSEARCH_HOST', 'localhost'),
                'port': int(os.getenv('OPENSEARCH_PORT', 9200))
            }],
            http_auth=(
                os.getenv('OPENSEARCH_USER', 'admin'),
                os.getenv('OPENSEARCH_PASS', 'admin')
            ),
            use_ssl=False,
            verify_certs=False
        )
        self.index_name = os.getenv('INDEX_NAME')
        self.pipeline_name = os.getenv('CHATBOT_PIPELINE')
        self.embedding_model_id = os.getenv('EMBEDDING_MODEL_ID')
        self.rrf_pipeline = os.getenv('RRF_PIPELINE')
        self.highlighting_model_id = os.getenv('HIGHLIGHTING_MODEL_ID')
    
    def search_and_generate(self, query, user_id, session_id=None, size=5):
        """
        Performs hybrid search and generates RAG response
        
        Args:
            query: User's question
            user_id: User ID for filtering
            session_id: Session ID to retrieve conversation history
            size: Number of documents to retrieve
        """
        
        # Get conversation history if session exists
        conversation_history = []
        if session_id:
            conversation_history = MessageService.get_conversation_history(
                session_id, 
                limit=10
            )
        
        # Build the search query with RAG
        search_body = {
            "size": size,
            "_source": ["note_id", "title", "content", "category", "tags", "created_at", "color"],
            "query": {
                "hybrid": {
                    "queries": [
                        {
                            "match": {
                                "content": {
                                    "query": query,
                                }
                            }
                        },
                        {
                            "neural": {
                                "embedding": {
                                    "query_text": query,
                                    "model_id": self.embedding_model_id,
                                    "k": size * 2,
                                }
                            }
                        }
                    ]
                }
            },
            "post_filter": {
                "bool": {
                    "must": [
                        {"term": {"user_id": user_id}},
                        {"term": {"is_deleted": False}}
                    ]
                }
            },
            "ext": {
                "generative_qa_parameters": {
                    "llm_question": query,
                    "llm_model": "deepseek-chat",
                    "conversation_history": self._format_conversation_history(conversation_history)
                }
            }
        }
        
        try:
            response = self.client.search(
                index=self.index_name,
                body=search_body,
                params={
                    "search_pipeline": self.pipeline_name
                }
            )
            
            # Extract the generated answer from RAG
            rag_answer = None
            if "ext" in response and "retrieval_augmented_generation" in response["ext"]:
                rag_answer = response["ext"]["retrieval_augmented_generation"].get("answer")
            
            # Extract retrieved documents
            retrieved_notes = []
            for hit in response["hits"]["hits"]:
                source = hit["_source"]
                retrieved_notes.append({
                    "note_id": source.get("note_id"),
                    "title": source.get("title"),
                    "content": source.get("content"),
                    "category": source.get("category"),
                    "tags": source.get("tags"),
                    "score": hit.get("_score")
                })
            
            return {
                "answer": rag_answer,
                "retrieved_notes": retrieved_notes,
                "success": True
            }
            
        except Exception as e:
            print(f"RAG search error: {e}")
            import traceback
            traceback.print_exc()
            return {
                "answer": None,
                "retrieved_notes": [],
                "success": False,
                "error": str(e)
            }
    
    def _format_conversation_history(self, conversation_history):
        """Format conversation history for the LLM"""
        if not conversation_history:
            return ""
        
        formatted = []
        for msg in conversation_history[-6:]:  # Last 3 exchanges
            role = "Human" if msg['role'] == 'user' else "Assistant"
            formatted.append(f"{role}: {msg['content']}")
        
        return "\n".join(formatted)

rag_service = RAGChatService()