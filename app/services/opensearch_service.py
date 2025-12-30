from opensearchpy import OpenSearch
import os

class OpenSearchService:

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
        self.embedding_model_id = os.getenv('EMBEDDING_MODEL_ID')
        self.highlighting_model_id = os.getenv('HIGHLIGHTING_MODEL_ID')
        self.rrf_pipeline = os.getenv('RRF_PIPELINE')
        # Search pipeline for RAG chatbot (with retrieval_augmented_generation processor)
        self.chatbot_pipeline = os.getenv('CHATBOT_PIPELINE', 'my-conversation-search-pipeline-deepseek-chat')
    
    
    def index_note(self, note):
        
        try:
            text_to_embed = f"{note.title} {note.content}"
            
            document = {
                "note_id": note.id,
                "title": note.title,
                "content": note.content,
                "text_to_embed": text_to_embed,
                "category": note.category_name,
                "tags": note.tags,
                "user_id": note.user_id,
                "is_deleted": note.is_deleted,
                "created_at": note.created_at.isoformat(),
                "color": note.color
            }
            
            response = self.client.index(
                index=self.index_name,
                id=note.id,  
                body=document,
                refresh=True  
            )
            
            print(f"Note indexed: {note.id}")
            return True
            
        except Exception as e:
            print(f"Note indexing error {note.id}: {e}")
            return False
    
    def delete_note(self, note_id):
        
        try:
            self.client.delete(
                index=self.index_name,
                id=note_id,
                refresh=True
            )
            print(f"Note deleted from opensearch: {note_id} ")
            return True
        except Exception as e:
            print(f"Deleting note from opensearch error {note_id}: {e}")
            return False
        
    def update_delete_status(self, note_id, is_deleted):
        
        try:
            # التحقق من وجود المستند
            if not self.client.exists(index=self.index_name, id=note_id):
                print(f"Note {note_id} does not exist in OpenSearch")
                return False
            
            self.client.update(
                index=self.index_name,
                id=note_id,
                body={
                    'doc': {
                        'is_deleted': is_deleted
                    }
                },
                refresh=True
            )
            
            print(f"Note '{note_id}' is_deleted updated to: {is_deleted}")
            return True
            
        except Exception as e:
            print(f"Error updating delete status for note {note_id}: {e}")
            import traceback
            traceback.print_exc()
            return False


    
    def hybrid_search(self, query, user_id, size=20):
        
        search_body = {
            "size": size,
            "_source": [
                "note_id",
                "title",
                "content",
                "category",
                "tags",
                "created_at",
                "color"
            ],
            "query": {
                "hybrid": {
                    "queries": [
                        # Lexical
                        {
                            "match": {
                                "content": {
                                    "query": query,
                                }
                            }
                        },
                        # Semantic
                        {
                            "neural": {
                                "embedding": {
                                    "query_text": query,
                                    "model_id": self.embedding_model_id,
                                    "k": size*2,
                                }
                            }
                        }
                    ]
                }
            },
            "post_filter": {
                "bool": {
                    "must": [
                        {
                            "term": {
                                "user_id": user_id
                            }
                        },
                        {
                            "term": {
                                "is_deleted": False
                            }
                        }
                    ]
                }
            },
            "highlight": {
                "pre_tags": ["<b><mark>"],
                "post_tags": ["</mark></b>"],
                "fields": {
                    "content": {
                        "type": "semantic"
                    },
                    "title": {
                        "type": "plain"
                    }
                },
                "options": {
                    "model_id": self.highlighting_model_id
                }
            },
            "ext": {
                "ml_inference": {
                    "query_context": {
                        "semantic_highlight": {
                            "model_id": self.highlighting_model_id,
                            "input_map": {
                                "question": query,
                                "context": "content"
                            }
                        }
                    }
                }
            }
        }

        try:
            response = self.client.search(
                index=self.index_name,
                body=search_body,
                params={
                    "search_pipeline": self.rrf_pipeline
                }
            )

            results = []
            for hit in response["hits"]["hits"]:
                source = hit["_source"]

                semantic_highlights = {}
                if "ext" in hit and "retrieval_ext" in hit["ext"]:
                    semantic_highlights = hit["ext"]["retrieval_ext"].get("highlight", {})

                results.append({
                    "note_id": source.get("note_id"),
                    "title": source.get("title"),
                    "content": source.get("content"),
                    "category": source.get("category"),
                    "tags": source.get("tags"),
                    "created_at": source.get("created_at"),
                    "color": source.get("color"),
                    "score": hit.get("_score"),
                    "highlights": hit.get("highlight", {}),
                    "semantic_highlights": semantic_highlights
                })

            return results

        except Exception as e:
            print(f"Search error: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    
    def check_mapping(self):
        try:
            mapping = self.client.indices.get_mapping(index=self.index_name)
            print(f"Current mapping for {self.index_name}:")
            print(mapping)
            return mapping
        except Exception as e:
            print(f"Error getting mapping: {e}")
            return None
    
    def chatbot_qa(self, question, user_id, size=5):
        """
        Use OpenSearch search pipeline with retrieval_augmented_generation to answer questions.
        The pipeline handles the RAG automatically.
        
        Args:
            question: User's question
            user_id: User ID to filter notes
            size: Number of documents to retrieve and use as context
            
        Returns:
            dict with 'answer', 'sources', and 'context_notes_count'
        """
        # Simple search query - the pipeline will handle RAG
        search_body = {
            "size": size,
            "_source": [
                "note_id",
                "title",
                "content",
                "category",
                "tags",
                "created_at",
                "color"
            ],
            "query": {
                "hybrid": {
                    "queries": [
                        # Lexical search
                        {
                            "match": {
                                "content": {
                                    "query": question
                                }
                            }
                        },
                        # Semantic search
                        {
                            "neural": {
                                "embedding": {
                                    "query_text": question,
                                    "model_id": self.embedding_model_id,
                                    "k": size * 2
                                }
                            }
                        }
                    ]
                }
            },
            "post_filter": {
                "bool": {
                    "must": [
                        {
                            "term": {
                                "user_id": user_id
                            }
                        },
                        {
                            "term": {
                                "is_deleted": False
                            }
                        }
                    ]
                }
            },
            "ext": {
                "generative_qa_parameters": {
                    "llm_question": question,
                    "context_size": size,
                    "timeout": 15
                }
            }
        }
        
        try:
            # Use the chatbot pipeline which has retrieval_augmented_generation processor
            # The pipeline uses the model_id configured in it, but we still need to provide
            # generative_qa_parameters with the question
            response = self.client.search(
                index=self.index_name,
                body=search_body,
                params={
                    "search_pipeline": self.chatbot_pipeline
                }
            )
            print(f"Response: {response}")
            # Extract answer from retrieval_augmented_generation
            # The pipeline processor adds this to the response
            answer = None
            if "ext" in response:
                ext_data = response["ext"]
                if "retrieval_augmented_generation" in ext_data:
                    rag_data = ext_data["retrieval_augmented_generation"]
                    if isinstance(rag_data, dict) and "answer" in rag_data:
                        answer = rag_data["answer"]
            
            # Extract source documents
            sources = []
            for hit in response.get("hits", {}).get("hits", []):
                source = hit["_source"]
                sources.append({
                    "note_id": source.get("note_id"),
                    "title": source.get("title"),
                    "content": source.get("content"),
                    "category": source.get("category"),
                    "tags": source.get("tags"),
                    "created_at": source.get("created_at"),
                    "color": source.get("color"),
                    "score": hit.get("_score")
                })
            
            # If no answer from pipeline, construct a basic response
            if not answer and sources:
                answer = f"Based on your notes, I found {len(sources)} relevant note(s). "
                answer += "Here's what I found: " + ", ".join([s["title"] for s in sources[:3]])
            elif not answer:
                answer = "I couldn't find any relevant notes to answer your question."
            
            return {
                "answer": answer,
                "sources": sources,
                "context_notes_count": len(sources)
            }
            
        except Exception as e:
            print(f"Chatbot QA error: {e}")
            import traceback
            traceback.print_exc()
            # Fallback to regular search
            sources = self.hybrid_search(question, user_id, size=size)
            return {
                "answer": f"I found {len(sources)} relevant note(s), but couldn't generate a direct answer. Please review the sources.",
                "sources": sources,
                "context_notes_count": len(sources)
            }
    

opensearch_service = OpenSearchService()


