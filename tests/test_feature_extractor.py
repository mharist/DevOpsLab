"""
Unit tests for the Canonical 54-Feature Extractor (ISSRE 2025).
"""

import pytest
from backend.feature_extractor import CodeFeatureExtractor

SAMPLE_PYTHON_VULN = """
import sqlite3
from flask import request

def search_user():
    user = request.args.get('user')
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM users WHERE name = '{user}'")
    return cursor.fetchall()
"""

SAMPLE_PYTHON_SAFE = """
def add_numbers(a: int, b: int) -> int:
    \"\"\"Adds two integers with boundary check.\"\"\"
    if not isinstance(a, int) or not isinstance(b, int):
        raise TypeError("Arguments must be integers")
    return a + b
"""

SAMPLE_JAVA = """
public class Calculator {
    public static int multiply(int a, int b) {
        if (a == 0 || b == 0) return 0;
        return a * b;
    }
}
"""


def test_python_feature_extraction_completeness():
    feats = CodeFeatureExtractor.extract_python(SAMPLE_PYTHON_SAFE)
    assert isinstance(feats, dict)
    assert len(feats) >= 50
    assert feats["loc_total"] > 0
    assert feats["loc_logical"] > 0
    assert feats["cyclomatic_complexity"] >= 1
    assert "token_shannon_entropy" in feats
    assert "halstead_volume" in feats
    assert "sec_api_density" in feats


def test_python_vulnerability_features():
    feats = CodeFeatureExtractor.extract_python(SAMPLE_PYTHON_VULN)
    assert feats["sec_db_sql_count"] >= 1
    assert feats["sec_untrusted_input_count"] >= 1
    assert feats["sec_sensitive_sink_count"] >= 1
    assert feats["sec_input_to_sink_heuristic"] == 1


def test_java_feature_extraction():
    feats = CodeFeatureExtractor.extract_java(SAMPLE_JAVA)
    assert isinstance(feats, dict)
    assert feats["loc_total"] > 0
    assert feats["num_branches"] >= 1
    assert feats["cyclomatic_complexity"] >= 2
