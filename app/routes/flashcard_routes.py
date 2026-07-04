from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.book_model import Book
from app.models.flashcard_model import Flashcard
from app.models import db
from app.services.flashcard_generator import generate_flashcards

flashcard_bp = Blueprint('flashcard', __name__)

@flashcard_bp.route('/book/<int:book_id>/flashcards', methods=['GET', 'POST'])
@login_required
def view_or_generate_flashcards(book_id):
    book = Book.query.get_or_404(book_id)
    if book.user_id != current_user.id and current_user.role != 'Admin':
         flash('Unauthorized access', 'danger')
         return redirect(url_for('book.dashboard'))
         
    existing = Flashcard.query.filter_by(book_id=book.id).all()
         
    if request.method == 'POST':
        # We allow generating more even if existing flashcards are present
        if existing and not request.form.get('num_cards'):
            flash('Flashcards already exist. You can generate more if needed.', 'info')
            return render_template('flashcards.html', book=book, flashcards=existing)
            
        try:
            num_cards = int(request.form.get('num_cards', 5))
            pairs = generate_flashcards(book.raw_text, num_cards=num_cards)
            
            for pair in pairs:
                fc = Flashcard(book_id=book.id, question=pair['question'], answer=pair['answer'])
                db.session.add(fc)
                
            db.session.commit()
            flash(f'{len(pairs)} Flashcards generated successfully.', 'success')
            return redirect(url_for('flashcard.view_or_generate_flashcards', book_id=book.id))
        except Exception as e:
            flash(f'Error generating flashcards: {str(e)}', 'danger')
            return redirect(url_for('book.view_book', book_id=book.id))
            
    return render_template('flashcards.html', book=book, flashcards=existing)
