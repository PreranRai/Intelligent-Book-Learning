from app.services.flashcard_generator import generate_flashcards
from typing import List, Dict

def generate_qa_pairs(text: str, num_pairs: int = 10) -> List[Dict[str, str]]:
    # Q&A pairs can use the same logic as flashcards but generate more pairs.
    # We can fetch chunks of text to get diverse questions scattered across the book.
    
    # Simple reuse of the flashcard logic for now.
    return generate_flashcards(text, num_cards=num_pairs)
