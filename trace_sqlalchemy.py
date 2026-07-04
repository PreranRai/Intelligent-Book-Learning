def extract_text_from_pdf(file_path):
    import PyPDF2

    text = ""
    with open(file_path, 'rb') as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            t = page.extract_text()
            if t:
                # Clean up surrogate characters that cause utf-16/utf-8 encoding crashes
                cleaned_text = t.encode('utf-8', 'replace').decode('utf-8')
                text += cleaned_text + "\n"
    return text
