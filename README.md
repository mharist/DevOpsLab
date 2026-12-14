# 🛡️ From Detection to Prevention: AI Code Vulnerability & Defect Framework

[![Python Version](https://img.shields.io/badge/Python-3.10%20--%203.15-blue.svg)](https://www.python.org/)
[![License: CC-BY-SA-4.0](https://img.shields.io/badge/Dataset%20License-CC--BY--SA--4.0-lightgrey.svg)](https://creativecommons.org/licenses/by-sa/4.0/)
[![License: GPL-3.0](https://img.shields.io/badge/Code%20License-GPL--3.0-green.svg)](https://www.gnu.org/licenses/gpl-3.0.en.html)
[![Target Journal](https://img.shields.io/badge/Target%20Journal-Empirical%20Software%20Engineering%20(Springer)-orange.svg)](https://www.springer.com/journal/10664)

> **Official Research Artifact & Replication Package**  
> Large-Scale Explainable Analysis, Early-Warning Vulnerability Risk Prediction, and Evidence-Based Prevention for Defects, Vulnerabilities, and Complexity in AI-Generated Code across 2.02 Million Functions.

---

## 🔬 Scientific Pipeline Architecture

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              THE 7-STAGE RESEARCH PIPELINE                             │
└────────────────────────────────────────────────────────────────────────────────────────┘
     │
     ▼
[ 1. OBSERVE ]     Audited 507,044 tasks (2,028,176 implementations) in Python & Java
     │             across Human, ChatGPT (GPT-3.5), DeepSeek-Coder, and Qwen2.5-Coder.
     ▼
[ 2. COMPARE ]     Empirical baseline: AI code has 1.3x–2.3x higher vulnerability rate,
     │             yet human code has 1.6x–2.2x higher general defect density (ODC).
     ▼
[ 3. PRIORITIZE ]  Dual Prioritization: Frequency vs. CVSS v3.1 Risk Weighting.
     │             Pareto Principle confirmed: Top 8 CWEs account for 81.65% of all risk.
     ▼
[ 4. PREDICT ]     54 Canonical static features -> Clamped regularized XGBoost
     │             (ROC-AUC: 0.7961, PR-AUC: 0.3164 -> 5.59x lift over baseline).
     ▼
[ 5. EXPLAIN ]     TreeSHAP explainability: Security API Density (Mean |SHAP| = 1.019)
     │             and Token Vocabulary Diversity are the primary structural determinants.
     ▼
[ 6. PREVENT ]     Targeted architectural interventions for top-priority CWEs (SQLi,
     │             Command Injection, Deserialization, Timeouts, XSS).
     ▼
[ 7. MEASURE ]     Net Improvement Safety Rule: Measured 80.0% net vulnerability
                   reduction with 100% syntax preservation and 0 defect regressions.
```

---

## 📊 Core Experimental Findings

| Dimension | Primary Experimental Result | Scientific Significance |
| :--- | :--- | :--- |
| **Vulnerability Rate** | ChatGPT: **6.40%**, DeepSeek: **5.08%**, Qwen: **3.64%**, Human: **2.80%** | AI exhibits **1.30x–2.28x higher vulnerability rate** |
| **Defect Rate (ODC)** | Human: **46.40%**, DeepSeek: **29.14%**, ChatGPT: **28.00%**, Qwen: **20.61%** | Human code suffers higher legacy maintainability debt |
| **Cyclomatic Complexity** | Human: **4.42** vs. AI: **2.58–3.17** ($p = 2.4 \times 10^{-7}, \delta = +0.155$) | Human code is statistically significantly more branch-dense |
| **CVSS Pareto Risk** | **Top 8 CWEs account for 81.65%** of all security risk mass | Security guardrails can neutralize 80% risk via 8 CWEs |
| **Prediction Model** | **XGBoost (ROC-AUC 0.7961, PR-AUC 0.3164, Brier 0.0847)** | **5.59x precision lift** over random prevalence ($5.66\%$) |
| **Calibration ($\tau^* = 0.38$)**| Specificity: **86.10%**, Recall: **68.18%**, Precision: **22.73%** | Suppresses alert fatigue while catching >2/3 vulnerabilities |
| **Security Triage** | Top 5% review captures **31.8%** of vulns; Top 20% captures **68.2%** of vulns | Operational ROI for enterprise security audit teams |
| **Leakage Inflation** | Grouped PR-AUC: **0.3164** vs. Naive Random PR-AUC: **0.4533** | **+43.3% artificial inflation** when tasks are not grouped |
| **Cross-Generator Eval** | Leave-one-out ROC-AUC: Qwen **0.8018**, DeepSeek **0.8940**, ChatGPT **0.8319** | Model learns universal insecure patterns, not model quirks |
| **Cross-Language Eval** | Zero-shot Java $\to$ Python transfer: **ROC-AUC 0.8224** | Semantic structural features transfer across languages |
| **Prevention Safety** | **80.0% Net Vulnerability Reduction** | 100% syntax preservation, 0 new defects introduced |

---

## 🛠️ Quick Start & Replication ($0 Compute Budget)

### 1. Environment Setup
```bash
git clone https://github.com/mharist/DevOpsLab.git
cd DevOpsLab
python -m pip install -r requirements.txt
```

### 2. Verify Semgrep Installation
```bash
semgrep --version
# Tested with Semgrep OSS 1.180.0
```

### 3. Run Unit Tests & Replication Notebooks
```bash
# Run backend unit tests (feature extractor, model inference, Flask API)
python -m pytest tests/ -v --tb=short
```
The full Colab/Python replication pipeline is located in `notebooks/`:
- `notebooks/01_colab_dataset_audit_and_pilot.ipynb` — Dataset streaming audit & pilot cohort extraction
- `notebooks/02_full_scale_extraction_and_labeling.ipynb` — Parallel 54-feature extraction & Semgrep labeling
- `notebooks/03_eda_and_xgboost_classifier.ipynb` — EDA, grouped splitting, XGBoost training & SHAP
- `notebooks/04_lightgbm_classifier.ipynb` — LightGBM baseline comparison
- `notebooks/05_random_forest_classifier.ipynb` — Random Forest + SMOTE baseline comparison

### 4. Multi-Technology Architecture & Docker Compose Guide
```text
Browser (Angular 18 :4200) ──HTTP+JSON──▶ PHP 8.2 Gateway (:8000) ──Docker Bridge──▶ Python ML Service (:5000)
                                          (Auth, Catalog, Orchestration)            (54 Features, XGBoost, SHAP)
```

Copy `.env.example` to `.env` and start all three services simultaneously:
```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
```
- **Angular Frontend:** `http://localhost:4200`
- **PHP Orchestration Gateway:** `http://localhost:8000/api/health`
- **Python ML Microservice:** `http://localhost:5000/api/health`

### 5. Decoupled & Combined CI/CD Pipelines
- **Backend PHP CI (`.github/workflows/backend-ci.yml`):** Path-filtered on `backend-php/**` (`composer install`, `php -l`, PHPStan, PHPUnit).
- **Frontend Angular CI (`.github/workflows/frontend-ci.yml`):** Path-filtered on `frontend/**` (`npm install`, `tsc --noEmit`, `ng build`).
- **Combined E2E Quality Gate (`.github/workflows/integration-e2e.yml`):** Boots `ml-service`, `backend-php`, and `frontend` via Docker Compose and verifies registration, login, ML inference orchestration, catalog persistence, and UI serving.

### 6. AWS EC2 Deployment & Ansible Container Configuration
1. **AWS EC2:** Provision Ubuntu EC2 with Docker Engine + Compose plugin and least-privilege Security Group (ports `22`, `80`, `443`, `4200`, `8000`), then run `docker compose up -d --build`.
2. **Ansible:** Run the idempotent monitoring playbook across all running containers:
   ```bash
   ansible-playbook -i ansible/inventory.ini ansible/install_monitoring.yml
   ```

### 7. Research Manuscript (`paper/`)
- **LaTeX Source:** [`paper/main.tex`](paper/main.tex) (IEEEtran conference format)
- **Compiled PDF:** `paper/Journal_Manuscript.pdf` (compile `paper/main.tex` in Overleaf)

> **Note on Experimental Cohorts:** The web dashboard and `docs/FINAL_MODEL_RESULTS.md` use the full-corpus ISSRE baseline (`F3` threshold `τ* = 0.82`, `1,978,275` functions), while `configs/model_config.json` and `docs/PAPER_MANUSCRIPT.md` report the audited cohort evaluation (`τ* = 0.38`, `ROC-AUC = 0.7961`, `PR-AUC = 0.3164`).

---

## 📂 Repository Structure

```
project/
├── configs/
│   └── model_config.json                 # Hyperparameters, random seeds, environment specs
├── docs/
│   ├── PAPER_MANUSCRIPT.md               # Complete 16-section publication draft for EMSE / JSS
│   ├── FINAL_MODEL_RESULTS.md            # Experimental summary tables
│   └── ISSRE_2025_DRAFT.md               # Baseline comparison notes
├── backend/
│   ├── Dockerfile                        # python:3.11-slim container recipe
│   ├── feature_extractor.py              # Canonical 54-feature AST/token extractor (Python & Java)
│   ├── model_service.py                  # Calibrated inference, SHAP weighting, and triage engine
│   └── app.py                            # Flask early-warning REST API
├── frontend/                             # Angular 18 standalone web interface
├── notebooks/
│   ├── 01_colab_dataset_audit_and_pilot.ipynb
│   ├── 02_full_scale_extraction_and_labeling.ipynb
│   ├── 03_eda_and_xgboost_classifier.ipynb
│   ├── 04_lightgbm_classifier.ipynb
│   └── 05_random_forest_classifier.ipynb
├── tests/                                # Pytest unit tests (API, features, inference)
├── compose.yaml                          # Full-stack Docker Compose orchestration
├── run_app.py                            # Local Flask + static UI launcher
├── requirements.txt                      # Zero-cost dependency specifications
└── README.md
```

---

## 📜 Citation

If you build upon or reference this empirical framework, please cite:

```bibtex
@article{haris2026detection,
  title={From Detection to Prevention: A Large-Scale Explainable Analysis and Risk Prediction Framework for Defects, Vulnerabilities, and Complexity in AI-Generated Code},
  author={Haris, Muhammad and Collaborators},
  journal={Empirical Software Engineering (Under Review)},
  year={2026}
}

@inproceedings{cotroneo2025human,
  title={Human-Written vs. AI-Generated Code: A Large-Scale Study of Defects, Vulnerabilities, and Complexity},
  author={Cotroneo, Domenico and Improta, Cristina and Liguori, Pietro},
  booktitle={Proceedings of the 36th IEEE International Symposium on Software Reliability Engineering (ISSRE)},
  pages={252--263},
  year={2025},
  doi={10.1109/ISSRE66568.2025.00035}
}
```
