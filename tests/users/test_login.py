import pytest

from tests.factories import make_user


LOGIN_MUTATION = """
mutation Login($input: LoginInput!) {
  login(input: $input) {
    accessToken
    refreshToken
    tokenType
  }
}
"""


@pytest.mark.django_db(transaction=True)
def test_login_valid_credentials(graphql_client):
    make_user(email="login@example.com", password="mypassword")
    result = graphql_client(LOGIN_MUTATION, {"input": {"email": "login@example.com", "password": "mypassword"}})
    data = result["data"]["login"]
    assert data["accessToken"]
    assert data["refreshToken"]


@pytest.mark.django_db(transaction=True)
def test_login_wrong_password_returns_error(graphql_client):
    make_user(email="login2@example.com", password="correct")
    result = graphql_client(LOGIN_MUTATION, {"input": {"email": "login2@example.com", "password": "wrong"}})
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_login_unknown_email_returns_error(graphql_client):
    result = graphql_client(LOGIN_MUTATION, {"input": {"email": "nobody@example.com", "password": "x"}})
    assert result.get("errors")
