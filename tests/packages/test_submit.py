import pytest

from apps.users.security import create_access_token
from tests.factories import make_user

CLAIM_MUTATION = """
mutation Claim($username: String!) {
  claimUsername(username: $username) { id username }
}
"""

SUBMIT_MUTATION = """
mutation Submit($input: SubmitPackageInput!) {
  submitPackage(input: $input) {
    slug
    kind
    description
    tags
    downloadCount
  }
}
"""

SKILL_MANIFEST = {"skill_file": "skill.py", "trigger_phrase": "/my-skill"}
AGENT_MANIFEST = {"agent_file": "agent.py"}
MCP_MANIFEST = {"server_command": "node", "args": ["server.js"]}


def _setup_publisher(graphql_client, email="pub@test.com", username="testpub"):
    user = make_user(email=email)
    token = create_access_token(str(user.id))
    graphql_client(CLAIM_MUTATION, {"username": username}, token=token)
    return token


@pytest.mark.django_db(transaction=True)
def test_submit_skill_package(graphql_client):
    token = _setup_publisher(graphql_client)
    result = graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "my-skill", "kind": "skill", "description": "A great skill",
        "version": "0.1.0", "manifest": SKILL_MANIFEST, "tags": ["utility"],
    }}, token=token)
    data = result["data"]["submitPackage"]
    assert data["slug"] == "testpub/my-skill"
    assert data["kind"] == "skill"
    assert "utility" in data["tags"]


@pytest.mark.django_db(transaction=True)
def test_submit_agent_package(graphql_client):
    token = _setup_publisher(graphql_client, "agent@test.com", "agentpub")
    result = graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "my-agent", "kind": "agent", "description": "An agent",
        "version": "1.0.0", "manifest": AGENT_MANIFEST,
    }}, token=token)
    assert result["data"]["submitPackage"]["kind"] == "agent"


@pytest.mark.django_db(transaction=True)
def test_submit_mcp_package(graphql_client):
    token = _setup_publisher(graphql_client, "mcp@test.com", "mcppub")
    result = graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "my-mcp", "kind": "mcp_extension", "description": "MCP tool",
        "version": "0.1.0", "manifest": MCP_MANIFEST,
    }}, token=token)
    assert result["data"]["submitPackage"]["kind"] == "mcp_extension"


@pytest.mark.django_db(transaction=True)
def test_submit_duplicate_slug_fails(graphql_client):
    token = _setup_publisher(graphql_client, "dup@test.com", "duppub")
    input_data = {"name": "dup-skill", "kind": "skill", "description": "x",
                  "version": "0.1.0", "manifest": SKILL_MANIFEST}
    graphql_client(SUBMIT_MUTATION, {"input": input_data}, token=token)
    result = graphql_client(SUBMIT_MUTATION, {"input": input_data}, token=token)
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_submit_requires_publisher_profile(graphql_client):
    user = make_user(email="nopub@test.com")
    token = create_access_token(str(user.id))
    result = graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "x", "kind": "skill", "description": "x",
        "version": "0.1.0", "manifest": SKILL_MANIFEST,
    }}, token=token)
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_submit_invalid_manifest_fails(graphql_client):
    token = _setup_publisher(graphql_client, "bad@test.com", "badpub")
    result = graphql_client(SUBMIT_MUTATION, {"input": {
        "name": "bad", "kind": "skill", "description": "x",
        "version": "0.1.0", "manifest": {"wrong_field": "x"},
    }}, token=token)
    assert result.get("errors")
