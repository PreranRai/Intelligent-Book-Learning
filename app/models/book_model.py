from datetime import datetime
from app.models import db

class Book(db.Model):
    __tablename__ = 'books'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    author = db.Column(db.String(100), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    raw_text = db.Column(db.Text, nullable=False)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='Uploaded') # Uploaded, Processing, Processed, Error
    
    chunks = db.relationship('Chunk', backref='book', lazy=True, cascade="all, delete-orphan")
    summaries = db.relationship('Summary', backref='book', lazy=True, cascade="all, delete-orphan")
    mindmaps = db.relationship('Mindmap', backref='book', lazy=True, cascade="all, delete-orphan")
    flashcards = db.relationship('Flashcard', backref='book', lazy=True, cascade="all, delete-orphan")
    qas = db.relationship('QA', backref='book', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f'<Book {self.title}>'
