from app import db
from app.models.user import User

class AuthService: 
    
    @staticmethod 
    def register_user(username, email, password): 
        if User.query.filter_by(username=username).first(): 
            return False, "The username is already in use."
        
        if User.query.filter_by(email=email).first(): 
            return False, "The email is already in use."
        
        try: 
            user = User(username=username, email=email)
            user.set_password(password)

            db.session.add(user)
            db.session.commit()
            return True, user
        except Exception as e: 
            db.session.rollback()
            print(f'Registeration error: {e}')
            return False, "An error occurred while creating a User: {e}"
        
    @staticmethod
    def login_user(username, password): 
        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password): 
            return True, user
        
        return False, "Incorrect username or password"
    
    @staticmethod
    def get_user_by_id(user_id): 
        return User.query.get_or_404(user_id)