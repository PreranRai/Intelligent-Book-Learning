import torch
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from typing import List

# Use CPU or GPU
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
MODEL_NAME = "sshleifer/distilbart-cnn-12-6"

# Lazy loading of model to avoid blocking on simple imports
_tokenizer = None
_model = None

def get_model_and_tokenizer():
    global _tokenizer, _model
    if _model is None or _tokenizer is None:
        print("Loading summarization model...")
        _tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
        _model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
        if torch.cuda.is_available():
            _model = _model.half()
        _model = _model.to(DEVICE)
        print("Model loaded.")
    return _model, _tokenizer

def get_generation_params(style: str):
    styles = {
        "short": {"max_length": 60, "min_length": 20},
        "medium": {"max_length": 120, "min_length": 40},
        "detailed": {"max_length": 200, "min_length": 80}
    }
    return styles.get(style, styles["medium"])

def summarize_chunks(chunks: List[str], style: str, batch_size: int = 1) -> List[str]:
    model, tokenizer = get_model_and_tokenizer()
    params = get_generation_params(style)
    summaries = []
    
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i:i + batch_size]
        inputs = tokenizer(batch, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(DEVICE)
        with torch.no_grad():
            outputs = model.generate(
                inputs["input_ids"],
                attention_mask=inputs["attention_mask"],
                max_length=params["max_length"],
                min_length=params["min_length"],
                num_beams=4,
                length_penalty=2.0,
                no_repeat_ngram_size=3,
                early_stopping=True
            )
        decoded = tokenizer.batch_decode(outputs, skip_special_tokens=True)
        summaries.extend(decoded)
        
    return summaries

def summarize_combined(combined_text: str, style: str) -> str:
    model, tokenizer = get_model_and_tokenizer()
    params = get_generation_params(style)
    inputs = tokenizer(combined_text, return_tensors="pt", truncation=True, max_length=1024).to(DEVICE)
    with torch.no_grad():
        final_ids = model.generate(
            inputs["input_ids"],
            max_length=params["max_length"] + 40,
            min_length=params["min_length"] + 20,
            num_beams=6,
            length_penalty=2.0,
            no_repeat_ngram_size=3,
            early_stopping=True
        )
    return tokenizer.decode(final_ids[0], skip_special_tokens=True)
