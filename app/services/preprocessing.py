import re

def preprocess_text(text: str) -> str:
    # 1. Strip whitespaces at both ends
    text = text.strip()
    # 2. Replaces multiple newlines with a single space
    text = re.sub(r'\n+', ' ', text)
    # 3. Replace multiple spaces with a single space
    text = re.sub(r'[ ]{2,}', ' ', text)
    # 4. Final safety replace any leftover \s+
    text = re.sub(r'\s+', ' ', text)
    return text
