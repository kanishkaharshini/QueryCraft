"""Tests for GET /api/health."""

import pytest


def test_health_returns_ok(test_client):
    response = test_client.get("/api/health")
    assert response.status_code == 200


def test_health_response_shape(test_client):
    data = test_client.get("/api/health").json()
    assert "status" in data
    assert "ai_mode" in data
    assert "version" in data


def test_health_status_is_ok(test_client):
    data = test_client.get("/api/health").json()
    assert data["status"] == "ok"


def test_health_ai_mode_is_fallback_without_key(test_client):
    """With GEMINI_API_KEY unset, ai_mode should be 'fallback'."""
    data = test_client.get("/api/health").json()
    assert data["ai_mode"] == "fallback"


def test_health_does_not_expose_api_key(test_client):
    """The API key must never appear in the health response."""
    text = test_client.get("/api/health").text
    assert "api_key" not in text.lower()
    assert "gemini_api_key" not in text.lower()
