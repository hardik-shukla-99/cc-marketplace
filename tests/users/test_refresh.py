import pytest

from tests.factories import make_user, make_session


REFRESH_MUTATION = """
mutation Refresh($refreshToken: String!) {
  refreshToken(refreshToken: $refreshToken) {
    accessToken
    refreshToken
  }
}
"""

LOGOUT_MUTATION = """
mutation Logout($refreshToken: String!) {
  logout(refreshToken: $refreshToken)
}
"""

ME_QUERY = """
query {
  me {
    id
    email
  }
}
"""


@pytest.mark.django_db(transaction=True)
def test_refresh_returns_new_tokens(graphql_client):
    user = make_user()
    _, raw_token = make_session(user)
    result = graphql_client(REFRESH_MUTATION, {"refreshToken": raw_token})
    data = result["data"]["refreshToken"]
    assert data["accessToken"]
    assert data["refreshToken"] != raw_token


@pytest.mark.django_db(transaction=True)
def test_refresh_after_logout_fails(graphql_client):
    user = make_user(email="logout@example.com")
    _, raw_token = make_session(user)
    graphql_client(LOGOUT_MUTATION, {"refreshToken": raw_token})
    result = graphql_client(REFRESH_MUTATION, {"refreshToken": raw_token})
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_me_requires_auth(graphql_client):
    result = graphql_client(ME_QUERY)
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_me_returns_user_with_valid_token(graphql_client):
    from apps.users.security import create_access_token
    user = make_user(email="me@example.com")
    token = create_access_token(str(user.id))
    result = graphql_client(ME_QUERY, token=token)
    assert result["data"]["me"]["email"] == "me@example.com"
