import pytest
from django.test import Client

from apps.users.models import User
from apps.users.security import create_access_token, create_refresh_token, hash_password, refresh_token_expiry
from apps.users.models import UserSession


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def graphql_client(client):
    def execute(query, variables=None, token=None):
        headers = {"content_type": "application/json"}
        if token:
            headers["HTTP_AUTHORIZATION"] = f"Bearer {token}"
        payload = {"query": query}
        if variables:
            payload["variables"] = variables
        response = client.post("/graphql", payload, **headers)
        return response.json()
    return execute


@pytest.fixture
def test_user(db):
    user = User.objects.create(email="test@example.com", password=hash_password("password123"))
    return user


@pytest.fixture
def auth_token(test_user):
    return create_access_token(str(test_user.id))


@pytest.fixture
def test_user_with_session(test_user, db):
    raw, hashed = create_refresh_token()
    UserSession.objects.create(
        user=test_user,
        refresh_token_hash=hashed,
        expires_at=refresh_token_expiry(),
    )
    return test_user, raw
