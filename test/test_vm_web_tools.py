import asyncio
import json

import httpx
import pytest

from src.agent.vm import bridge, web_tools
from src.common.citations import extract_citations_from_tool_content


def response(html):
    return httpx.Response(200, headers={"Content-Type": "text/html; charset=utf-8"},
                          stream=httpx.ByteStream(html.encode()))


def test_web_search_and_fetch_use_the_sandbox_gateway_and_return_sources(monkeypatch):
    real_client = httpx.AsyncClient
    visits = []

    def handler(request):
        visits.append(str(request.url))
        assert request.method == "GET"
        assert "Authorization" not in request.headers and "Cookie" not in request.headers
        if request.url.host == "www.bing.com":
            assert request.url.params["q"] == "accounting guide"
            return httpx.Response(302, headers={"Location": str(request.url.copy_with(host="cn.bing.com")),
                                                "Set-Cookie": "cookie=discard"})
        if request.url.host == "cn.bing.com":
            return httpx.Response(200, headers={"Content-Type": "text/xml"},
                                  stream=httpx.ByteStream(b"<rss><channel><item><title>Guide</title>"
                                                          b"<link>https://example.org/guide</link></item></channel></rss>"))
        return response("<title>Guide</title><script>hidden()</script><main>公开指南</main>")

    def fake_client(**kwargs):
        assert kwargs.pop("proxy") == "http://127.0.0.1:18080"
        assert kwargs["trust_env"] is False and kwargs["follow_redirects"] is False
        return real_client(transport=httpx.MockTransport(handler), **kwargs)

    monkeypatch.setattr(httpx, "AsyncClient", fake_client)
    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.setenv("TASI_SESSION_WEB", "1")
    search = asyncio.run(web_tools.WebSearchTool().execute("accounting guide"))
    assert search.success
    url = json.loads(search.content)["results"][0]["url"]
    fetch = asyncio.run(web_tools.WebFetchTool().execute(url))
    assert json.loads(fetch.content) == {"title": "Guide", "url": "https://example.org/guide", "text": "公开指南"}
    assert extract_citations_from_tool_content(fetch.content)[0]["metadata"]["url"] == url
    assert len(visits) == 3


def test_web_search_can_use_the_alternate_provider(monkeypatch):
    def handler(request):
        if request.url.host == "www.bing.com":
            return httpx.Response(503)
        assert request.url.host == "html.duckduckgo.com"
        return response('<a class="result__a" href="//duckduckgo.com/l/?uddg=https%3A%2F%2Fexample.org%2Fguide">Guide</a>')

    monkeypatch.setattr(web_tools, "_client", lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    search = asyncio.run(web_tools.WebSearchTool().execute("accounting guide"))
    assert json.loads(search.content) == {
        "provider": "DuckDuckGo", "results": [{"title": "Guide", "url": "https://example.org/guide"}],
    }


@pytest.mark.parametrize("url", ["file:///etc/passwd", "http://127.0.0.1:8765/mcp", "https://user:pass@example.org/",
                                "http://169.254.169.254/", "https://local.internal/"])
def test_web_fetch_rejects_unsafe_urls_before_any_request(monkeypatch, url):
    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.setenv("TASI_SESSION_WEB", "1")
    monkeypatch.setattr(httpx.AsyncClient, "stream", lambda *_: pytest.fail("unexpected HTTP request"))
    assert not asyncio.run(web_tools.WebFetchTool().execute(url)).success


def test_web_fetch_does_not_follow_redirects_to_private_targets(monkeypatch):
    calls = []
    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(302, headers={"Location": "http://10.1.2.3/"})
    monkeypatch.setattr(web_tools, "_client", lambda: httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    assert not asyncio.run(web_tools.WebFetchTool().execute("https://example.org/")).success
    assert calls == ["https://example.org/"]


def test_offline_worker_cannot_open_the_web(monkeypatch):
    monkeypatch.setattr(bridge, "channel", object())
    monkeypatch.delenv("TASI_SESSION_WEB", raising=False)
    monkeypatch.setattr(httpx, "AsyncClient", lambda **_: pytest.fail("offline worker opened HTTP client"))
    assert "network access" in asyncio.run(web_tools.WebSearchTool().execute("report")).error
