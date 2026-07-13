"""
preprocess.py

Extracts text from each contract PDF using PyMuPDF, normalizes the text
(collapses whitespace, strips control characters), and saves the results
to normalized_contracts.json for use by the LLM pipeline.

Usage:
    python src/preprocess.py
"""

import json
import os
import re

import fitz  # PyMuPDF

PDF_DIR = "contracts_pdf"
OUTPUT_FILE = "normalized_contracts.json"


def extract_text_from_pdfs(pdf_dir):
    raw_texts = {}

    for filename in os.listdir(pdf_dir):
        if not filename.lower().endswith(".pdf"):
            continue

        path = os.path.join(pdf_dir, filename)
        doc = fitz.open(path)

        full_text = ""
        for page in doc:
            full_text += page.get_text()
        doc.close()

        raw_texts[filename] = full_text

    return raw_texts


def normalize_text(text):
    text = re.sub(r"\n+", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"[\x00-\x1f\x7f]", " ", text)
    return text.strip()


def main():
    print(f"Extracting text from PDFs in '{PDF_DIR}/'...")
    raw_texts = extract_text_from_pdfs(PDF_DIR)
    print(f"Extracted text from {len(raw_texts)} contracts")

    print("Normalizing text...")
    normalized_texts = {
        filename: normalize_text(text) for filename, text in raw_texts.items()
    }

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(normalized_texts, f, ensure_ascii=False, indent=2)

    print(f"Done. Saved normalized text to '{OUTPUT_FILE}'")


if __name__ == "__main__":
    main()