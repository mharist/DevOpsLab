"""
Unit tests for Flask API endpoints.
"""

import pytest
import json
from backend.app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    rv = client.get("/api/health")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert data["status"] == "healthy"
    assert "ISSRE 2025" in data["framework"]


def test_samples_endpoint(client):
    rv = client.get("/api/samples")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert isinstance(data, list)
    assert len(data) >= 5
    assert any(s["id"] == "vuln_ai_sql" for s in data)


def test_benchmark_endpoint(client):
    rv = client.get("/api/benchmark")
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert data["totalFunctions"] == 1978275
    assert "ChatGPT" in str(data["generators"])
    assert "modelEvaluation" in data


def test_analyze_endpoint(client):
    rv = client.post(
        "/api/analyze",
        data=json.dumps({"code": "eval(user_input)", "language": "python", "source": "ai"}),
        content_type="application/json"
    )
    assert rv.status_code == 200
    data = json.loads(rv.data)
    assert data["verdict"] == "CRITICAL_VULNERABILITY"
    assert data["probability"] >= 0.82
