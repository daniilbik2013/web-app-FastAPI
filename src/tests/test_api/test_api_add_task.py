from unittest.mock import AsyncMock, MagicMock
from fastapi.testclient import TestClient
from src.app.app import get_user_repo, get_task_repo, app
import pytest
import asyncio

client = TestClient(app)

def test_api_add_task_success():
    mock_user_repo = MagicMock()
    mock_user_repo.id = 1
    mock_user_repo.role = "parent"
    mock_user_repo.family_id = 15

    mock_task_repo = MagicMock()
    mock_task_repo.add_task = AsyncMock(return_value=20)
    
    app.dependency_overrides[get_user_repo] = lambda: mock_user_repo
    app.dependency_overrides[get_task_repo] = lambda: mock_task_repo
    try:
        response = client.post(
            "/api/add/task",
            json={
                "title": "test_task",
                "description": "task_description",
                "reward": 100,
                "family_id": 25
            },
            cookies={"user_id": 1}
        )
        
        assert response.status_code == 200
        assert response.json() == {"status": "ok", "task_id": 20}
    finally:
        app.dependency_overrides.clear()

def test_api_add_task_failed():
    mock_user_repo = MagicMock()
    mock_user_repo.id = 1
    mock_user_repo.role = "child"
    mock_user_repo.family_id = 15

    mock_task_repo = MagicMock()
    mock_task_repo.add_task = AsyncMock(return_value=20)
    
    app.dependency_overrides[get_user_repo] = lambda: mock_user_repo
    app.dependency_overrides[get_task_repo] = lambda: mock_task_repo
    try:
        response = client.post(
            "/api/add/task",
            json={
                "title": "test_task",
                "description": "task_description",
                "reward": 100,
                "family_id": 25
            },
            cookies={"user_id": 1}
        )
        
        assert response.status_code == 400
        assert response.json()["detail"] == "Это действие может совершать только родитель"
    finally:
        app.dependency_overrides.clear()