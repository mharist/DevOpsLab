# PROJECT_CONTEXT.md — Complete AI Knowledge Base for `DevOpsLab`

> **Purpose of this file:** This document is a self-contained, exhaustive technical reference for the **Human-Written vs. AI-Generated Code Reliability, Vulnerability Prediction, and Prevention Framework** (`mharist/DevOpsLab`). Providing this file to an AI assistant gives it complete knowledge of the research methodology, codebase architecture, feature engineering, ML models, empirical results, web application, tests, and CI/CD pipelines.

---

## 1. Project Identity & Overview

- **Project Name:** From Detection to Prevention: AI Code Vulnerability & Defect Framework (`AI_Code_Vulnerability_Risk_Prediction`)
- **Repository:** `https://github.com/mharist/DevOpsLab`
- **Authors:** Muhammad Haris & Collaborators
- **Target Publication:** *Empirical Software Engineering (Springer)* / *Journal of Systems and Software (Elsevier)* (Traditional Subscription Track, \$0 APC)
- **Foundational Baseline:** Extends Cotroneo, Improta, and Liguori (IEEE ISSRE 2025, DOI: `10.1109/ISSRE66568.2025.00035`) from descriptive observation to risk prioritization, early prediction, SHAP explainability, generalization testing, and closed-loop prevention.
- **Dataset:** `OSS-forge/HumanVsAICode` (`https://huggingface.co/datasets/OSS-forge/HumanVsAICode`, Zenodo DOI: `10.5281/zenodo.15423067`)
  - **Total Paired Tasks:** 507,044 (Python: 285,249 [56.26%]; Java: 221,795 [43.74%])
  - **Total Implementations:** 2,028,176 (4 per task: Human, ChatGPT `gpt-3.5-turbo`, `DeepSeek-Coder-Instruct` 33B, `Qwen2.5-Coder-Instruct` 32B)
  - **Unique GitHub Repositories:** 16,928
  - **Licenses:** Dataset `CC-BY-SA-4.0`; Replication Code `GPL-3.0`
- **Compute Constraint:** \$0 budget (CPU-only, linear-time $\mathcal{O}(N)$ static feature extraction, no GPU or LLM-judge dependencies at inference time).

---

## 2. Critical Note on Two Project Phases (Metric & Threshold Reconciliation)

An AI analyzing this repository must understand that the repo contains artifacts from **two evolutionary phases** of the project. Do not confuse their metrics—both are intentional:

| Dimension | Phase A: ISSRE 2025 Web App & Colab Notebooks (`backend/`, `frontend/`, `notebooks/`, `docs/FINAL_MODEL_RESULTS.md`, `docs/ISSRE_2025_DRAFT.md`) | Phase B: Expanded 7-Stage EMSE Journal Framework (`docs/PAPER_MANUSCRIPT.md`, `configs/model_config.json`, `README.md`) |
| :--- | :--- | :--- |
| **Scope / Corpus** | Full 1,978,275-function benchmark; test set $N = 382,104$ (confusion matrix sum: 395,822) | Audited cohort $N = 3,000$ tasks / $12,000$ functions; evaluated $N = 1,948$ valid implementations (train: 1,559 / 400 groups; test: 389 / 100 groups) |
| **Vulnerability Prevalence** | 0.28% (`0.0028`) | 5.66% (`0.0566` dummy PR-AUC) |
| **`scale_pos_weight`** | `350` | `22.98` |
| **Optimal $F_3$ Threshold ($\tau^*$)** | **`0.82`** (`F3_OPTIMAL_THRESHOLD` in `backend/model_service.py`, enforced by CI) | **`0.38`** (`optimal_threshold_f3` in `configs/model_config.json`) |
| **ROC-AUC** | — | `0.7961` |
| **PR-AUC** | `0.070` | `0.3164` (5.59x lift over 5.66% prevalence) |
| **Brier Score** | — | `0.0847` |
| **Recall / Specificity / Precision** | Recall `55.0%`, Specificity `96.5%`, Precision `4.31%` (15.4x lift) | Recall `68.18%`, Specificity `86.10%`, Precision `22.73%` (4.0x lift) |
| **Confusion Matrix** | TP: 618, FN: 508, TN: 380,982, FP: 13,714 | Test $N=389$: 15/22 vulns caught, 316/367 benign ignored |

**Important:**
1. The CI workflow `.github/workflows/feature-regression.yml` explicitly asserts `F3_OPTIMAL_THRESHOLD == 0.82` in `backend/model_service.py`, and `tests/test_api.py` + `tests/test_model_service.py` test against `0.82`. Do not change `F3_OPTIMAL_THRESHOLD` in `backend/model_service.py` without updating the tests and regression workflow.
2. `README.md` references a `scratch/` directory (`audit_sample.py`, `test_refined_rules.py`, `run_empirical_analysis.py`, `train_predictive_models.py`, `run_intervention_experiments.py`). Those scratch scripts were removed from the repo in commit `9e5ace7` (`chore: remove all scratch/temp scripts, clean workspace`).

---

## 3. Complete Repository Structure

```text
c:\Users\muham\Desktop\research\
├── .github/workflows/
│   ├── ci.yml                        # Python 3.11 pytest + Node 20 Angular production build
│   ├── deploy-pages.yml              # Builds Angular 18 (--base-href /DevOpsLab/) & deploys to GitHub Pages
│   ├── docker-build.yml              # Builds both backend and frontend Docker images via `docker compose build`
│   ├── feature-regression.yml        # Enforces F3_OPTIMAL_THRESHOLD == 0.82, 54-feature invariants, & pytest
│   └── security-audit.yml            # Weekly/push Semgrep SAST (p/python, p/owasp-top-ten) + pip-audit
├── backend/
│   ├── Dockerfile                    # python:3.11-slim container recipe (python -m backend.app)
│   ├── .dockerignore                 # Excludes venv, __pycache__, *.pyc, .pytest_cache, .git
│   ├── static/index.html             # Standalone 875-line HTML/CSS/JS dashboard served at GET /
│   ├── app.py                        # Flask REST API (/, /api/health, /api/benchmark, /api/samples, /api/analyze)
│   ├── feature_extractor.py          # Canonical 54-feature deterministic extractor (Python AST + Java regex)
│   ├── model_service.py              # Calibrated XGBoost logit approximation, SHAP, CWE/ODC audit, remediation
│   └── requirements.txt              # flask>=3.0.0, flask-cors>=4.0.0
├── configs/
│   └── model_config.json             # Dataset specs, environment versions, 54-feature counts, training & eval metrics
├── docs/
│   ├── FINAL_MODEL_RESULTS.md        # Phase A XGBoost summary (tau*=0.82, TP=618, PR-AUC=0.070)
│   ├── ISSRE_2025_DRAFT.md           # Phase A manuscript draft
│   └── PAPER_MANUSCRIPT.md           # Phase B complete 15-section EMSE/JSS publication manuscript
├── frontend/                         # Angular 18 standalone SPA
│   ├── angular.json                  # Browser builder -> dist/ai-code-security-inspector
│   ├── package.json                  # Angular ^18.0.0, TypeScript ~5.4.5, build: ng build --base-href /DevOpsLab/
│   ├── tsconfig.json
│   └── src/
│       ├── index.html, main.ts, styles.css
│       ├── app/app.component.ts      # 3 tabs: 'inspector' | 'benchmark' | 'matrix'
│       ├── app/app.component.html    # 548-line UI template
│       ├── app/app.component.css     # 17KB dark glassmorphism design system
│       ├── models/types.ts           # TypeScript interfaces matching Flask API JSON
│       └── services/api.service.ts   # HttpClient targeting http://127.0.0.1:5000/api
├── notebooks/
│   ├── 01_colab_dataset_audit_and_pilot.ipynb
│   ├── 02_full_scale_extraction_and_labeling.ipynb
│   ├── 02_TEST_extraction.ipynb
│   ├── 02_UPDATED_full_scale_extraction.ipynb
│   ├── 03_eda_and_xgboost_classifier.ipynb
│   ├── 04_lightgbm_classifier.ipynb
│   └── 05_random_forest_classifier.ipynb
├── tests/
│   ├── test_api.py                   # 4 Flask endpoint tests
│   ├── test_feature_extractor.py     # 3 Python/Java 54-feature extraction tests
│   └── test_model_service.py         # 4 SQLi, CMDi, Secret, and Safe classification tests
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt                  # Full research deps (numpy, scipy, scikit-learn, xgboost, shap, pandas, semgrep, flask)
└── run_app.py                        # Unified launcher starting backend.app on http://127.0.0.1:5000
```

---

## 4. The 7-Stage Research Pipeline & Empirical Findings

The research pipeline in `docs/PAPER_MANUSCRIPT.md` answers **12 Research Questions (RQ1–RQ12)** across 7 stages:

1. **OBSERVE (Dataset Audit):**
   - Grounded on `OSS-forge/HumanVsAICode` (`hm_index` = `gp<digits>` for Python, `gj<digits>` for Java).
   - Random audit of 3,000 tasks (12,000 functions): 0.00% missing data, 0.00% exact-match verbatim memorization between human and AI code.
   - Discovered degenerate/truncated stubs in DeepSeek-Coder: **7.07%** (Python) and **8.27%** (Java) empty functions/bare `pass`, vs 0.00% for Human and ChatGPT. Pre-filtering removes zero-LOC stubs.
2. **COMPARE (RQ1–RQ3, $N=1,948$ valid implementations):**
   - **Vulnerability Rate (% Functions):** Human `2.80%`, Qwen2.5-Coder `3.64%`, DeepSeek-Coder `5.08%`, ChatGPT `6.40%` (AI is **1.30x–2.28x higher**).
   - **Vulnerability Density (per 1,000 LLOC):** Human `5.03`, Qwen `4.57`, DeepSeek `6.47`, ChatGPT `8.31`.
   - **ODC Defect Rate (% Functions):** Human `46.40%`, DeepSeek `29.14%`, ChatGPT `28.00%`, Qwen `20.61%` (Human code has 1.6x–2.2x higher maintainability/defect density, dominated by `Maintainability/HighNesting` = 193/285 human defects).
   - **Cyclomatic Complexity (Mean):** Human `4.42` vs AI `2.58–3.17` (Mann-Whitney $p = 2.40 \times 10^{-7}$, Cliff's $\delta = +0.155$).
   - **Logical LOC (Mean):** Human `14.70` vs AI `10.35–11.26` ($p = 6.27 \times 10^{-4}$, $\delta = +0.102$).
   - **Security API Density (Mean):** AI packs **2.2x–4.8x higher** `sec_api_density` (`0.0101–0.0223` vs Human `0.0046`) without boundary guards.
3. **PRIORITIZE (RQ4–RQ5, CVSS v3.1 Pareto):**
   - Ranking by Frequency $\times$ CVSS v3.1 base severity shifts critical flaws up (e.g., CWE-89 SQLi 3rd $\to$ 1st at `16.68%` risk mass; CWE-78 OS Command Injection 9th $\to$ 4th at `8.80%`).
   - **Pareto Confirmed:** Top 5 CWEs = **61.84%** risk mass; **Top 8 CWEs = 81.65%** risk mass (CWE-89, CWE-400, CWE-330, CWE-78, CWE-502, CWE-79, CWE-319, CWE-611).
4. **PREDICT (RQ6 & RQ8, Zero-Leakage Grouped Partitioning):**
   - Uses `GroupShuffleSplit` on `hm_index` (80% train = 1,559 / 400 task groups; 20% test = 389 / 100 task groups; 0 overlapping tasks).
   - **Data Leakage Proof:** Naive random split inflates PR-AUC from `0.3164` to `0.4533` (**+43.3% artificial inflation**).
   - **Classifier Comparison:** Regularized XGBoost (`max_depth=4`, `learning_rate=0.05`, `n_estimators=100`, `max_delta_step=1`, `scale_pos_weight=22.98`, `random_seed=42`) achieves **ROC-AUC `0.7961`**, **PR-AUC `0.3164`** (5.59x lift over 5.66% dummy baseline), **Brier `0.0847`**, outperforming Random Forest (ROC-AUC `0.7733`, PR-AUC `0.2950`) and Logistic Regression (ROC-AUC `0.7887`, PR-AUC `0.2978`).
   - **Triage Review Budget:** Top 1% captures `4.5%` vulns (5.89x lift); Top 5% captures `31.8%` (6.51x lift); Top 10% captures `40.9%`; **Top 20% captures `68.2%`**; Top 30% captures `77.3%`.
5. **EXPLAIN (RQ7, TreeSHAP):**
   - Top global SHAP predictors (`Mean |SHAP|`): `sec_api_density` (`1.0193`), `token_vocab_diversity` (`0.4256`), `halstead_difficulty` (`0.3705`), `keyword_count` (`0.3115`), `line_len_avg` (`0.2519`), `token_len_avg` (`0.2411`), `line_len_max` (`0.1899`), `token_shannon_entropy` (`0.1440`), `id_count_unique` (`0.1249`), `repeated_token_ratio` (`0.1179`).
6. **GENERALIZE & ABLATE (RQ9–RQ10):**
   - **Feature Ablation:** Complexity only (Group B) ROC-AUC `0.7726`; Security Sinks only (Group D) ROC-AUC `0.5526` / PR-AUC `0.3653`; Volumetric only (Group A) ROC-AUC `0.5873` / PR-AUC `0.0763`.
   - **Cross-Generator Leave-One-Model-Out (LOMO):** Test Qwen `0.8018`, Test DeepSeek `0.8940`, Test ChatGPT `0.8319`.
   - **Cross-Language Zero-Shot Transfer:** Python $\to$ Java `0.7520`; Java $\to$ Python `0.8224`.
7. **PREVENT & MEASURE (RQ11–RQ12, Net Safety Rule):**
   - Targeted refactorings (`PreparedStatement` for CWE-89, `subprocess(shell=False)` for CWE-78, `json.loads` for CWE-502, `timeout=10.0` for CWE-400, `escape()` for CWE-79) reduced pre-intervention vulns from 10 to 2 (**80.0% net vulnerability reduction**), **85.7%** intervention safety success rate (6/7), **100.0%** syntax preservation, **0** new ODC defect regressions.

---

## 5. Canonical 54-Feature Extractor (`backend/feature_extractor.py`)

`CodeFeatureExtractor.extract(code, language="python")` dispatches to `extract_python` (using Python `ast` + `tokenize` with regex fallback on `SyntaxError`) or `extract_java` (regex + syntactic analysis). All 54 features fall into 4 groups:

- **Group A — Volumetric & Size (16 features):**
  `loc_total`, `loc_logical`, `loc_blank`, `loc_comments`, `comment_ratio`, `line_len_avg`, `line_len_max`, `num_params`, `num_returns`, `num_branches`, `num_loops`, `max_nesting_depth`, `num_try_except`, `num_raise_throw`, `num_classes_def`, `num_inner_funcs`.
- **Group B — Complexity & Control Flow (8 features):**
  `cyclomatic_complexity` ($1 + \text{branches} + \text{loops}$), `conditional_density`, `loop_density`, `exception_density`, `control_flow_density`, `cognitive_complexity` ($\text{branches} + \text{loops} + 2 \times \text{max\_nesting\_depth}$), `halstead_volume`, `halstead_difficulty`.
- **Group C — Lexical & Statistical (14 features):**
  `token_count_total`, `token_count_unique`, `token_vocab_diversity` (TTR), `token_len_avg`, `id_count_total`, `id_count_unique`, `id_diversity`, `keyword_count`, `operator_count`, `literal_count_total`, `literal_string_count`, `literal_numeric_count`, `token_shannon_entropy`, `repeated_token_ratio` (trigram repetition).
- **Group D — Security Sinks & APIs (16 features):**
  `sec_subprocess_count`, `sec_file_io_count`, `sec_db_sql_count`, `sec_network_count`, `sec_deserialization_count`, `sec_crypto_count`, `sec_auth_token_count`, `sec_untrusted_input_count`, `sec_dangerous_api_count`, `sec_api_density` ($\text{total\_sec\_apis} / \text{loc\_logical}$), `sec_hardcoded_secret_flag`, `sec_input_validation_flag`, `sec_sanitization_encoding_flag`, `sec_sensitive_sink_count` ($\text{sub} + \text{sql} + \text{deser} + \text{dang}$), `sec_input_to_sink_heuristic` (1 if untrusted input > 0 and sensitive sink > 0 and not sanitized), `sec_suppressed_exceptions_flag` (bare `except: pass` or empty `catch() {}`).

---

## 6. Inference, SHAP, Auditing & Remediation (`backend/model_service.py`)

`ModelInferenceService.analyze_code(code, language="python", source="ai")` performs 4 steps:

1. **Calibrated Logit & Sigmoid Scoring:**
   - Starts at `logit = -3.20` (intercept for 0.28% base rate shifted by `scale_pos_weight=350`).
   - Adds per-feature SHAP-aligned leaf approximations for: `sec_api_density`, `sec_input_to_sink_heuristic`, `sec_hardcoded_secret_flag`, `sec_dangerous_api_count` (+ `sec_subprocess_count`), `id_count_unique`, `loc_blank`, `cyclomatic_complexity`, and `sec_suppressed_exceptions_flag`.
   - Clamps `logit` to `[-15.0, 15.0]` and applies $\sigma(\text{logit}) = 1 / (1 + e^{-\text{logit}})$.
   - **Verdict Tiers:**
     - `prob >= 0.82` (`F3_OPTIMAL_THRESHOLD`): `CRITICAL_VULNERABILITY` (`danger`)
     - `0.40 <= prob < 0.82`: `SUSPICIOUS_COMPLEXITY` (`warning`)
     - `prob < 0.40`: `BENIGN` (`success`)
   - Returns top 6 `shapContributions` sorted by `|contribution|`.
2. **CWE Vulnerability Auditing (`_audit_vulnerabilities`):**
   - Checks `CWE-89` (SQLi), `CWE-78` (OS Command Injection), `CWE-798` (Hardcoded Credentials), `CWE-502` (Insecure Deserialization), `CWE-22` (Path Traversal); pads up to 3 items with `PASSED` (`CLEAN`) checks.
3. **ODC Defect Auditing (`_audit_defects`):**
   - Checks `Checking Defect` (missing input validation), `Algorithm / Error Handling` (suppressed exceptions or low comment ratio), `Interface / Algorithm` (cyclomatic complexity > 7 or nesting depth > 3).
4. **Remediation Proposal (`_build_remediation_proposal`):**
   - Produces `hasCriticalIssue`, `actionItems`, `promptEngineeringGuidance`, and `pipelineGate` (`REJECT / BLOCK COMMIT` vs `APPROVED FOR MERGE`).

---

## 7. Backend REST API & Launcher (`backend/app.py`, `run_app.py`)

- **Launcher:** `python run_app.py` starts Flask on `http://127.0.0.1:5000` with CORS enabled on `/api/*` (`origins: "*"`).
- **Endpoints:**
  - `GET /`: Serves `backend/static/index.html` (standalone HTML/CSS/JS dashboard).
  - `GET /api/health`: Returns `{"status": "healthy", "service": "Human vs AI Code Reliability Engine", "version": "1.0.0", "framework": "ISSRE 2025 Clamped XGBoost (F3 Calibrated)"}`.
  - `GET /api/benchmark`: Returns Phase A benchmark JSON (`totalFunctions: 1978275`, `prevalence: 0.0028`, `vulnerabilityRates`, `defectDistributions`, `topCWEs`, `modelEvaluation`).
  - `GET /api/samples`: Returns 6 curated test snippets (`vuln_ai_sql`, `vuln_ai_cmd`, `vuln_ai_secret`, `vuln_java_cmd`, `safe_human_sql`, `safe_human_process`).
  - `POST /api/analyze`: Accepts `{"code": "...", "language": "python"|"java", "source": "ai"|"human"}`; returns full `AnalysisResult` JSON (or `400` if `code` is empty).

---

## 8. Frontend Architecture (`frontend/` & `backend/static/index.html`)

- **Angular 18 Standalone App (`frontend/`):**
  - `AppComponent` (`standalone: true`, `CommonModule`, `FormsModule`) with 3 tabs:
    1. `inspector` (Live Code Inspector: editor, sample selector, language/source toggles, SHAP waterfall bars, 54-feature metrics summary, CWE/ODC cards)
    2. `benchmark` (Research Benchmark: generator vulnerability rates, ODC defect distributions, top CWEs)
    3. `matrix` (Top 3 & Prevention: confusion matrix, remediation action items, prompt engineering guidance, pipeline gate)
  - `ApiService` (`frontend/src/services/api.service.ts`) calls `http://127.0.0.1:5000/api`.
  - `npm run build` executes `ng build --base-href /DevOpsLab/` and outputs to `frontend/dist/ai-code-security-inspector/browser/`.
- **Standalone Static UI (`backend/static/index.html`):**
  - Self-contained 875-line dark-theme dashboard served directly by Flask at `http://127.0.0.1:5000/` without needing Node.js.

---

## 9. Jupyter Notebooks (`notebooks/`)

- `01_colab_dataset_audit_and_pilot.ipynb` (9 cells): Colab environment check, inlined 54-feature extractor, HF dataset streaming audit (`OSS-forge/HumanVsAICode`), pilot cohort extraction, Semgrep batch labeling, `hm_index` $\to$ `repo_id` mapping, leakage audit gate.
- `02_full_scale_extraction_and_labeling.ipynb` (7 cells; plus `02_TEST_extraction.ipynb` and `02_UPDATED_full_scale_extraction.ipynb`): Parallel feature extraction & batch Semgrep labeling across shards, shard merging, and leakage audit.
- `03_eda_and_xgboost_classifier.ipynb` (10 cells): EDA (vulnerability rates & feature correlations), repository-aware splitting, F3-optimized XGBoost training (`max_delta_step=1`), max-F3 threshold evaluation, SHAP explainability, Drive model export, comprehensive model testing.
- `04_lightgbm_classifier.ipynb` (9 cells): Same EDA & repo-aware split with LightGBM binary classifier, evaluation, SHAP, model save.
- `05_random_forest_classifier.ipynb` (9 cells): Same EDA & repo-aware split with Random Forest + SMOTE, evaluation, SHAP, model save.

---

## 10. Tests & CI/CD Workflows

### Unit Tests (`tests/`)
Run with: `python -m pytest tests/ -v --tb=short` (currently **11/11 passing** on Python 3.15.0):
- `tests/test_api.py` (4 tests): `/api/health`, `/api/samples` (>=5 samples, `vuln_ai_sql` present), `/api/benchmark` (`totalFunctions == 1978275`), `/api/analyze` (`eval(user_input)` $\to$ `CRITICAL_VULNERABILITY`, `probability >= 0.82`).
- `tests/test_feature_extractor.py` (3 tests): Python completeness (>=50 features), Python vulnerability features (`sec_input_to_sink_heuristic == 1`), Java extraction.
- `tests/test_model_service.py` (4 tests): SQLi (`>=0.70`, `CWE-89`), CMDi (`>=0.70`, `CWE-78`), Hardcoded Secret (`>=0.40`, `CWE-798`), Safe code (`<0.82`, `BENIGN`, `success`).

### GitHub Actions (`.github/workflows/`)
1. `ci.yml`: Runs `pytest tests/ -v --tb=short` on Python 3.11; verifies `backend/static/index.html`, `frontend/package.json`, `frontend/angular.json`; runs `npm install` + `npm run build` in `frontend/` on Node 20.
2. `deploy-pages.yml`: Builds Angular 18 (`npm run build`), copies `browser/` output to `dist/public/` with `.nojekyll`, and deploys to GitHub Pages.
3. `feature-regression.yml`: Asserts `F3_OPTIMAL_THRESHOLD == 0.82`, verifies core features from `CodeFeatureExtractor.extract_python`, and runs full `pytest`.
4. `security-audit.yml`: Runs Semgrep (`p/python`, `p/owasp-top-ten`) on `backend/` and `pip-audit` on `backend/requirements.txt` (non-blocking `|| true`, weekly Sunday 00:00 UTC + push/PR).

---

## 11. Quick Commands for Development & Verification

```bash
# 1. Install Python dependencies (web app only vs full research)
pip install -r backend/requirements.txt
# or: pip install -r requirements.txt

# 2. Run unit tests
python -m pytest tests/ -v --tb=short

# 3. Start unified Flask API + standalone dashboard (http://127.0.0.1:5000)
python run_app.py

# 4. Run Angular 18 dev server (http://localhost:4200, expects Flask on :5000)
cd frontend && npm install && npm start

# 5. Production Angular build (GitHub Pages base-href)
cd frontend && npm run build
```
