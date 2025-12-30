from opensearchpy import OpenSearch
import os

class OpenSearchService:

    def __init__(self):
        
        self.client = OpenSearch(
            hosts=[{
                'host': os.getenv('OPENSEARCH_HOST', 'localhost'),
                'port': int(os.getenv('OPENSEARCH_PORT', 9200))
            }],
            use_ssl=False,
            verify_certs=False
        )
        
        self.index_name = os.getenv('INDEX_NAME')
        self.embedding_model_id = os.getenv('EMBEDDING_MODEL_ID')
        self.highlighting_model_id = os.getenv('HIGHLIGHTING_MODEL_ID')
        self.rrf_pipeline = os.getenv('RRF_PIPELINE')
    
    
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
        
    def update_note(self, note):
        """
        Update a note in OpenSearch index.
        This will update all fields of the note including title, content, category, tags, etc.
        """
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
            
            print(f"Note updated in opensearch: {note.id}")
            return True
            
        except Exception as e:
            print(f"Note update error in opensearch {note.id}: {e}")
            import traceback
            traceback.print_exc()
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

opensearch_service = OpenSearchService()


