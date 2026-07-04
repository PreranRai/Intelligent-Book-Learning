from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models.book_model import Book
from app.models.mindmap_model import Mindmap
from app.models import db
from app.services.mindmap_generator import generate_mindmap_json

mindmap_bp = Blueprint('mindmap', __name__)

@mindmap_bp.route('/book/<int:book_id>/mindmap', methods=['GET', 'POST'])
@login_required
def view_or_generate_mindmap(book_id):
    book = Book.query.get_or_404(book_id)
    if book.user_id != current_user.id and current_user.role != 'Admin':
         flash('Unauthorized access', 'danger')
         return redirect(url_for('book.dashboard'))
         
    if request.method == 'POST':
        existing = Mindmap.query.filter_by(book_id=book.id).first()
        if existing:
            flash('Mind map already exists.', 'info')
            return redirect(url_for('mindmap.view_or_generate_mindmap', book_id=book.id))
            
        try:
            mindmap_json = generate_mindmap_json(book.raw_text)
            new_mindmap = Mindmap(book_id=book.id, mindmap_json=mindmap_json)
            db.session.add(new_mindmap)
            db.session.commit()
            flash('Mind map generated successfully.', 'success')
            return redirect(url_for('mindmap.view_or_generate_mindmap', book_id=book.id))
        except Exception as e:
            flash(f'Error generating mind map: {str(e)}', 'danger')
            return redirect(url_for('book.view_book', book_id=book.id))
            
    mindmap = Mindmap.query.filter_by(book_id=book.id).first()
    return render_template('mindmap.html', book=book, mindmap=mindmap)
