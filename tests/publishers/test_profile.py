import pytest

from apps.users.security import create_access_token
from tests.factories import make_user

CLAIM_MUTATION = """
mutation Claim($username: String!) {
  claimUsername(username: $username) {
    id
    username
  }
}
"""

UPDATE_MUTATION = """
mutation Update($input: UpdateProfileInput!) {
  updateProfile(input: $input) {
    username
    displayName
    bio
  }
}
"""

GET_PUBLISHER_QUERY = """
query Get($username: String!) {
  publisher(username: $username) {
    username
    displayName
  }
}
"""

MY_PUBLISHER_QUERY = """
query {
  myPublisher {
    username
  }
}
"""


@pytest.mark.django_db(transaction=True)
def test_claim_username(graphql_client):
    user = make_user(email="pub@example.com")
    token = create_access_token(str(user.id))
    result = graphql_client(CLAIM_MUTATION, {"username": "mypub"}, token=token)
    assert result["data"]["claimUsername"]["username"] == "mypub"


@pytest.mark.django_db(transaction=True)
def test_claim_duplicate_username_fails(graphql_client):
    user1 = make_user(email="pub1@example.com")
    user2 = make_user(email="pub2@example.com")
    graphql_client(CLAIM_MUTATION, {"username": "taken"}, token=create_access_token(str(user1.id)))
    result = graphql_client(CLAIM_MUTATION, {"username": "taken"}, token=create_access_token(str(user2.id)))
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_update_profile(graphql_client):
    user = make_user(email="update@example.com")
    token = create_access_token(str(user.id))
    graphql_client(CLAIM_MUTATION, {"username": "updater"}, token=token)
    result = graphql_client(UPDATE_MUTATION, {"input": {"displayName": "My Name", "bio": "Hello"}}, token=token)
    data = result["data"]["updateProfile"]
    assert data["displayName"] == "My Name"
    assert data["bio"] == "Hello"


@pytest.mark.django_db(transaction=True)
def test_get_publisher_by_username(graphql_client):
    user = make_user(email="getpub@example.com")
    token = create_access_token(str(user.id))
    graphql_client(CLAIM_MUTATION, {"username": "getme"}, token=token)
    result = graphql_client(GET_PUBLISHER_QUERY, {"username": "getme"})
    assert result["data"]["publisher"]["username"] == "getme"


@pytest.mark.django_db(transaction=True)
def test_get_unknown_publisher_returns_null(graphql_client):
    result = graphql_client(GET_PUBLISHER_QUERY, {"username": "doesnotexist"})
    assert result["data"]["publisher"] is None


@pytest.mark.django_db(transaction=True)
def test_my_publisher_requires_auth(graphql_client):
    result = graphql_client(MY_PUBLISHER_QUERY)
    assert result.get("errors")
