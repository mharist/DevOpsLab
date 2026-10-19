# 🛡️ Human-Written vs. AI-Generated Code: Reliability, Vulnerabilities & Complexity

[![CI - Backend & Frontend Validation](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/ci.yml/badge.svg)](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/ci.yml)
[![CD - Deploy to GitHub Pages](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/deploy-pages.yml/badge.svg)](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/deploy-pages.yml)
[![Security & SAST Audit](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/security-audit.yml/badge.svg)](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/security-audit.yml)
[![Model & Feature Invariant Regression](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/feature-regression.yml/badge.svg)](https://github.com/anqaic/ai-code-security-inspector/actions/workflows/feature-regression.yml)

> **Landmark Research Implementation (IEEE ISSRE 2025 Extension)**  
> Explainable Early-Warning Detection and Localization of Security Vulnerabilities and Defects in AI-Generated Code across 1.97 Million Functions.

---

## 🚀 Live Demo & Deployment

- **GitHub Pages Live Website:** The Angular frontend is automatically built and deployed on every push to `main` via GitHub Actions CD.
- **Local Application:** Run with one command: `python run_app.py` (Active on `http://127.0.0.1:5000/`).

---

## 🔄 End-to-End CI/CD Workflow

```
┌────────────────────┐     ┌─────────────────────┐     ┌───────────────────────┐
│ Code Modification  │ ──► │  Git Commit & Push  │ ──► │  GitHub Actions CI    │
│ (Python / Angular) │     │     (to main)       │     │ (Validation & Tests)  │
└────────────────────┘     └─────────────────────┘     └───────────────────────┘
                                                                   │
                                                                   ▼
┌─────────────────────────┐     ┌─────────────────────┐     ┌───────────────────────┐
│   Updated GitHub Pages  │ ◄── │    Automatic CD     │ ◄── │  Security & Feature   │
│     Live Website        │     │  (Deploy to Pages)  │     │   Regression Gates    │
└─────────────────────────┘     └─────────────────────┘     └───────────────────────┘
```

### GitHub Actions Workflows Included:
1. **`ci.yml` (CI - Backend & Frontend Validation):** Runs automated unit tests (`pytest`), validates Python AST 54-feature extraction, and verifies frontend bundle structural integrity.
2. **`deploy-pages.yml` (CD - Deploy to GitHub Pages):** Automatically packages the distribution artifacts with `.nojekyll` and deploys to GitHub Pages via official GitHub Actions (`actions/deploy-pages@v4`).
3. **`security-audit.yml` (Security & SAST Vulnerability Audit):** Scans the codebase for high-risk CWE patterns (CWE-89, CWE-78, CWE-798) and runs dependency vulnerability checks (`pip-audit`, `Semgrep`).
4. **`feature-regression.yml` (Model & Feature Invariant Regression):** Ensures mathematical calibration ($\tau^* = 0.82$) and 54-metric dimensional invariants are strictly preserved.

---

## 📊 Core Research Findings (ISSRE 2025 Summary)

### Top 3 Defects (Orthogonal Defect Classification):
1. **Assignment & Declaration Inefficiencies (~43% AI):** Redundant variables, unused imports, and unreferenced tokens.
2. **Checking & Precondition Flaws (~35% AI):** Missing input bounds, unhandled `None`/`null` parameters, and missing type validation.
3. **Algorithm & Error Suppression (~21% AI):** Empty exception blocks (`except: pass`) hiding runtime database or process failures.

### Top 3 Vulnerabilities (Common Weakness Enumeration):
1. **CWE-89 & CWE-78 (Injection Sinks):** Direct string formatting into SQL queries or shell execution with `shell=True`.
2. **CWE-798 (Hardcoded Credentials):** Secrets and tokens hardcoded directly in client or server files.
3. **CWE-502 & CWE-94 (Insecure Deserialization & Exec):** Arbitrary code execution via `pickle.loads` or `eval()`.

### Top 3 Complexity Metrics (SHAP Feature Importance):
1. **Security API Density (`sec_api_density`, SHAP +1.842):** Ratio of dangerous library calls to logical LOC.
2. **Identifier Entropy & Diversity (`id_count_unique`, SHAP +1.215):** High unique variable counts causing attention window loss.
3. **Synthetic Formatting Compression (`loc_blank`, SHAP -0.984):** Absence of whitespace and comments correlating with AI-generated flaws.

---

## 🛠️ Local Development & Quick Start

### 1. Unified Launcher (Flask + Dashboard)
```bash
python -m pip install -r backend/requirements.txt
python run_app.py
```
Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/) in your browser.

### 2. Angular CLI Development Server (Optional)
```bash
cd frontend
npm install
npm start
```
Runs the Angular dev server on [http://localhost:4200/](http://localhost:4200/).

### 3. Run Automated Tests
```bash
python -m pytest tests/ -v
```

---

## 📜 Citation
```bibtex
@inproceedings{cotroneo2025human,
  title={Human-Written vs. AI-Generated Code: A Large-Scale Study of Defects, Vulnerabilities, and Complexity},
  author={Cotroneo, Domenico and Improta, Cristina and Liguori, Pietro},
  booktitle={Proceedings of the 36th IEEE International Symposium on Software Reliability Engineering (ISSRE)},
  year={2025}
}
```
