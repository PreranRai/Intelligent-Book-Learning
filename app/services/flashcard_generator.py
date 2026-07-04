import random
from transformers import pipeline
from typing import List, Dict

_qg_pipeline = None

def get_qg_pipeline():
    global _qg_pipeline
    if _qg_pipeline is None:
        print("Loading question generation pipeline...")
        # Use a small T5 model for lightweight generation
        _qg_pipeline = pipeline("text2text-generation", model="google/flan-t5-small", max_length=100)
    return _qg_pipeline

def generate_flashcards(text: str, num_cards: int = 5) -> List[Dict[str, str]]:
    generator = get_qg_pipeline()
    sentences = [s.strip() for s in text.split('.') if len(s.strip()) > 30]
    
    # Shuffle sentences to ensure different flashcards are generated on subsequent clicks
    if sentences:
        random.shuffle(sentences)
    
    flashcards = []
    
    # Process up to num_cards sentences
    for sent in sentences[:num_cards * 2]:
        if len(flashcards) >= num_cards:
            break
            
        prompt = f"Generate a question based on this sentence: {sent}"
        question_out = generator(prompt)[0]['generated_text']
        
        # Simple heuristic to extract the answer: the sentence itself acts as the context/answer
        prompt_ans = f"Answer the following question based on the text: '{sent}'. Question: {question_out}"
        answer_out = generator(prompt_ans)[0]['generated_text']
        
        if len(question_out) > 10 and len(answer_out) > 5:
            flashcards.append({"question": question_out, "answer": answer_out})
            
    return flashcards
