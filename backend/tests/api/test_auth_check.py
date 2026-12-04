"""Tests for the API key middleware and the /api/auth/check endpoint."""

import pytest
from fastapi.testclient import TestClient

from pyspur.api import main


@pytest.fixture
def client():
    return TestClient(main.app)


def test_check_rejects_missing_key(client, monkeypatch):
    monkeypatch.setattr(main, "PYSPUR_API_KEY", "secret")
    assert client.get("/api/auth/check").status_code == 401


def test_check_rejects_wrong_key(client, monkeypatch):
    monkeypatch.setattr(main, "PYSPUR_API_KEY", "secret")
    res = client.get("/api/auth/check", headers={"Authorization": "Bearer nope"})
    assert res.status_code == 401


def test_check_accepts_correct_key(client, monkeypatch):
    monkeypatch.setattr(main, "PYSPUR_API_KEY", "secret")
    res = client.get("/api/auth/check", headers={"Authorization": "Bearer secret"})
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "auth_required": True}


def test_check_open_when_no_key_configured(client, monkeypatch):
    monkeypatch.setattr(main, "PYSPUR_API_KEY", None)
    res = client.get("/api/auth/check")
    assert res.status_code == 200
    assert res.json()["auth_required"] is False


def test_health_needs_no_key(client, monkeypatch):
    monkeypatch.setattr(main, "PYSPUR_API_KEY", "secret")
    assert client.get("/api/health").status_code == 200
