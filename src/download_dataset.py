"""
download_dataset.py

Downloads a 50-contract subset of the CUAD (Contract Understanding Atticus
Dataset) from Hugging Face and saves each contract as a PDF file.

Usage:
    python src/download_dataset.py
"""

import base64
import os
from datasets import load_dataset

OUTPUT_DIR = "contracts_pdf"
SUBSET_SIZE = 50
RANDOM_SEED = 42


def download_contracts():
    print("Loading CUAD dataset from Hugging Face...")
    ds = load_dataset(
        "dvgodoy/CUAD_v1_Contract_Understanding_PDF", split="train"
    )
    print(f"Full dataset loaded: {len(ds)} contracts available")

    subset = ds.shuffle(seed=RANDOM_SEED).select(range(SUBSET_SIZE))
    print(f"Selected {len(subset)} contracts (seed={RANDOM_SEED})")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    saved_count = 0
    for row in subset:
        pdf_bytes = base64.b64decode(row["pdf_bytes_base64"])

        filename = row["file_name"].replace("/", "_").replace("\\", "_")
        if not filename.lower().endswith(".pdf"):
            filename += ".pdf"

        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, "wb") as f:
            f.write(pdf_bytes)

        saved_count += 1

    print(f"Done. Saved {saved_count} PDFs to '{OUTPUT_DIR}/'")


if __name__ == "__main__":
    download_contracts()