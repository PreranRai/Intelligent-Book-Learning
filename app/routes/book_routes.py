import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.models.book_model import Book
from app.models import db
from app.utils.pdf_parser import extract_text_from_pdf
from sqlalchemy import or_

book_bp = Blueprint('book', __name__)

@book_bp.route('/dashboard')
@login_required
def dashboard():
    search = request.args.get('search', '')
    if search:
        books = Book.query.filter(Book.user_id == current_user.id).filter(
            or_(Book.title.ilike(f'%{search}%'), Book.author.ilike(f'%{search}%'))
        ).all()
    else:
        books = Book.query.filter_by(user_id=current_user.id).all()
    return render_template('dashboard.html', books=books)

@book_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload_book():
    if request.method == 'POST':
        title = request.form.get('title')
        author = request.form.get('author')
        input_method = request.form.get('input_method') # 'paste', 'txt', 'pdf'
        
        raw_text = ""
        
        if input_method == 'paste':
            raw_text = request.form.get('pasted_text')
            
        elif input_method in ['txt', 'pdf']:
            if 'file' not in request.files:
                flash('No file part', 'danger')
                return redirect(request.url)
            file = request.files['file']
            if file.filename == '':
                flash('No selected file', 'danger')
                return redirect(request.url)
            
            if file:
                filename = secure_filename(file.filename)
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                
                try:
                    if input_method == 'pdf' or filename.endswith('.pdf'):
                        raw_text = extract_text_from_pdf(filepath)
                    else:
                        encodings_to_try = ['utf-8', 'utf-16', 'utf-16-le', 'windows-1252', 'latin-1']
                        raw_text = None
                        
                        for encoding in encodings_to_try:
                            try:
                                with open(filepath, 'r', encoding=encoding) as f:
                                    raw_text = f.read()
                                break
                            except UnicodeError:
                                continue
                                
                        if raw_text is None:
                            # If all encodings fail, force read with utf-8 and ignore/replace errors
                            with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
                                raw_text = f.read()
                except Exception as e:
                    # Clean up temp file
                    if os.path.exists(filepath):
                        os.remove(filepath)
                    flash(f'Error reading file: {str(e)}. The file may be corrupted or not a valid PDF/TXT.', 'danger')
                    return redirect(url_for('book.upload_book'))
                    
                # Clean up temp file
                if os.path.exists(filepath):
                    os.remove(filepath)
                
        if not raw_text or len(raw_text.strip()) == 0:
            flash('No text was found or extracted.', 'danger')
            return redirect(url_for('book.upload_book'))
            
        new_book = Book(title=title, author=author, user_id=current_user.id, raw_text=raw_text)
        db.session.add(new_book)
        db.session.commit()
        
        flash('Book uploaded and text extracted successfully!', 'success')
        return redirect(url_for('book.dashboard'))
        
    return render_template('upload.html')

@book_bp.route('/book/<int:book_id>')
@login_required
def view_book(book_id):
    book = Book.query.get_or_404(book_id)
    if book.user_id != current_user.id and current_user.role != 'Admin':
         flash('Unauthorized access', 'danger')
         return redirect(url_for('book.dashboard'))
         
    return render_template('book_detail.html', book=book)

@book_bp.route('/book/delete/<int:book_id>', methods=['POST'])
@login_required
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)
    if book.user_id != current_user.id and current_user.role != 'Admin':
         flash('Unauthorized access', 'danger')
         return redirect(url_for('book.dashboard'))
         
    db.session.delete(book)
    db.session.commit()
    flash('Book deleted.', 'success')
    return redirect(url_for('book.dashboard'))
