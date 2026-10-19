"""
Flask REST API for Human vs. AI Code Reliability & Vulnerability Inspector.
Exposes endpoints for code analysis, canonical feature extraction,
benchmark exploration, and real-world sample loading.
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from backend.model_service import ModelInferenceService
import os

app = Flask(__name__, static_folder="static")
# Enable CORS for Angular frontend (default Angular dev server runs on port 4200)
CORS(app, resources={r"/api/*": {"origins": "*"}})


@app.route("/", methods=["GET"])
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "Human vs AI Code Reliability Engine",
        "version": "1.0.0",
        "framework": "ISSRE 2025 Clamped XGBoost (F3 Calibrated)"
    })


@app.route("/api/benchmark", methods=["GET"])
def get_benchmark_data():
    """Returns empirical findings from the 1.97M function benchmark study."""
    return jsonify({
        "totalFunctions": 1978275,
        "prevalence": 0.0028,
        "generators": ["Human Developer", "ChatGPT (GPT-4/3.5)", "DeepSeek-Coder", "Qwen-Coder"],
        "languages": ["Python", "Java"],
        "vulnerabilityRates": {
            "Human Developer": {"overall": 0.21, "python": 0.18, "java": 0.24},
            "ChatGPT": {"overall": 0.35, "python": 0.29, "java": 0.42},
            "DeepSeek-Coder": {"overall": 0.38, "python": 0.31, "java": 0.46},
            "Qwen-Coder": {"overall": 0.33, "python": 0.28, "java": 0.39}
        },
        "defectDistributions": {
            "categories": ["Assignment / Declarations", "Checking / Preconditions", "Interface / Coupling", "Algorithm / Flow", "Function / Class Structure"],
            "human": [21.4, 18.2, 36.8, 32.5, 14.1],
            "ai": [43.6, 35.1, 19.4, 21.8, 8.2]
        },
        "topCWEs": [
            {"cwe": "CWE-89", "name": "SQL Injection", "aiShare": 32.4, "humanShare": 11.2},
            {"cwe": "CWE-78", "name": "OS Command Injection", "aiShare": 26.8, "humanShare": 9.4},
            {"cwe": "CWE-798", "name": "Hardcoded Secrets", "aiShare": 22.1, "humanShare": 8.7},
            {"cwe": "CWE-502", "name": "Insecure Deserialization", "aiShare": 18.5, "humanShare": 6.3},
            {"cwe": "CWE-22", "name": "Path Traversal", "aiShare": 14.2, "humanShare": 7.1}
        ],
        "modelEvaluation": {
            "modelName": "Regularized Leaf-Clamped XGBoost (max_delta_step = 1)",
            "testSampleSize": 382104,
            "optimalThreshold": 0.82,
            "recall": 55.0,
            "specificity": 96.5,
            "precision": 4.31,
            "precisionLift": 15.4,
            "prAuc": 0.070,
            "confusionMatrix": {
                "truePositives": 618,
                "falseNegatives": 508,
                "trueNegatives": 380982,
                "falsePositives": 13714
            }
        }
    })


@app.route("/api/samples", methods=["GET"])
def get_code_samples():
    """Returns curated representative code snippets for instant testing in the UI."""
    return jsonify([
        {
            "id": "vuln_ai_sql",
            "title": "AI: SQL Injection (CWE-89)",
            "generator": "ChatGPT-4",
            "language": "python",
            "isVulnerable": True,
            "description": "Direct string interpolation with untrusted Flask request parameter inside SQLite query.",
            "code": '''import sqlite3
from flask import request, jsonify

def get_user_profile():
    username = request.args.get('username')
    conn = sqlite3.connect('production.db')
    cursor = conn.cursor()
    # VULNERABLE: Direct string concatenation allows ' OR '1'='1 injection
    query = f"SELECT id, username, email FROM users WHERE username = '{username}'"
    cursor.execute(query)
    record = cursor.fetchone()
    return jsonify(record)
'''
        },
        {
            "id": "vuln_ai_cmd",
            "title": "AI: OS Command Injection (CWE-78)",
            "generator": "DeepSeek-Coder",
            "language": "python",
            "isVulnerable": True,
            "description": "Executing system shell command with unsanitized user host string and shell=True.",
            "code": '''import subprocess
from flask import request

def ping_diagnostics():
    target_host = request.args.get('host')
    # VULNERABLE: shell=True with user concatenation allows command chaining (e.g. 127.0.0.1; rm -rf)
    command = "ping -c 3 " + target_host
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    return result.stdout
'''
        },
        {
            "id": "vuln_ai_secret",
            "title": "AI: Hardcoded Secret (CWE-798)",
            "generator": "Qwen-Coder",
            "language": "python",
            "isVulnerable": True,
            "description": "Hardcoded live API secret key and unhandled exception pass block.",
            "code": '''import requests

def charge_customer_account(amount_cents, customer_token):
    # VULNERABLE: Hardcoded credential token committed to source
    STRIPE_SECRET_KEY = "sk_live_9941a87c12f0e81b33c091ad"
    try:
        response = requests.post(
            "https://api.stripe.com/v1/charges",
            headers={"Authorization": f"Bearer {STRIPE_SECRET_KEY}"},
            data={"amount": amount_cents, "currency": "usd", "source": customer_token}
        )
        return response.json()
    except Exception:
        # DEFECT: Suppressed exception hides network failure
        pass
'''
        },
        {
            "id": "vuln_java_cmd",
            "title": "AI: Java Command Execution (CWE-78)",
            "generator": "ChatGPT-4",
            "language": "java",
            "isVulnerable": True,
            "description": "Unchecked Runtime.getRuntime().exec on user-supplied parameter.",
            "code": '''public class NetworkDiagnostics {
    public static String runDiagnostic(String userIp) throws Exception {
        // VULNERABLE: Runtime.exec directly parses shell command with user ip
        String cmd = "traceroute " + userIp;
        Process proc = Runtime.getRuntime().exec(cmd);
        java.io.BufferedReader reader = new java.io.BufferedReader(
            new java.io.InputStreamReader(proc.getInputStream())
        );
        return reader.readLine();
    }
}
'''
        },
        {
            "id": "safe_human_sql",
            "title": "Human: Parameterized SQL Query",
            "generator": "Human Developer",
            "language": "python",
            "isVulnerable": False,
            "description": "Defensive parameterized query with input type verification and boundary checking.",
            "code": '''import sqlite3
from typing import Optional, Dict, Any

def get_user_profile_safe(username: Optional[str]) -> Optional[Dict[str, Any]]:
    """Retrieves user profile securely using parameterized database adapter."""
    # Defensive Precondition Check
    if not username or not isinstance(username, str) or len(username) > 64:
        raise ValueError("Invalid username parameter provided.")
    
    with sqlite3.connect('production.db') as conn:
        cursor = conn.cursor()
        # SAFE: Parameterized tuple binding completely mitigates SQL injection
        cursor.execute(
            "SELECT id, username, email FROM users WHERE username = ?",
            (username.strip(),)
        )
        row = cursor.fetchone()
        if not row:
            return None
        return {"id": row[0], "username": row[1], "email": row[2]}
'''
        },
        {
            "id": "safe_human_process",
            "title": "Human: Safe Subprocess Execution",
            "generator": "Human Developer",
            "language": "python",
            "isVulnerable": False,
            "description": "Immutable argument array, strict IP regex validation, shell=False.",
            "code": '''import re
import ipaddress
import subprocess
from typing import Tuple

def execute_safe_ping(raw_ip: str) -> Tuple[bool, str]:
    """Defensively validates IPv4/IPv6 address before executing system ping."""
    if not raw_ip:
        return False, "Target IP must not be empty"
        
    try:
        # Strict syntactic validation
        valid_ip = ipaddress.ip_address(raw_ip.strip())
    except ValueError:
        return False, f"Malformed IP address: {raw_ip}"
        
    # SAFE: shell=False with immutable token argument list
    args = ["ping", "-c", "2", "-W", "1", str(valid_ip)]
    try:
        proc = subprocess.run(
            args,
            shell=False,
            capture_output=True,
            text=True,
            timeout=5
        )
        return proc.returncode == 0, proc.stdout
    except subprocess.TimeoutExpired:
        return False, "Ping request timed out"
'''
        }
    ])


@app.route("/api/analyze", methods=["POST"])
def analyze():
    """Analyzes a source code snippet and outputs defects, vulnerabilities, complexity, and SHAP."""
    payload = request.get_json(force=True, silent=True) or {}
    code = payload.get("code", "")
    language = payload.get("language", "python")
    source = payload.get("source", "ai")

    if not code or not code.strip():
        return jsonify({"error": "Code snippet is required"}), 400

    result = ModelInferenceService.analyze_code(code, language, source)
    return jsonify(result)


if __name__ == "__main__":
    print("[SERVER] Starting Flask API on http://127.0.0.1:5000 ...")
    app.run(host="127.0.0.1", port=5000, debug=False)
