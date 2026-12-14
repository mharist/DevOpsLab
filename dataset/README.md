# Research Dataset & Preprocessing (`OSS-forge/HumanVsAICode`)

- **Source Corpus:** [`OSS-forge/HumanVsAICode`](https://huggingface.co/datasets/OSS-forge/HumanVsAICode) (Zenodo DOI: `10.5281/zenodo.15423067`, License: `CC-BY-SA-4.0`)
- **Full Corpus Scale:** 507,044 paired tasks (285,249 Python; 221,795 Java; 2,028,176 total implementations across 16,928 repositories).
- **Why Sample Subset Here:** GitHub enforces a 100 MB per-file limit, so this directory provides a reproducible sample subset (`sample_tasks.json`), data dictionary, and preprocessing script (`preprocess.py`) that outputs the 54 canonical features (`sample_features.csv`).

## Raw Schema (`sample_tasks.json`)

| Column | Description |
| :--- | :--- |
| `hm_index` | Unique task identifier (`gp<digits>` for Python, `gj<digits>` for Java) used for zero-leakage `GroupShuffleSplit`. |
| `language` | Programming language (`python` or `java`). |
| `docstring` | Functional specification prompt. |
| `human_code` | Open-source human reference implementation. |
| `chatgpt_code` | Completion by `gpt-3.5-turbo`. |
| `dsc_code` | Completion by `DeepSeek-Coder-Instruct` (33B). |
| `qwen_code` | Completion by `Qwen2.5-Coder-Instruct` (32B). |

## Preprocessing Usage

```bash
python dataset/preprocess.py
```
Filters degenerate zero-LOC stubs and extracts all 54 canonical features (Volumetric: 16, Complexity: 8, Lexical: 14, Security Sinks: 16) into `dataset/sample_features.csv`.
