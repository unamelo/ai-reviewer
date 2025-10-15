from services.publisher.factory import get_publisher
from services.publisher.bitbucket import BitbucketPublisher
from services.publisher.bitbucket_api import BitbucketAPIPublisher


def test_factory_stub():
    pub = get_publisher("stub")
    assert isinstance(pub, BitbucketPublisher)


def test_factory_api(monkeypatch):
    monkeypatch.setenv("BITBUCKET_WORKSPACE", "w")
    monkeypatch.setenv("BITBUCKET_REPO_SLUG", "r")
    monkeypatch.setenv("BITBUCKET_TOKEN", "t")
    pub = get_publisher("api")
    assert isinstance(pub, BitbucketAPIPublisher)

