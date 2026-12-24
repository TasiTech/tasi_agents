"""Bounded, read-only web retrieval via the sandbox's existing HTTP gateway."""

import asyncio
import ipaddress
import json
import os
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit, urlunsplit

from src.agent.tools.base_tool import BaseTool, ToolResult
from . import bridge

_DUCKDUCKGO_HOST = "html.duckduckgo.com"
_DUCKDUCKGO_URL = f"https://{_DUCKDUCKGO_HOST}/html/"
_BING_URL = "https://www.bing.com/search"
_BING_HOSTS = {"www.bing.com", "cn.bing.com", "bing.com"}
_MAX_BODY = 512 * 1024
_MAX_TEXT = 14000
_TEXT_TYPES = {"text/html", "text/plain", "text/markdown", "text/csv", "text/xml",
               "application/xhtml+xml", "application/json", "application/xml", "application/rss+xml"}
_REDIRECTS = {301, 302, 303, 307, 308}


def _url(value):
    if (not isinstance(value, str) or len(value) > 4096
            or any(character.isspace() or ord(character) < 32 for character in value) or "\\" in value):
        raise ValueError("Provide a valid HTTP or HTTPS URL")
    parts = urlsplit(value)
    host = (parts.hostname or "").lower().rstrip(".")
    if (parts.scheme not in {"http", "https"} or not host or parts.username is not None
            or parts.password is not None or parts.port == 0 or parts.netloc.endswith(":")
            or "." not in host or host.endswith((".localhost", ".local", ".internal"))):
        raise ValueError("Provide an HTTP or HTTPS URL allowed for public web retrieval")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        pass  # The gateway checks the resolved addresses before connecting.
    else:
        if ip.version != 4 or not ip.is_global or ip.is_multicast or ip.is_reserved:
            raise ValueError("Private and special-purpose IP addresses cannot be opened by web tools")
    return urlunsplit((parts.scheme, parts.netloc, parts.path, parts.query, ""))


def _client():
    import httpx

    if bridge.channel is None or os.getenv("TASI_SESSION_WEB") != "1":
        raise PermissionError("Web tools require network access in the current sandbox")
    return httpx.AsyncClient(proxy="http://127.0.0.1:18080", trust_env=False,
                             follow_redirects=False, timeout=8,
                             headers={"Accept-Encoding": "identity", "User-Agent": "TASI-Agents Web Retrieval"})


async def _download(url, *, search_hosts=()):
    async with asyncio.timeout(16), _client() as client:
        for _ in range(5):
            url = _url(url)
            if search_hosts and (urlsplit(url).scheme != "https" or urlsplit(url).netloc not in search_hosts):
                raise ValueError("Search service redirected outside its configured origin")
            client.cookies.clear()
            async with client.stream("GET", url) as response:
                if response.status_code in _REDIRECTS and response.headers.get("location"):
                    url = urljoin(url, response.headers["location"])
                    continue
                if response.status_code != 200:
                    raise ValueError(f"Web service returned HTTP {response.status_code}")
                mime = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                if mime not in _TEXT_TYPES or response.headers.get("content-encoding", "identity").lower() != "identity":
                    raise ValueError("Only plain text and HTML responses without compression are supported")
                data = bytearray()
                truncated = False
                async for chunk in response.aiter_raw(chunk_size=16384):
                    remaining = _MAX_BODY - len(data)
                    data.extend(chunk[:remaining])
                    if len(chunk) > remaining:
                        truncated = True
                        break
                return url, mime, data.decode(response.encoding or "utf-8", errors="replace"), truncated
    raise ValueError("Web page exceeded the redirect limit")


def _document(text):
    from lxml import html

    return html.document_fromstring(text) if text.strip() else html.document_fromstring("<html></html>")


def _page_text(text):
    page = _document(text)
    title = " ".join(page.xpath("string(//title)").split())[:240]
    for node in page.xpath("//script|//style|//noscript|//iframe|//template|//nav|//footer|//form|//*[@hidden]"):
        node.drop_tree()
    region = page.xpath("(//main|//article)[1]") or page.xpath("//body")
    body = region[0] if region else page
    return title, " ".join(" ".join(body.itertext()).split())


def _rss_results(text, limit):
    from defusedxml import ElementTree

    feed = ElementTree.fromstring(text)
    results = {}
    for item in feed.findall("./channel/item"):
        try:
            url = _url((item.findtext("link") or "").strip())
        except ValueError:
            continue
        title = " ".join((item.findtext("title") or "").split())[:240]
        if title:
            results.setdefault(url, {"title": title, "url": url})
        if len(results) >= limit:
            break
    return list(results.values())


def _search_results(text, limit):
    page = _document(text)
    links = page.xpath("//a[contains(concat(' ', normalize-space(@class), ' '), ' result__a ')]")
    results = {}
    for link in links:
        if any("result--ad" in node.get("class", "").split() for node in link.iterancestors()):
            continue
        try:
            # DuckDuckGo may wrap organic links in its own redirect.
            raw = link.get("href", "")
            target = urlsplit(urljoin(_DUCKDUCKGO_URL, raw))
            if target.hostname in {_DUCKDUCKGO_HOST, "duckduckgo.com"} and target.path == "/l/":
                raw = parse_qs(target.query).get("uddg", [""])[0]
            url = _url(raw)
        except ValueError:
            continue
        title = " ".join(link.text_content().split())[:240]
        if title:
            results.setdefault(url, {"title": title, "url": url})
        if len(results) >= limit:
            break
    return list(results.values())


class WebSearchTool(BaseTool):
    name = "web_search"
    description = "Search the public web for sources. Returns source titles and URLs for follow-up with web_fetch."
    parameters = {"type": "object", "properties": {
        "query": {"type": "string", "maxLength": 400},
        "limit": {"type": "integer", "minimum": 1, "maximum": 10, "default": 5},
    }, "required": ["query"], "additionalProperties": False}

    async def execute(self, query, limit=5, **kwargs):
        if not isinstance(query, str) or not query.strip() or len(query) > 400 or type(limit) is not int or not 1 <= limit <= 10:
            return ToolResult(success=False, error="Provide a search query and a result limit between 1 and 10")
        query = query.strip()
        providers = (
            ("Bing", _BING_URL + "?" + urlencode({"format": "rss", "q": query}), _BING_HOSTS, _rss_results),
            ("DuckDuckGo", _DUCKDUCKGO_URL + "?" + urlencode({"q": query}), {_DUCKDUCKGO_HOST}, _search_results),
        )
        timed_out = False
        try:
            async with asyncio.timeout(24):
                for provider, url, hosts, parse in providers:
                    try:
                        _, _, text, _ = await _download(url, search_hosts=hosts)
                        results = parse(text, limit)
                    except PermissionError as exc:
                        return ToolResult(success=False, error=str(exc))
                    except TimeoutError:
                        timed_out = True
                        continue
                    except Exception:
                        continue
                    if results:
                        return ToolResult(success=True, content=json.dumps(
                            {"provider": provider, "results": results}, ensure_ascii=False))
        except TimeoutError:
            timed_out = True
        return ToolResult(success=False, timed_out=timed_out,
                          error="Web search timed out" if timed_out else "Web search providers returned no usable results")


class WebFetchTool(BaseTool):
    name = "web_fetch"
    description = "Read an HTTP or HTTPS page as bounded source text, with its title and final URL."
    parameters = {"type": "object", "properties": {"url": {"type": "string", "maxLength": 4096}},
                  "required": ["url"], "additionalProperties": False}

    async def execute(self, url, **kwargs):
        try:
            url, mime, text, truncated = await _download(url)
            title, body = _page_text(text) if mime in {"text/html", "application/xhtml+xml"} else ("", text.strip())
            if not body:
                return ToolResult(success=False, error="Web page did not contain readable text")
            content = {"title": title, "url": url, "text": body[:_MAX_TEXT]}
            return ToolResult(success=True, content=json.dumps(content, ensure_ascii=False),
                              truncated=truncated or len(body) > _MAX_TEXT)
        except TimeoutError:
            return ToolResult(success=False, timed_out=True, error="Web page request timed out")
        except (PermissionError, ValueError) as exc:
            return ToolResult(success=False, error=str(exc))
        except Exception:
            return ToolResult(success=False, error="Web page could not be retrieved")
