import json
import csv

with open("final_results.json", "r", encoding="utf-8") as f:
    results = json.load(f)

fieldnames = ["contract_id", "summary", "termination_clause", "confidentiality_clause", "liability_clause"]

with open("final_results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for row in results:
        writer.writerow(row)

print(f"Converted {len(results)} records to final_results.csv")
