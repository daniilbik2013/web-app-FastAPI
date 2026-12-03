from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from src.app.app import get_user_repo, app
import pytest
import asyncio

client = TestClient(app)

def test_register_user_success():
    mock_repo = MagicMock()
    mock_repo.add_user = AsyncMock(return_value=20)
    app.dependency_overrides[get_user_repo] = lambda: mock_repo
    try:
        response = client.post(
            "/api/register",
            json={
                "name": "test_name",
                "username": "test_username",
                "password": "test_password",
                "role": "child"
            }
        )
        
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "user_id": 20}
        assert "user_id" in response.cookies
        assert response.cookies["user_id"] == "20"
        
        mock_repo.add_user.assert_called_once()
    finally:
        app.dependency_overrides.clear()

def test_register_user_failed():
    mock_repo = MagicMock()
    mock_repo.add_user = AsyncMock(return_value=None)
    app.dependency_overrides[get_user_repo] = lambda: mock_repo
    try:
        response = client.post(
            "/api/register",
            json={
                "name": "test_name",
                "username": "test_username",
                "password": "four"
            }
        )
        
        assert response.status_code == 500
        assert "Не удалось" in response.json()["detail"]
    finally:
        app.dependency_overrides.clear()