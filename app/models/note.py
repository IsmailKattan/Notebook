from datetime import datetime 
from app import db

class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.String(1000), nullable=False)
    created_at = db.Column(db.DateTime, default= datetime.utcnow,)
    updated_at = db.Column(db.DateTime, default= datetime.utcnow,)

    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable= False)

    tags = db.Column(db.String(100))
    color = db.Column(db.String(10))
    is_deleted = db.Column(db.Boolean, default=False)
    is_favorite = db.Column(db.Boolean, default=False)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)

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