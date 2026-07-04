from datetime import datetime
from app.models import db

class Mindmap(db.Model):
    __tablename__ = 'mindmaps'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    # Storing JSON string representing the hierarchical map
    mindmap_json = db.Column(db.Text, nullable=False) 
    generated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Mindmap for Book {self.book_id}>'
