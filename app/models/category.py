from app import db

class Category(db.Model): 
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)

    notes = db.relationship('Note', backref='category_obj', lazy=True)

    def __repr__(self):
        return f'<Category {self.name}>'

    def to_dict(self): 
        return {
            'id' : self.id, 
            'name': self.name, 
            'user_id' : self.user_id
        }
    
