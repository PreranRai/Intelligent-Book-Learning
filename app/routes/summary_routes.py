import os
import tempfile
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from app.models.book_model import Book
from app.models.summary_model import Summary
from app.models import db
from app.services.preprocessing import preprocess_text
from app.services.chunking import chunk_text
from app.services.summarizer import summarize_chunks, summarize_combined
from app.utils.export_utils import export_to_txt, export_to_pdf

summary_bp = Blueprint('summary', __name__)

@summary_bp.route('/book/<int:book_id>/summary', methods=['GET', 'POST'])
@login_required
def view_or_generate_summary(book_id):
    book = Book.query.get_or_404(book_id)
    if book.user_id != current_user.id and current_user.role != 'Admin':
         flash('Unauthorized access', 'danger')
         return redirect(url_for('book.dashboard'))
         
    if request.method == 'POST':
        style = request.form.get('style', 'medium')
        
        # Check if already exists
        existing = Summary.query.filter_by(book_id=book.id, summary_style=style).first()
        if existing:
            flash(f'{style.title()} summary already exists.', 'info')
            return render_template('summary.html', book=book, summary=existing)
            
        # Generate
        try:
            clean_text = preprocess_text(book.raw_text)
            chunks = chunk_text(clean_text, chunk_size=200, overlap=40)
            chunk_summaries = summarize_chunks(chunks, style=style)
            final_summary_text = summarize_combined(" ".join(chunk_summaries), style=style)
            
            new_summary = Summary(book_id=book.id, summary_text=final_summary_text, summary_style=style)
            db.session.add(new_summary)
            book.status = 'Processed'
            db.session.commit()
            
            flash('Summary generated successfully.', 'success')
            return render_template('summary.html', book=book, summary=new_summary)
        except Exception as e:
            flash(f'Error generating summary: {str(e)}', 'danger')
            return redirect(url_for('book.view_book', book_id=book.id))
            
    # GET request - show existing or button to generate
    style = request.args.get('style', 'medium')
    summary = Summary.query.filter_by(book_id=book.id, summary_style=style).first()
    return render_template('summary.html', book=book, summary=summary, current_style=style)

@summary_bp.route('/book/<int:book_id>/summary/export/<format>', methods=['GET'])
@login_required
def export_summary(book_id, format):
    book = Book.query.get_or_404(book_id)
    if book.user_id != current_user.id and current_user.role != 'Admin':
        flash('Unauthorized access', 'danger')
        return redirect(url_for('book.dashboard'))
        
    style = request.args.get('style', 'medium')
    summary = Summary.query.filter_by(book_id=book.id, summary_style=style).first()
    
    if not summary:
        flash('Summary not found.', 'warning')
        return redirect(url_for('summary.view_or_generate_summary', book_id=book.id))
        
    temp_dir = tempfile.gettempdir()
    
    if format == 'txt':
        filepath = os.path.join(temp_dir, f"summary_{book_id}_{style}.txt")
        export_to_txt([summary.summary_text], filepath)
        mimetype = 'text/plain'
        download_name = f"{book.title}_summary.txt"
    elif format == 'pdf':
        filepath = os.path.join(temp_dir, f"summary_{book_id}_{style}.pdf")
        export_to_pdf(f"Summary: {book.title[:20]}... ({style.title()})", [summary.summary_text], filepath)
        mimetype = 'application/pdf'
        download_name = f"{book.title}_summary.pdf"
    else:
        flash('Invalid export format.', 'danger')
        return redirect(url_for('summary.view_or_generate_summary', book_id=book.id))
        
    return send_file(filepath, as_attachment=True, mimetype=mimetype, download_name=download_name)
