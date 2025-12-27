from .main import bp as main_bp
from .note import bp as notes_bp
from .auth import bp as auth_bp
from .chatbot import bp as chatbot_bp

def register_bluprints(app):
    app.register_blueprint(main_bp, url_prefix='')
    app.register_blueprint(notes_bp, url_prefix='')
    app.register_blueprint(auth_bp, url_prefix='')
    app.register_blueprint(chatbot_bp, url_prefix='')

__all__ = ['main_bp', 'notes_bp','auth_bp', 'chatbot_bp', 'register_bluprints']


