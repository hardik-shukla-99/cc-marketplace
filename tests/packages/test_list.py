import pytest

from apps.packages.models import Package
from apps.publishers.models import Publisher
from apps.users.security import create_access_token
from tests.factories import make_user

CLAIM_MUTATION = "mutation C($u: String!){claimUsername(username:$u){id}}"
SUBMIT_MUTATION = """
mutation S($input: SubmitPackageInput!){
  submitPackage(input: $input) { slug }
}
"""
LIST_QUERY = """
query List($kind: String, $tag: String, $publisher: String, $sort: String) {
  packages(kind: $kind, tag: $tag, publisher: $publisher, sort: $sort) {
    items { slug kind tags }
    total
  }
}
"""
GET_QUERY = "query Get($slug: String!){ package(slug: $slug){ slug description } }"
SEARCH_QUERY = "query S($q: String!){ searchPackages(q: $q){ items { slug } total } }"


def _make_publisher(graphql_client, email, username):
    user = make_user(email=email)
    token = create_access_token(str(user.id))
    graphql_client(CLAIM_MUTATION, {"u": username}, token=token)
    return token


@pytest.mark.django_db(transaction=True)
def test_list_returns_published_packages(graphql_client):
    token = _make_publisher(graphql_client, "list@test.com", "listpub")
    graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "skill-a", "kind": "skill", "description": "Skill A",
        "version": "0.1.0", "manifest": {"skill_file": "s.py", "trigger_phrase": "/a"},
    }}, token=token)
    result = graphql_client(LIST_QUERY, {})
    assert result["data"]["packages"]["total"] >= 1


@pytest.mark.django_db(transaction=True)
def test_filter_by_kind(graphql_client):
    token = _make_publisher(graphql_client, "fk@test.com", "fkpub")
    graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "agent-b", "kind": "agent", "description": "Agent B",
        "version": "0.1.0", "manifest": {"agent_file": "a.py"},
    }}, token=token)
    result = graphql_client(LIST_QUERY, {"kind": "agent"})
    items = result["data"]["packages"]["items"]
    assert all(i["kind"] == "agent" for i in items)


@pytest.mark.django_db(transaction=True)
def test_filter_by_tag(graphql_client):
    token = _make_publisher(graphql_client, "ft@test.com", "ftpub")
    graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "tagged", "kind": "skill", "description": "Tagged",
        "version": "0.1.0", "manifest": {"skill_file": "s.py", "trigger_phrase": "/t"},
        "tags": ["special-tag"],
    }}, token=token)
    result = graphql_client(LIST_QUERY, {"tag": "special-tag"})
    items = result["data"]["packages"]["items"]
    assert any("special-tag" in i["tags"] for i in items)


@pytest.mark.django_db(transaction=True)
def test_get_package_by_slug(graphql_client):
    token = _make_publisher(graphql_client, "get@test.com", "getpkg")
    graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "fetchme", "kind": "skill", "description": "Fetch me",
        "version": "0.1.0", "manifest": {"skill_file": "s.py", "trigger_phrase": "/f"},
    }}, token=token)
    result = graphql_client(GET_QUERY, {"slug": "getpkg/fetchme"})
    assert result["data"]["package"]["slug"] == "getpkg/fetchme"


@pytest.mark.django_db(transaction=True)
def test_get_unknown_package_returns_null(graphql_client):
    result = graphql_client(GET_QUERY, {"slug": "nobody/nothing"})
    assert result["data"]["package"] is None


@pytest.mark.django_db(transaction=True)
def test_search_finds_by_description(graphql_client):
    token = _make_publisher(graphql_client, "search@test.com", "searchpub")
    graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "unique-widget", "kind": "skill", "description": "uniquexyz tool",
        "version": "0.1.0", "manifest": {"skill_file": "s.py", "trigger_phrase": "/u"},
    }}, token=token)
    result = graphql_client(SEARCH_QUERY, {"q": "uniquexyz"})
    assert result["data"]["searchPackages"]["total"] >= 1
