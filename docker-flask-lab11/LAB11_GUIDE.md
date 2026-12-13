# DevOps Lab 11 — Deliverables & Execution Guide

All source files for **Lab 11 (Introduction to Docker & Containerization)** are scaffolded in `docker-flask-lab11/`:

- `app.py` — Flask microservice with `GET /` (Section 7) and `GET /info` (Section 8 Task A), bound to `0.0.0.0:5000`.
- `requirements.txt` — `flask==3.0.3`
- `Dockerfile` — Lightweight `python:3.11-slim` multi-layer cached image recipe.
- `run_lab11_docker.ps1` — Automates Sections 5, 6, 7, and 8 once Docker Desktop is installed.

## Before Running Docker

1. **Update Student Metadata in `app.py`:**
   Replace `<YOUR_ROLL_NUMBER>` and `<YOUR_BSSE_SECTION>` in `docker-flask-lab11/app.py` with your actual Air University Roll Number and BSSE section.
2. **Install & Start Docker Desktop:**
   - Download from https://www.docker.com/products/docker-desktop/ (keep **Use WSL 2 instead of Hyper-V** checked).
   - Optional RAM cap (Section 4) in `C:\Users\<YourUser>\.wslconfig`:
     ```ini
     [wsl2]
     memory=2GB
     processors=2
     swap=1GB
     ```
   - Wait until Docker Desktop shows **Engine running**.

## Run All Lab 11 Tasks

```powershell
cd c:\Users\muham\Desktop\research\docker-flask-lab11
.\run_lab11_docker.ps1
```

## Bonus: Push `v2` to Docker Hub (Section 8)

```powershell
docker login
docker tag flask-demo:v2 <your-docker-id>/flask-demo:v2
docker push <your-docker-id>/flask-demo:v2
```

## LMS Submission Checklist (`<RollNo>_DevOps_Lab11.zip` or `.pdf`)

1. Source files: `app.py`, `requirements.txt`, `Dockerfile`
2. Terminal screenshot: `docker --version` and `docker ps` (showing `flask-container-v1` on `:5000` and `flask-container-v2` on `:5001`)
3. Terminal screenshot: `docker images` (showing `flask-demo:v1` and `flask-demo:v2`)
4. Browser screenshot: `http://localhost:5001/info` with the URL bar visible
