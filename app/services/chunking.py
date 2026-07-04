from typing import List

def chunk_text(text: str, chunk_size: int = 200, overlap: int = 40) -> List[str]:
    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    words = text.split()
    step = chunk_size - overlap
    chunks = []

    for i in range(0, len(words), step):
        chunk_words = words[i:i + chunk_size]
        if len(chunk_words) < 40 and i > 0:
            # Skip very small chunks at the end
            continue
        chunk = " ".join(chunk_words)
        chunks.append(chunk)

    return chunks
