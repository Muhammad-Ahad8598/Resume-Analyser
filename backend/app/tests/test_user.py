import pytest
from httpx import AsyncClient
from fastapi import status

from app.main import app  # Adjust if your FastAPI app is elsewhere
from app import models

@pytest.mark.asyncio
async def test_signup_and_login(async_session, monkeypatch):
    # Patch get_db to use the test session
    from app.router.user import get_db
    async def override_get_db():
        yield async_session
    app.dependency_overrides[get_db] = override_get_db

    # Signup
    user_data = {"username": "testuser", "password": "testpass"}
    async with AsyncClient(app=app, base_url="http://test") as ac:
        resp = await ac.post("/signup", json=user_data)
        assert resp.status_code == status.HTTP_201_CREATED
        data = resp.json()
        assert "access_token" in data

        # Duplicate signup
        resp2 = await ac.post("/signup", json=user_data)
        assert resp2.status_code == status.HTTP_400_BAD_REQUEST

        # Login with correct credentials
        resp3 = await ac.post("/login", json=user_data)
        assert resp3.status_code == status.HTTP_200_OK
        data3 = resp3.json()
        assert "access_token" in data3

        # Login with wrong password
        resp4 = await ac.post("/login", json={"username": "testuser", "password": "wrong"})
        assert resp4.status_code == status.HTTP_401_UNAUTHORIZED

        # Login with non-existent user
        resp5 = await ac.post("/login", json={"username": "nouser", "password": "nopass"})
        assert resp5.status_code == status.HTTP_401_UNAUTHORIZEDa