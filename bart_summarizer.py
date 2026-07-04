import re
import torch
from typing import List
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from tqdm import tqdm

# =========================================================
# DEVICE CONFIGURATION
# =========================================================
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# =========================================================
# MODEL CONFIGURATION
# =========================================================
MODEL_NAME = "facebook/bart-large-cnn"

print("Loading model...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

if torch.cuda.is_available():
    model = model.half()

model = model.to(DEVICE)

print("Model loaded on:", DEVICE)

# =========================================================
# PREPROCESSING
# =========================================================
def preprocess_text(text: str) -> str:

    text = text.strip()

    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'[ ]{2,}', ' ', text)
    text = re.sub(r'\s+', ' ', text)

    return text


# =========================================================
# CHUNKING
# =========================================================
def overlapping_word_chunking(
    text: str,
    chunk_size: int,
    overlap: int
) -> List[str]:

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    words = text.split()

    step = chunk_size - overlap
    chunks = []

    for i in range(0, len(words), step):

        chunk_words = words[i:i + chunk_size]

        if len(chunk_words) < 40:
            continue

        chunk = " ".join(chunk_words)

        chunks.append(chunk)

    print(f"\nTotal chunks created: {len(chunks)}")

    return chunks


# =========================================================
# SUMMARY STYLE CONFIG
# =========================================================
def get_generation_params(style: str):

    styles = {

        "short": {
            "max_length": 60,
            "min_length": 20
        },

        "medium": {
            "max_length": 120,
            "min_length": 40
        },

        "detailed": {
            "max_length": 200,
            "min_length": 80
        }
    }

    return styles.get(style, styles["medium"])


# =========================================================
# BATCH SUMMARIZATION
# =========================================================
def summarize_chunks(
    chunks: List[str],
    style: str,
    batch_size: int = 4
) -> List[str]:

    params = get_generation_params(style)

    summaries = []

    for i in tqdm(range(0, len(chunks), batch_size)):

        batch = chunks[i:i + batch_size]

        inputs = tokenizer(
            batch,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=1024
        ).to(DEVICE)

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

        decoded = tokenizer.batch_decode(
            outputs,
            skip_special_tokens=True
        )

        summaries.extend(decoded)

    return summaries


# =========================================================
# FINAL SUMMARY
# =========================================================
def combine_summaries(
    summaries: List[str],
    style: str
) -> str:

    combined_text = " ".join(summaries)

    params = get_generation_params(style)

    inputs = tokenizer(
        combined_text,
        return_tensors="pt",
        truncation=True,
        max_length=1024
    ).to(DEVICE)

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

    final_summary = tokenizer.decode(
        final_ids[0],
        skip_special_tokens=True
    )

    return final_summary


# =========================================================
# MAIN PIPELINE
# =========================================================
def summarize_book(
    text: str,
    chunk_size: int = 200,
    overlap: int = 40,
    style: str = "medium"
) -> str:

    print("\nPreprocessing text...")
    clean_text = preprocess_text(text)

    print("Chunking text...")
    chunks = overlapping_word_chunking(
        clean_text,
        chunk_size,
        overlap
    )

    print("\nSummarizing chunks...")
    summaries = summarize_chunks(
        chunks,
        style
    )

    print("\nGenerating final summary...")
    final_summary = combine_summaries(
        summaries,
        style
    )

    return final_summary


# =========================================================
# USER INTERFACE
# =========================================================
if __name__ == "__main__":

    print("\n========== BOOK SUMMARIZER ==========\n")

    print("1. Paste text")
    print("2. Load .txt file")

    choice = input("\nChoice: ")

    if choice == "1":

        print("\nPaste text (type END when finished)\n")

        lines = []

        while True:

            line = input()

            if line.strip() == "END":
                break

            lines.append(line)

        raw_text = "\n".join(lines)

    elif choice == "2":

        path = input("\nEnter file path: ")

        with open(path, "r", encoding="utf-8") as f:
            raw_text = f.read()

    else:
        print("Invalid option")
        exit()

    print("\nSummary Style:")
    print("1 Short")
    print("2 Medium")
    print("3 Detailed")

    style_choice = input("Choice: ")

    style_map = {
        "1": "short",
        "2": "medium",
        "3": "detailed"
    }

    style = style_map.get(style_choice, "medium")

    summary = summarize_book(
        raw_text,
        chunk_size=200,
        overlap=40,
        style=style
    )

    print("\n========== FINAL SUMMARY ==========\n")
    print(summary)
