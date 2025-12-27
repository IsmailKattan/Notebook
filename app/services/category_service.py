from app import db 
from app.models.category import Category

class CategoryService: 
    
    @staticmethod
    def get_all_categories(user_id=None):
        if user_id: 
            return Category.query.filter(
                (Category.user_id == user_id) | (Category.user_id == None)
            ).order_by(Category.name).all()
        
        else: 
            return Category.query.filter_by(user_id=None).order_by(Category.name).all()
        
    @staticmethod
    def get_or_create_category(name, user_id=None): 
        if not name or name.strip() == '' or name == None: 
            return None
        
        name = name.strip()

        category = Category.query.filter(
            Category.name == name, 
            (Category.user_id == user_id) | (Category.user_id == None)
        ).first()

        if not category: 
            category = Category(name=name, user_id=user_id)
            try: 
                db.session.add(category)
                db.session.commit()
                print(f'New category created: {category}')
            except Exception as e: 
                db.session.rollback()
                print(f'An error occurred while creating a Category: {e}')
        
        return category

    @staticmethod
    def get_category_by_id(category_id): 
        return Category.query.get_or_404(category_id)

    @staticmethod
    def delete_category(category_id): 

        if category_id <= 10: 
            return False, "You cannot delete base categories!"

        try: 
            categoty = Category.query.get_or_404(category_id)
            print(f'category to delete: {categoty}')

            from app.models.note import Note 
            Note.query.filter_by(category_id=category_id).update({Note.category_id: 1})

            db.session.delete(categoty)
            db.session.commit()
            return True, None
        
        except Exception as e: 
            db.session.rollback()
            print(f'An error occurred while deleting a Category: {e}')
            return False, str(e)

            