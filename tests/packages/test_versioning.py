import pytest

from apps.users.security import create_access_token
from tests.factories import make_user

CLAIM = "mutation C($u: String!){claimUsername(username:$u){id}}"
SUBMIT = """mutation S($i: SubmitPackageInput!){submitPackage(input: $i){slug}}"""
PUB_VER = """
mutation PV($slug: String!, $input: PublishVersionInput!) {
  publishVersion(slug: $slug, input: $input) { version }
}
"""
YANK = """
mutation Y($slug: String!, $ver: String!) {
  yankVersion(slug: $slug, version: $ver)
}
"""
VERSIONS = """
query V($slug: String!) {
  packageVersions(slug: $slug) { version }
}
"""

MANIFEST = {"skill_file": "s.py", "trigger_phrase": "/s"}


def _setup(graphql_client, email, username):
    user = make_user(email=email)
    token = create_access_token(str(user.id))
    graphql_client(CLAIM, {"u": username}, token=token)
    graphql_client(SUBMIT, {"i": {
        "name": "versioned", "kind": "skill", "description": "v",
        "version": "1.0.0", "manifest": MANIFEST,
    }}, token=token)
    return token, f"{username}/versioned"


@pytest.mark.django_db(transaction=True)
def test_publish_new_version(graphql_client):
    token, slug = _setup(graphql_client, "ver@test.com", "verpub")
    result = graphql_client(PUB_VER, {"slug": slug, "input": {"version": "1.1.0", "manifest": MANIFEST}}, token=token)
    assert result["data"]["publishVersion"]["version"] == "1.1.0"


@pytest.mark.django_db(transaction=True)
def test_publish_duplicate_version_fails(graphql_client):
    token, slug = _setup(graphql_client, "dupver@test.com", "dupverpub")
    result = graphql_client(PUB_VER, {"slug": slug, "input": {"version": "1.0.0", "manifest": MANIFEST}}, token=token)
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_yank_version(graphql_client):
    token, slug = _setup(graphql_client, "yank@test.com", "yankpub")
    graphql_client(PUB_VER, {"slug": slug, "input": {"version": "2.0.0", "manifest": MANIFEST}}, token=token)
    result = graphql_client(YANK, {"slug": slug, "ver": "2.0.0"}, token=token)
    assert result["data"]["yankVersion"] is True
    versions = graphql_client(VERSIONS, {"slug": slug})
    version_nums = [v["version"] for v in versions["data"]["packageVersions"]]
    assert "2.0.0" not in version_nums
