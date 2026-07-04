from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager

db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    # This must be imported locally to avoid circular dependencies
    from app.models.user_model import User
    return User.query.get(int(user_id))

# Import all models to ensure they are registered with SQLAlchemy
def import_models():
    from app.models.user_model import User
    from app.models.book_model import Book
    from app.models.chunk_model import Chunk
    from app.models.summary_model import Summary
    from app.models.mindmap_model import Mindmap
    from app.models.flashcard_model import Flashcard
    from app.models.qa_model import QA
    from app.models.log_model import Log
import_models()

