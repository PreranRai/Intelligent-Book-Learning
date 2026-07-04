import os
import tempfile
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'default-dev-key')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'postgresql://postgres:postgres@localhost/book_learning_db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Path for temporary text extraction
    UPLOAD_FOLDER = os.path.join(tempfile.gettempdir(), 'intelibook_uploads')
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
