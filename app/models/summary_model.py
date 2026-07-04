from datetime import datetime
from app.models import db

class Summary(db.Model):
    __tablename__ = 'summaries'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    summary_text = db.Column(db.Text, nullable=False)
    summary_style = db.Column(db.String(50), nullable=False) # short, medium, detailed
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Summary {self.summary_style} for Book {self.book_id}>'
