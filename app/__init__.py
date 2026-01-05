from flask import Flask
from flask_scss import Scss
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_restx import Api
from dotenv import load_dotenv
import json


db = SQLAlchemy()
login_manager = LoginManager()
NOTES_FILE = 'notes.json'
COLORS = [
    '#777676',
    '#eed667',
    '#ffafdf',
    '#a0ef9b',
    '#d7afff',
    '#9edfff',
    '#e1e0e1'
]
DEFAULT_CATEGORIES = [
    'General',
    'Work',
    'Personal',
    'Study',
    'Health',
    'Finance',
    'Shopping',
    'Travel',
    'Ideas',
    'Projects'
]

DEFAULT_USER = {
    "username" : "ismail",
    "email" : "ismail@blabla.com",
    "password" : "ismail"
}

def create_default_categories(): 
    from app.models.category import Category

    for category_name in DEFAULT_CATEGORIES: 
        existing = Category.query.filter_by(name=category_name).first()
        
        if not existing:
            category = Category(
                name=category_name,
                user_id=None
            )
            db.session.add(category)
            print(f"Default Category Created: {category_name}")
    
    try:
        db.session.commit()
        print("All Default Categories Created")
    except Exception as e:
        db.session.rollback()
        print(f"An error occurred while creating a Default Category: {e}")

def create_default_user(): 
    from app.models.user import User
    existing = User.query.filter_by(username=DEFAULT_USER['username']).first()

    if not existing:
        user = User(username=DEFAULT_USER['username'], email=DEFAULT_USER['email'])
        user.set_password(DEFAULT_USER['password'])
        db.session.add(user)
    try:
        db.session.commit()
        print(f"Default user created: {DEFAULT_USER['username']}")
    except Exception as e: 
        db.session.rollback()
        print(f'An error occurred while creating a Default Category: {e}')

def add_default_notes(): 
    with open(NOTES_FILE, encoding='utf8') as f:
        from app.models.note import Note
        from app.services.category_service import CategoryService
        from app.services.opensearch_service import opensearch_service
        import random
        
        if not Note.query.first():
            notesf = json.load(f)
            notes = notesf['notes']
            for note in notes: 
                category = None
                if note['category'] != None: 
                    category = CategoryService.get_or_create_category(note['category'],1)
                    try: 
                        to_save = Note(
                            title=note['title'],
                            content=note['content'],
                            category_id= category.id if category else None,
                            tags= str('#' + note['title']).replace(' ',' #'),
                            color=COLORS[random.randrange(0,6)],
                            user_id=1
                        )
                        db.session.add(to_save)
                        db.session.commit()
                        opensearch_service.index_note(to_save)
                        print(f"Default note created with title: {to_save.title}")
                    except Exception as e: 
                        db.session.rollback()
                        print(f'An error occurred while creating a default Note: {e}')
        
        opensearch_service.check_mapping()


            

def create_app():
    load_dotenv()
    app = Flask(
        __name__,
        template_folder='templates',
        static_folder='static'
        )
    
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///notebook.db"
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SECRET_KEY'] = 'dev-secret-key-change-in-production'

    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'You cannot access this page, please log in.'
    login_manager.login_message_category = 'info'

    db.init_app(app)
    Scss(app)
    LoginManager.init_app(login_manager,app=app)

    from app.models.user import User

    @login_manager.user_loader
    def load_user(user_id): 
        return User.query.get(int(user_id))

    from app.routes import register_bluprints, register_api_namespaces
    register_bluprints(app)
    
    # Initialize Flask-RESTX API
    api = Api(
        app,
        version='1.0',
        title='Notebook API',
        description='RESTful API for Notebook application with RAG-powered chatbot',
        doc='/api/docs/',
        prefix='/api',
        authorizations={
            'cookieAuth': {
                'type': 'apiKey',
                'in': 'cookie',
                'name': 'session'
            }
        }
    )
    
    # Register API namespaces
    register_api_namespaces(api)

    with app.app_context():
        db.create_all()
        create_default_categories()
        create_default_user()
        add_default_notes()
    return app
