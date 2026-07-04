from app.models import db

class Chunk(db.Model):
    __tablename__ = 'chunks'
    
    id = db.Column(db.Integer, primary_key=True)
    book_id = db.Column(db.Integer, db.ForeignKey('books.id'), nullable=False)
    chunk_index = db.Column(db.Integer, nullable=False)
    chunk_text = db.Column(db.Text, nullable=False)

    def __repr__(self):
        return f'<Chunk {self.chunk_index} of Book {self.book_id}>'
