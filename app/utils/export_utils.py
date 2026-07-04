import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit

def export_to_txt(content_list: list, filepath: str):
    with open(filepath, 'w', encoding='utf-8') as f:
        for item in content_list:
            f.write(item + "\n\n")

def export_to_pdf(title: str, content_list: list, filepath: str):
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    y = height - 50
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, title)
    y -= 30
    
    c.setFont("Helvetica", 12)
    
    for paragraph in content_list:
        lines = simpleSplit(paragraph, "Helvetica", 12, width - 100)
        for line in lines:
            if y < 50:
                 c.showPage()
                 y = height - 50
                 c.setFont("Helvetica", 12)
            c.drawString(50, y, line)
            y -= 15
        y -= 10
        
    c.save()
    return filepath
