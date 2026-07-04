from flask import Flask
from app.config import Config
from app.models import db, bcrypt, login_manager

def create_app(config_class=Config):
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config.from_object(config_class)

    # Initialize extentions
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'

    # Register blueprints (will be implemented in routing phase)
    from app.routes.auth_routes import auth_bp
    from app.routes.book_routes import book_bp
    from app.routes.summary_routes import summary_bp
    from app.routes.mindmap_routes import mindmap_bp
    from app.routes.flashcard_routes import flashcard_bp
    from app.routes.qa_routes import qa_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(book_bp)
    app.register_blueprint(summary_bp)
    app.register_blueprint(mindmap_bp)
    app.register_blueprint(flashcard_bp)
    app.register_blueprint(qa_bp)
    
    return app
