from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from src.app.app import get_user_repo, get_family_repo, get_task_repo, app
import pytest
import asyncio

client = TestClient(app)

def test_app_parent():
    mock_user = MagicMock()
    mock_user.role = "parent"
    mock_repo = MagicMock()
    mock_repo.get_user = AsyncMock(return_value=mock_user)
    app.dependency_overrides[get_user_repo] = lambda: mock_repo
    try:
        response = client.get("/app", cookies={"user_id": "1"}, follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"] == "/ui/parent"
    finally:
        app.dependency_overrides.clear()

def test_app_child():
    mock_user = MagicMock()
    mock_user.role = "child"
    mock_repo = MagicMock()
    mock_repo.get_user = AsyncMock(return_value=mock_user)
    app.dependency_overrides[get_user_repo] = lambda: mock_repo
    try:
        response = client.get('/app', cookies={"user_id": "2"}, follow_redirects=False)
        assert response.status_code == 303
        assert response.headers["location"] == "/ui/child"
    finally:
        app.dependency_overrides.clear()

def test_app_wrong_role():
    mock_user = MagicMock()
    mock_user.role = "son"
    mock_repo = MagicMock()
    mock_repo.get_user = AsyncMock(return_value=mock_user)
    app.dependency_overrides[get_user_repo] = lambda: mock_repo
    try:
        response = client.get('/app', cookies={"user_id": "2"}, follow_redirects=False)
        assert response.status_code == 200
        assert "Произошла ошибка" in response.text
    finally:
        app.dependency_overrides.clear()