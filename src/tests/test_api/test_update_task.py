from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from src.app.app import get_user_repo, get_task_repo, app
import pytest
import asyncio

client = TestClient(app)

def test_update_task_success():
    mock_user_repo = MagicMock()
    mock_user_repo.id = 1
    mock_user_repo.name = "test_name"
    mock_user_repo.username = "test_username"
    mock_user_repo.role = "parent"
    mock_user_repo.family_id = 20
    
    mock_task_repo = MagicMock()
    mock_task_repo.update_task = AsyncMock(return_value=20)
    app.dependency_overrides[get_task_repo] = lambda: mock_task_repo
    app.dependency_overrides[get_user_repo] = lambda: mock_user_repo
    try:
        response = client.patch(
            "/api/update/task/20",
            json={
                "title": "test_title",
                "description": "test_description",
                "reward": 100,
                "task_id": 20
            },
            cookies={'user_id': "2}
        )
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}
    
    finally:
        app.dependency_overrides.clear()

def test_update_task_failed_role():
    mock_user_repo = MagicMock()
    mock_user_repo.id = 2
    mock_user_repo.name = "test_name"
    mock_user_repo.username = "test_username"
    mock_user_repo.role = "child"
    mock_user_repo.family_id = 20
    
    mock_task_repo = MagicMock()
    mock_task_repo.update_task = AsyncMock(return_value=20)
    app.dependency_overrides[get_task_repo] = lambda: mock_task_repo
    app.dependency_overrides[get_user_repo] = lambda: mock_user_repo
    try:
        response = client.patch(
            "/api/update/task/20",
            json={
                "title": "test_title",
                "description": "test_description",
                "reward": 100,
                "task_id": 20
            },
            cookies={"user_id": "2"}
        )
        assert response.status_code == 400
        assert response.json()["detail"] == "Это действие может совершать только родитель"
    
    finally:
        app.dependency_overrides.clear()