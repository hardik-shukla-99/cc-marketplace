import pytest

from apps.packages.models import Package
from apps.users.security import create_access_token
from tests.factories import make_user

CLAIM = "mutation C($u: String!){claimUsername(username:$u){id}}"
SUBMIT = "mutation S($i: SubmitPackageInput!){submitPackage(input: $i){slug downloadCount}}"
RECORD = """
mutation R($slug: String!, $ver: String!) {
  recordDownload(slug: $slug, version: $ver) {
    packageSlug
    version
    recorded
  }
}
"""
GET_PKG = "query G($s: String!){package(slug: $s){downloadCount}}"

MANIFEST = {"skill_file": "s.py", "trigger_phrase": "/s"}


def _setup_package(graphql_client):
    user = make_user(email="dl@test.com")
    token = create_access_token(str(user.id))
    graphql_client(CLAIM, {"u": "dlpub"}, token=token)
    graphql_client(SUBMIT, {"i": {
        "name": "downloadme", "kind": "skill", "description": "d",
        "version": "0.1.0", "manifest": MANIFEST,
    }}, token=token)
    return "dlpub/downloadme", token


@pytest.mark.django_db(transaction=True)
def test_anonymous_download(graphql_client):
    slug, _ = _setup_package(graphql_client)
    result = graphql_client(RECORD, {"slug": slug, "ver": "0.1.0"})
    data = result["data"]["recordDownload"]
    assert data["recorded"] is True
    assert data["packageSlug"] == slug


@pytest.mark.django_db(transaction=True)
def test_authenticated_download(graphql_client):
    slug, token = _setup_package(graphql_client)
    result = graphql_client(RECORD, {"slug": slug, "ver": "0.1.0"}, token=token)
    assert result["data"]["recordDownload"]["recorded"] is True


@pytest.mark.django_db(transaction=True)
def test_download_nonexistent_package_fails(graphql_client):
    result = graphql_client(RECORD, {"slug": "nobody/nothing", "ver": "0.1.0"})
    assert result.get("errors")


@pytest.mark.django_db(transaction=True)
def test_download_nonexistent_version_fails(graphql_client):
    slug, _ = _setup_package(graphql_client)
    result = graphql_client(RECORD, {"slug": slug, "ver": "99.0.0"})
    assert result.get("errors")
