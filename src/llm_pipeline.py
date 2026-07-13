"""
llm_pipeline.py

Runs LLM-based clause extraction and summarization over every contract in
normalized_contracts.json, using Google's Gemini API. Saves results
incrementally to final_results.json, and automatically skips any contracts
that already succeeded on a previous run.

Requires the GOOGLE_API_KEY environment variable to be set.

Usage:
    python src/llm_pipeline.py
"""

import json
import os
import time

from google import genai

INPUT_FILE = "normalized_contracts.json"
OUTPUT_FILE = "final_results.json"
MODEL_NAME = "gemini-3.1-flash-lite"
SLEEP_BETWEEN_CONTRACTS = 6

client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])

EXTRACTION_PROMPT = """You are a legal contract analyst. Read the contract text below and extract three specific clause types.

For each clause type, extract the relevant text verbatim from the contract if present. If a clause type is not present in the contract, respond with "Not found" for that field.

Clause types to extract:
1. Termination conditions - clauses describing how/when the agreement can be terminated by either party.
2. Confidentiality clauses - clauses about non-disclosure, confidential information handling.
3. Liability clauses - clauses about limitation of liability, indemnification, or damages.

Respond ONLY with valid JSON in this exact format, no other text:
{{
  "termination_clause": "...",
  "confidentiality_clause": "...",
  "liability_clause": "..."
}}

Contract text:
{contract_text}
"""

SUMMARY_PROMPT = """You are a legal contract analyst. Read the contract text below and write a concise summary between 100 and 150 words.

Your summary must cover:
1. The purpose of the agreement.
2. The key obligations of each party.
3. Any notable risks or penalties.

Write in plain, clear English. Do not use bullet points. Do not include a title or heading. Respond with only the summary text, nothing else.

Contract text:
{contract_text}
"""


def extract_clauses(contract_text, max_retries=4):
    prompt = EXTRACTION_PROMPT.format(contract_text=contract_text)

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt,
                config={"temperature": 0.3},
            )
            raw_output = response.text.strip()
            raw_output = raw_output.replace("```json", "").replace("```", "").strip()
            return json.loads(raw_output)

        except json.JSONDecodeError:
            return {
                "termination_clause": "PARSE_ERROR",
                "confidentiality_clause": "PARSE_ERROR",
                "liability_clause": "PARSE_ERROR",
            }

        except Exception as e:
            wait_time = 10 * (attempt + 1)
            print(f"  Attempt {attempt + 1} failed: {e}")
            time.sleep(wait_time)

    return {
        "termination_clause": "API_ERROR",
        "confidentiality_clause": "API_ERROR",
        "liability_clause": "API_ERROR",
    }


def summarize_contract(contract_text, max_retries=4):
    prompt = SUMMARY_PROMPT.format(contract_text=contract_text)

    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model="gemini-3.1-flash-lite",
                contents=prompt,
                config={"temperature": 0.3},
            )
            return response.text.strip()

        except Exception as e:
            wait_time = 10 * (attempt + 1)
            print(f"  Summary attempt {attempt + 1} failed: {e}")
            time.sleep(wait_time)

    return "SUMMARY_ERROR"


def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        normalized_texts = json.load(f)

    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
            results = json.load(f)
    else:
        results = []

    already_done = {
        r["contract_id"] for r in results if r.get("summary") not in ("SUMMARY_ERROR", None)
    }

    for filename, text in normalized_texts.items():
        if filename in already_done:
            continue

        print(f"Processing: {filename}")

        clauses = extract_clauses(text)
        summary = summarize_contract(text)

        record = {
            "contract_id": filename,
            "summary": summary,
            "termination_clause": clauses.get("termination_clause", "ERROR"),
            "confidentiality_clause": clauses.get("confidentiality_clause", "ERROR"),
            "liability_clause": clauses.get("liability_clause", "ERROR"),
        }

        results = [r for r in results if r["contract_id"] != filename]
        results.append(record)

        with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
            json.dump(results, f, indent=2, ensure_ascii=False)

        time.sleep(SLEEP_BETWEEN_CONTRACTS)

    print(f"\nDone. Total contracts in '{OUTPUT_FILE}': {len(results)}")


if __name__ == "__main__":
    main()