from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.book_model import Book
from app.models.qa_model import QA
from app.models import db
from app.services.qa_generator import generate_qa_pairs

qa_bp = Blueprint('qa', __name__)

@qa_bp.route('/book/<int:book_id>/qa', methods=['GET', 'POST'])
@login_required
def view_or_generate_qa(book_id):
    book = Book.query.get_or_404(book_id)
    if book.user_id != current_user.id and current_user.role != 'Admin':
         flash('Unauthorized access', 'danger')
         return redirect(url_for('book.dashboard'))
         
    existing = QA.query.filter_by(book_id=book.id).all()
         
    if request.method == 'POST':
        if existing:
            flash('Q&A pairs already exist.', 'info')
            return render_template('qa.html', book=book, qa_pairs=existing)
            
        try:
            num_pairs = int(request.form.get('num_pairs', 5))
            pairs = generate_qa_pairs(book.raw_text, num_pairs=num_pairs)
            
            for pair in pairs:
                qa_item = QA(book_id=book.id, question=pair['question'], answer=pair['answer'])
                db.session.add(qa_item)
                
            db.session.commit()
            flash(f'{len(pairs)} Q&A pairs generated successfully.', 'success')
            return redirect(url_for('qa.view_or_generate_qa', book_id=book.id))
        except Exception as e:
            flash(f'Error generating Q&A: {str(e)}', 'danger')
            return redirect(url_for('book.view_book', book_id=book.id))
            
    return render_template('qa.html', book=book, qa_pairs=existing)
