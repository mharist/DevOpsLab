"""
Reproducible preprocessing script for OSS-forge/HumanVsAICode sample tasks.
Filters degenerate zero-LOC stubs and extracts the 54 canonical features.
"""

import csv
import json
import os
import sys

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT_DIR)

from backend.feature_extractor import CodeFeatureExtractor

SOURCES = [
    ("human", "human_code"),
    ("chatgpt", "chatgpt_code"),
    ("deepseek", "dsc_code"),
    ("qwen", "qwen_code"),
]


def main() -> None:
    input_path = os.path.join(os.path.dirname(__file__), "sample_tasks.json")
    output_path = os.path.join(os.path.dirname(__file__), "sample_features.csv")

    with open(input_path, encoding="utf-8") as f:
        tasks = json.load(f)

    rows = []
    for task in tasks:
        hm_index = task["hm_index"]
        language = task["language"]
        for source_name, field in SOURCES:
            code = (task.get(field) or "").strip()
            if not code or code == "pass":
                continue
            feats = CodeFeatureExtractor.extract(code, language)
            row = {"hm_index": hm_index, "language": language, "source": source_name}
            row.update(feats)
            rows.append(row)

    if not rows:
        raise RuntimeError("No valid rows extracted.")

    fieldnames = list(rows[0].keys())
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} feature rows ({len(fieldnames) - 3} features each) to {output_path}")


if __name__ == "__main__":
    main()
