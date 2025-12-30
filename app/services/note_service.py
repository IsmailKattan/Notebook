from app import db 
from app.models.note import Note
from sqlalchemy import or_, func
from app.services.category_service import CategoryService
from app.services.opensearch_service import opensearch_service
from app.utils.Note_search_result import NoteResult

class NoteService: 
    
    @staticmethod
    def process_tags(tags:str):

        tag_list = tags.strip().split(' ')
        to_return = ""
        for tag in tag_list:
            if tag.startswith('#'):
                to_return = to_return + tag
            else: 
                to_return = to_return + '#' + tag
        return to_return.replace('#', ' #')

    @staticmethod
    def get_all_notes():
        return Note.query.filter_by(is_deleted=False).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_user_notes(user_id): 
        return Note.query.filter_by(user_id=user_id,is_deleted=False).order_by(Note.updated_at.desc()).all()

    @staticmethod
    def get_note_by_id(note_id):
        return Note.query.get_or_404(note_id)
    
    @staticmethod
    def get_recent_notes(limit=5):
        return Note.query.filter_by(is_deleted=False).order_by(Note.updated_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_user_recent_notes(user_id, limit=5):
        return Note.query.filter_by(is_deleted=False, user_id=user_id).order_by(Note.updated_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_deleted_notes():
        return Note.query.filter_by(is_deleted=True).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_user_deleted_notes(user_id):
        return Note.query.filter_by(is_deleted=True, user_id=user_id).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_notes_by_category_id(category_id):
       return Note.query.filter_by(category_id=category_id, is_deleted=False).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_user_notes_by_category_id(category_id, user_id):
        return Note.query.filter_by(category_id=category_id, user_id=user_id, is_deleted=False).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_notes_by_tag(tag):
        return Note.query.filter_by(is_deleted=False).filter(Note.tags.contains(tag)).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_user_notes_by_tag(tag, user_id):
        return Note.query.filter_by(is_deleted=False, user_id=user_id).filter(Note.tags.contains(tag)).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_favorite_notes():
        return Note.query.filter_by(is_deleted=False).filter_by(is_favorite=True).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def get_user_favorite_notes(user_id):
        return Note.query.filter_by(is_deleted=False, user_id=user_id).filter_by(is_favorite=True).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def search_notes(query):
        search_pattern = f'%{query}%'
        return Note.query.filter(
            or_(
                Note.title.like(search_pattern),
                Note.content.like(search_pattern),
            )
        ).filter_by(is_deleted=False).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def search_user_notes(query, user_id):
        search_pattern = f'%{query}%'
        return Note.query.filter(
            or_(
                Note.title.like(search_pattern),
                Note.content.like(search_pattern),
            )
        ).filter_by(is_deleted=False, user_id=user_id).order_by(Note.updated_at.desc()).all()
    
    @staticmethod
    def create_note(title, conten, tags, color, user_id=None, category_name="General"):
        category =None 
        if category_name and category_name != 'None': 
            category = CategoryService.get_or_create_category(category_name, user_id=user_id)
            
        try:
            processed_tags = NoteService.process_tags(tags)
            note = Note(
                title=title,
                content=conten,
                category_id= category.id if category else None,
                tags= processed_tags,
                color=color,
                user_id=user_id
            )
            db.session.add(note)
            db.session.commit()
            NoteService.ingest_notes_index(note)
            return True, None
        except Exception as e:
            db.session.rollback()
            print(f"An error occurred while creating a Note: {e}")
            return False, str(e)
        
    @staticmethod
    def update_note(note_id, title=None, content=None, category_name=None, tags=None, color=None):
        try: 
            note = Note.query.get_or_404(note_id)
            if note.is_deleted: 
                NoteService.toggle_deleted(note_id)

            category = None
            if category_name and category_name != 'None': 
                category = CategoryService.get_or_create_category(category_name)

            if title is not None: 
                note.title= title
            if content is not None: 
                note.content= content
            if category is not None: 
                note.category_id= category.id if category else None
            if tags is not None: 
                processed_tags = NoteService.process_tags(tags)
                note.tags= processed_tags
            if color is not None: 
                note.color = color
            
            db.session.commit()
            
            # Update note in OpenSearch index
            opensearch_service.update_note(note)
            
            return True, None
        
        except Exception as e: 
            db.session.rollback()
            print(f"An error occurred while updating a Note: {e}")
            return False, str(e)
        
    @staticmethod
    def delete_note(note_id): 
        try: 
            note = Note.query.get_or_404(note_id)

            if note.is_deleted:
                NoteService.delete_soft_deleted_note(note_id)
                
            
            note.is_deleted=True
            db.session.commit()
            opensearch_service.update_delete_status(note_id,note.is_deleted)
            return True, None

        except Exception as e: 
            db.session.rollback()
            print(f"An error occurred while deleting a Note: {e}")
            return False, str(e)
        
    @staticmethod
    def delete_soft_deleted_note(note_id): 
        try: 
            note = Note.query.get(note_id)
            if not note: 
                return False
            
            if note.is_deleted is False: 
                return False
            
            db.session.delete(note)
            db.session.commit()
            opensearch_service.delete_note(note_id)
        except Exception as e: 
            db.session.rollback()
            print(f"An error occurred while deleting a Note: {e}")
            return False
        
    @staticmethod
    def get_all_categories():
        categories = db.session.query(Note.category).distinct().all()
        return [cat[0] for cat in categories]
    
    @staticmethod
    def get_statistics():
        total_notes = Note.query.count()
        favorite_notes = Note.query.filter_by(is_favorite=True).count()
        in_trash_notes = Note.query.filter_by(is_deleted=True).count()
        
        return { 
            'total': total_notes,
            'favorite' : favorite_notes,
            'in_trash' : in_trash_notes
        }
    
    @staticmethod
    def toggle_favorite(note_id):
        try: 
            note = Note.query.get(note_id)
            if not note: 
                return False
            
            note.is_favorite = not note.is_favorite
            db.session.commit()
            return note
        except Exception as e:
            db.session.rollback()
            print(f"An error occurred while togglling a favorite Note: {e}")
    
    @staticmethod
    def toggle_deleted(note_id):
        try: 
            note = Note.query.get(note_id)
            if not note: 
                return False
            
            note.is_deleted = not note.is_deleted
            db.session.commit()
            opensearch_service.update_delete_status(note.id,note.is_deleted)
            return note
        except Exception as e:
            db.session.rollback()
            print(f"An error occurred while togglling a deleted Note: {e}")

    @staticmethod
    def ingest_notes_index(note:Note): 
        opensearch_service.index_note(note)
            
    @staticmethod
    def hybrid_semantic_highlighted_search(query, user_id, size):
        results = opensearch_service.hybrid_search(query, user_id, size)

        notes = []

        for result in results:
            highlighted_content = (
                result.get("highlights", {})
                    .get("content", [result["content"]])[0]
            )
            note_id= int(result['note_id'])
            note = NoteService.get_note_by_id(note_id)
            sub_highlighted_content = NoteService.process_highlighted_content(highlighted_content)
            highlighted_content= str(highlighted_content).replace('<mark>', f'<mark style="background: {note.color}; filter: brightness(0.75);">')
            sub_highlighted_content= str(sub_highlighted_content).replace('<mark>', f'<mark style="background: {note.color}; filter: brightness(0.75);">')

            result_note = NoteResult()
            result_note.id = note.id
            result_note.category_id = note.category_id
            result_note.color = note.color
            result_note.tags = note.tags
            result_note.title = note.title
            result_note.content = note.content
            result_note.created_at = note.created_at
            result_note.updated_at = note.updated_at
            result_note.is_deleted = note.is_deleted
            result_note.is_favorite = note.is_favorite
            result_note.highlighted_content= highlighted_content
            result_note.sub_highlighted_content = sub_highlighted_content

            notes.append(
                result_note
            )

        return notes
    
    @staticmethod
    def process_highlighted_content(highlighted_content: str, words_before=2, words_after=2):
        
        if "<b><mark>" not in highlighted_content:
            return highlighted_content[:100] + "..." if len(highlighted_content) > 100 else highlighted_content
        
        open_tag = "<b><mark>"
        close_tag = "</mark></b>"
        
        first_open = highlighted_content.find(open_tag)
        first_close = highlighted_content.find(close_tag, first_open)
        
        if first_open == -1 or first_close == -1:
            return highlighted_content[:100] + "..."
        
        text_before = highlighted_content[:first_open]
        
        highlighted_text = highlighted_content[first_open:first_close + len(close_tag)]
        
        text_after = highlighted_content[first_close + len(close_tag):]
        text_after = text_after.replace(open_tag, "").replace(close_tag, "")
        
        words_before_list = text_before.split()
        selected_words_before = words_before_list[-words_before:] if len(words_before_list) >= words_before else words_before_list
        
        words_after_list = text_after.split()
        selected_words_after = words_after_list[:words_after] if len(words_after_list) >= words_after else words_after_list
        
        prefix = "..." if len(words_before_list) > words_before else ""
        suffix = "..." if len(words_after_list) > words_after else ""
        
        result = (
            prefix +
            " ".join(selected_words_before) +
            (" " if selected_words_before else "") +
            highlighted_text +
            (" " if selected_words_after else "") +
            " ".join(selected_words_after) +
            suffix
        )
        
        return result.strip()

