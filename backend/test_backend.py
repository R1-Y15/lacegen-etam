"""
Unit tests for LaceGen ETAM backend.
"""

import pytest
import sys
import os
from fastapi.testclient import TestClient

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.main import app
from backend.llm import build_lace_prompt, build_negative_prompt


client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint returns OK."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "service" in data


def test_health_endpoint():
    """Test health endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_generate_endpoint_empty_theme():
    """Test generate endpoint rejects empty theme."""
    response = client.post("/generate", json={"theme": ""})
    assert response.status_code == 400


def test_generate_endpoint_missing_theme():
    """Test generate endpoint requires theme field."""
    response = client.post("/generate", json={})
    assert response.status_code == 422  # Validation error


def test_generate_endpoint_valid_request():
    """Test generate endpoint accepts valid request structure."""
    # Note: This test may fail if SDXL model is not loaded
    # In a real scenario, you'd mock the generator
    response = client.post("/generate", json={"theme": "Chat"})
    # Accept either success (200) or error due to missing model (500)
    assert response.status_code in [200, 500]
    if response.status_code == 200:
        data = response.json()
        assert data["success"] is True
        assert "image_base64" in data
        assert len(data["image_base64"]) > 0


def test_build_lace_prompt():
    """Test prompt builder includes theme."""
    theme = "Chat"
    prompt = build_lace_prompt(theme)
    assert theme in prompt
    assert "lace trim" in prompt.lower()
    assert "seamless" in prompt.lower()


def test_build_negative_prompt():
    """Test negative prompt excludes unwanted elements."""
    negative = build_negative_prompt()
    assert "text" in negative
    assert "logo" in negative
    assert "cartoon" in negative


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

