import pytest


REGISTER_MUTATION = """
mutation Register($input: RegisterInput!) {
  register(input: $input) {
    accessToken
    refreshToken
    tokenType
  }
}
"""


@pytest.mark.django_db(transaction=True)
def test_register_returns_tokens(graphql_client):
    result = graphql_client(REGISTER_MUTATION, {"input": {"email": "new@example.com", "password": "secure123"}})
    data = result["data"]["register"]
    assert data["accessToken"]
    assert data["refreshToken"]
    assert data["tokenType"] == "bearer"


@pytest.mark.django_db(transaction=True)
def test_register_duplicate_email_returns_error(graphql_client):
    graphql_client(REGISTER_MUTATION, {"input": {"email": "dup@example.com", "password": "secure123"}})
    result = graphql_client(REGISTER_MUTATION, {"input": {"email": "dup@example.com", "password": "secure123"}})
    assert result.get("errors")
