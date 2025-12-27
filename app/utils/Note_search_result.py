from datetime import datetime 

class NoteResult():
    id = None
    title = None
    content = None
    highlighted_content= None
    created_at = None
    updated_at = None
    sub_highlighted_content = None

    category_id = None

    tags = None
    color = None
    is_deleted = None
    is_favorite = None

    user_id = None

    def __repr__(self): 
        return f'<Note {self.title}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'category_id': self.category,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'tags' : self.tags,
            'color' : self.tags,
            'user_id': self.user_id,
            'is_deleted' : self.is_deleted,
            'is_favorite' : self.is_favorite
        }
    
    @property
    def category_name(self): 
        return self.category_obj.name if self.category_obj else 'None'