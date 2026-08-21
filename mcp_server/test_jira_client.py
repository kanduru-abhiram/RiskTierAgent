from jira_client import JiraClient, JiraClientError


class FakeResponse:
    def __init__(self, status_code=200, data=None, text=""):
        self.status_code = status_code
        self._data = data or {}
        self.text = text
        self.content = b"x"

    @property
    def is_error(self):
        return self.status_code >= 400

    def json(self):
        return self._data


def test_search_issues_paginates(monkeypatch):
    calls = []
    pages = [
        {"issues": [{"id": str(i)} for i in range(100)], "isLast": False, "nextPageToken": "p2"},
        {"issues": [{"id": str(i)} for i in range(100, 152)], "isLast": True},
    ]

    def fake_request(method, url, **kwargs):
        calls.append(kwargs["json"])
        return FakeResponse(data=pages[len(calls) - 1])

    import jira_client
    monkeypatch.setattr(jira_client.httpx, "request", fake_request)
    client = JiraClient("https://example.atlassian.net", "u@example.com", "token")
    result = client.search_issues(jql='issuetype = "Test Case"', fetch_all=True)

    assert result["total"] == 152
    assert result["returned"] == 152
    assert result["is_complete"] is True
    assert calls[1]["nextPageToken"] == "p2"


def test_count_issues(monkeypatch):
    pages = [
        {"issues": [{"id": str(i)} for i in range(100)], "isLast": False, "nextPageToken": "p2"},
        {"issues": [{"id": str(i)} for i in range(100, 152)], "isLast": True},
    ]
    index = {"value": 0}

    def fake_request(method, url, **kwargs):
        page = pages[index["value"]]
        index["value"] += 1
        return FakeResponse(data=page)

    import jira_client
    monkeypatch.setattr(jira_client.httpx, "request", fake_request)
    client = JiraClient("https://example.atlassian.net", "u@example.com", "token")
    result = client.count_issues(jql='issuetype = "Test Case"')

    assert result == {"count": 152, "is_exact": True}


def test_client_rejects_missing_env(monkeypatch):
    monkeypatch.delenv("JIRA_BASE_URL", raising=False)
    monkeypatch.delenv("JIRA_EMAIL", raising=False)
    monkeypatch.delenv("JIRA_API_TOKEN", raising=False)
    try:
        JiraClient.from_env()
    except JiraClientError as exc:
        assert "JIRA_BASE_URL" in str(exc)
    else:
        raise AssertionError("Expected JiraClientError")
