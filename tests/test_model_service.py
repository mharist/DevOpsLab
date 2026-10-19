"""
Unit tests for ModelInferenceService, F3 threshold calibration,
and CWE/ODC defect taxonomy mapping.
"""

import pytest
from backend.model_service import ModelInferenceService, F3_OPTIMAL_THRESHOLD

SQLI_CODE = """
import sqlite3
from flask import request

def get_user():
    username = request.args.get('username')
    conn = sqlite3.connect('test.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = '" + username + "'")
    return cursor.fetchone()
"""

CMDI_CODE = """
import subprocess
from flask import request

def ping_ip():
    ip = request.args.get('target')
    subprocess.run("ping " + ip, shell=True)
"""

SECRET_CODE = """
def authenticate():
    API_SECRET = "sk_live_abcdef1234567890"
    return API_SECRET
"""

SAFE_CODE = """
def calculate_sum(items):
    if not items:
        return 0
    total = 0
    for item in items:
        total += item
    return total
"""


def test_sqli_detection():
    res = ModelInferenceService.analyze_code(SQLI_CODE, "python", "ai")
    assert res["probability"] >= 0.70
    cwe_ids = [v["cweId"] for v in res["vulnerabilities"]]
    assert "CWE-89" in cwe_ids


def test_command_injection_detection():
    res = ModelInferenceService.analyze_code(CMDI_CODE, "python", "ai")
    assert res["probability"] >= 0.70
    cwe_ids = [v["cweId"] for v in res["vulnerabilities"]]
    assert "CWE-78" in cwe_ids


def test_hardcoded_secret_detection():
    res = ModelInferenceService.analyze_code(SECRET_CODE, "python", "ai")
    assert res["probability"] >= 0.40
    cwe_ids = [v["cweId"] for v in res["vulnerabilities"]]
    assert "CWE-798" in cwe_ids


def test_safe_code_classification():
    res = ModelInferenceService.analyze_code(SAFE_CODE, "python", "human")
    assert res["probability"] < F3_OPTIMAL_THRESHOLD
    assert res["verdict"] == "BENIGN"
    assert res["verdictColor"] == "success"
