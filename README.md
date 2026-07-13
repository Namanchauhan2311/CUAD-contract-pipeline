# CUAD Contract Analysis Pipeline

An end-to-end pipeline that extracts key clauses and generates summaries from legal contracts using Google's Gemini API, built on the CUAD (Contract Understanding Atticus Dataset).

## Overview

This project processes 50 contracts from the CUAD dataset through the following stages:

1. Download contract PDFs from Hugging Face
2. Extract raw text from each PDF
3. Normalize the extracted text
4. Use Gemini to extract termination, confidentiality, and liability clauses
5. Use Gemini to generate a 100–150 word summary of each contract
6. Save results to JSON and CSV

![Pipeline flow diagram](docs/pipeline_diagram.png)

## Repository structure

```
cuad-contract-pipeline/
├── README.md
├── requirements.txt
├── docs/
│   └── pipeline_diagram.png
├── src/
│   ├── download_dataset.py      # downloads 50 contract PDFs from Hugging Face
│   ├── preprocess.py            # extracts and normalizes contract text
│   └── llm_pipeline.py          # runs clause extraction + summarization via Gemini
├── convert_to_csv.py            # converts final_results.json to CSV
└── output/
    ├── final_results.json
    └── final_results.csv
```

## Dataset

- **Source:** [CUAD – Contract Understanding Atticus Dataset](https://www.atticusprojectai.org/cuad)
- **Access method:** Hugging Face dataset `dvgodoy/CUAD_v1_Contract_Understanding_PDF`
- **Subset used:** 50 contracts, sampled with a fixed random seed for reproducibility

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Get a Gemini API key

Create a free key at [aistudio.google.com/apikey](https://aistudio.google.com/apikey).

### 3. Set your API key as an environment variable

**Windows (PowerShell):**

```powershell
$env:GOOGLE_API_KEY="your-key-here"
```

**Mac/Linux:**

```bash
export GOOGLE_API_KEY="your-key-here"
```

## Usage

Run the scripts in order:

```bash
python src/download_dataset.py    # downloads 50 contract PDFs
python src/preprocess.py          # extracts and normalizes text
python src/llm_pipeline.py        # runs clause extraction + summarization
python convert_to_csv.py          # converts final_results.json to CSV
```

Output is saved to `final_results.json` and `final_results.csv`, with the columns:

```
contract_id, summary, termination_clause, confidentiality_clause, liability_clause
```

## Approach

**Model choice:** Uses `gemini-3.1-flash-lite` — a lighter, faster model well-suited to structured extraction tasks like this one, rather than a heavier model that isn't needed for reliable clause-pulling.

**Prompt design:**

- Clause extraction uses `temperature=0` for deterministic, literal extraction, since this is a factual retrieval task rather than a creative one.
- Summarization uses `temperature=0.3` for slightly more natural prose while staying grounded in the source text.
- Both prompts explicitly instruct the model to return "Not found" rather than inventing clauses that aren't present in the contract, and both request strict JSON output for machine parseability.

**Reliability:** All API calls are wrapped in retry logic with exponential backoff to handle transient errors (rate limits, server overload) without failing the whole batch. Results are saved incrementally after each contract, and a completed run can be safely re-launched — it automatically skips contracts that already succeeded, only reprocessing failures.

## Known limitations

- Free-tier API rate limits mean a full 50-contract run can take several minutes due to built-in pacing between requests.
- Clause extraction is verbatim-based; contracts with unusual formatting or non-standard clause language may occasionally return "Not found" even when a relevant clause exists under different phrasing.

## Bonus features (not implemented)

Semantic search over clauses and few-shot prompting were considered out of scope for this submission given time constraints, but are natural extensions of this pipeline.
