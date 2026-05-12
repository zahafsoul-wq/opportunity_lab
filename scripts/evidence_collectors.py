import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path


USER_AGENT = "ai-opportunity-lab/0.1 evidence collector"


@dataclass
class HttpResult:
    url: str
    status: int
    body: str
    content_type: str


class LinkTextParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self._current_href = None
        self._current_text = []

    def handle_starttag(self, tag, attrs):
        if tag != "a":
            return
        href = dict(attrs).get("href")
        if href:
            self._current_href = href
            self._current_text = []

    def handle_data(self, data):
        if self._current_href:
            self._current_text.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self._current_href:
            text = " ".join(part.strip() for part in self._current_text if part.strip())
            self.links.append({"href": self._current_href, "text": text})
            self._current_href = None
            self._current_text = []


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def slug(value):
    cleaned = re.sub(r"[^a-zA-Z0-9]+", "-", value.lower()).strip("-")
    return cleaned[:80] or "evidence"


def request_url(url, headers=None, timeout=30):
    request_headers = {"User-Agent": USER_AGENT, "Accept": "application/json,text/html;q=0.9,*/*;q=0.8"}
    request_headers.update(headers or {})
    request = urllib.request.Request(url, headers=request_headers)

    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            body = response.read().decode(charset, errors="replace")
            return HttpResult(
                url=response.geturl(),
                status=response.status,
                body=body,
                content_type=response.headers.get("content-type", ""),
            )
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        return HttpResult(url=url, status=error.code, body=body, content_type=error.headers.get("content-type", ""))


def get_json(url, headers=None):
    result = request_url(url, headers=headers)
    if result.status >= 400:
        raise RuntimeError(f"HTTP {result.status} for {url}: {result.body[:200]}")
    return json.loads(result.body)


def raw_record(source, query, item, url=None, source_kind="api", extra=None):
    return {
        "collected_at": utc_now(),
        "source": source,
        "source_kind": source_kind,
        "query": query,
        "url": url,
        "raw": item,
        "collector": "scripts/evidence_collectors.py",
        "extra": extra or {},
    }


def collect_reddit(query, limit, config):
    subreddits = config.get("reddit_subreddits", [])
    records = []
    for subreddit in subreddits:
        params = urllib.parse.urlencode({
            "q": query,
            "restrict_sr": "1",
            "sort": "new",
            "limit": str(limit),
        })
        url = f"https://www.reddit.com/r/{subreddit}/search.json?{params}"
        data = get_json(url)
        for child in data.get("data", {}).get("children", []):
            item = child.get("data", {})
            permalink = item.get("permalink")
            item_url = f"https://www.reddit.com{permalink}" if permalink else item.get("url")
            records.append(raw_record("reddit", query, item, item_url, extra={"subreddit": subreddit}))
        time.sleep(config.get("request_delay_seconds", 1))
    return records


def collect_github_repositories(query, limit, config):
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    search_query = f"{query} language:Python OR language:TypeScript OR language:Go OR language:Rust"
    params = urllib.parse.urlencode({"q": search_query, "sort": "updated", "order": "desc", "per_page": str(limit)})
    url = f"https://api.github.com/search/repositories?{params}"
    data = get_json(url, headers=headers)
    return [
        raw_record("github_repositories", query, item, item.get("html_url"), extra={"api_url": url})
        for item in data.get("items", [])
    ]


def collect_github_issues(query, limit, config):
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    search_query = f"{query} is:issue"
    params = urllib.parse.urlencode({"q": search_query, "sort": "updated", "order": "desc", "per_page": str(limit)})
    url = f"https://api.github.com/search/issues?{params}"
    data = get_json(url, headers=headers)
    return [
        raw_record("github_issues", query, item, item.get("html_url"), extra={"api_url": url})
        for item in data.get("items", [])
    ]


def collect_hackernews(query, limit, config):
    params = urllib.parse.urlencode({"query": query, "tags": "story,comment", "hitsPerPage": str(limit)})
    url = f"https://hn.algolia.com/api/v1/search?{params}"
    data = get_json(url)
    return [
        raw_record("hackernews", query, item, item.get("url") or f"https://news.ycombinator.com/item?id={item.get('objectID')}")
        for item in data.get("hits", [])
    ]


def collect_npm(query, limit, config):
    params = urllib.parse.urlencode({"text": query, "size": str(limit)})
    url = f"https://registry.npmjs.org/-/v1/search?{params}"
    data = get_json(url)
    return [
        raw_record("npm", query, item, item.get("package", {}).get("links", {}).get("npm"), extra={"api_url": url})
        for item in data.get("objects", [])
    ]


def collect_pypi(query, limit, config):
    params = urllib.parse.urlencode({"q": query})
    url = f"https://pypi.org/search/?{params}"
    result = request_url(url, headers={"Accept": "text/html"})
    if result.status >= 400:
        raise RuntimeError(f"HTTP {result.status} for {url}: {result.body[:200]}")

    parser = LinkTextParser()
    parser.feed(result.body)
    package_links = []
    seen = set()
    for link in parser.links:
        href = link["href"]
        if not href.startswith("/project/") or href in seen:
            continue
        seen.add(href)
        package_links.append(link)
        if len(package_links) >= limit:
            break

    records = []
    for link in package_links:
        item_url = urllib.parse.urljoin("https://pypi.org", link["href"])
        records.append(raw_record("pypi", query, link, item_url, source_kind="html", extra={"search_url": url}))
    return records


def collect_producthunt(query, limit, config):
    token = os.environ.get("PRODUCT_HUNT_TOKEN")
    if not token:
        return [
            raw_record(
                "producthunt",
                query,
                {"skipped": True, "reason": "PRODUCT_HUNT_TOKEN is not set"},
                "https://api.producthunt.com/v2/api/graphql",
                extra={"requires_token": True},
            )
        ]

    search_graphql = {
        "query": """
        query SearchPosts($query: String!) {
          posts(first: 20, search: $query) {
            edges {
              node {
                id
                name
                tagline
                url
                website
                createdAt
                topics { edges { node { name } } }
              }
            }
          }
        }
        """,
        "variables": {"query": query},
    }
    fallback_graphql = {
        "query": """
        query RecentPosts($first: Int!) {
          posts(first: $first) {
            edges {
              node {
                id
                name
                tagline
                url
                website
                createdAt
                topics { edges { node { name } } }
              }
            }
          }
        }
        """,
        "variables": {"first": limit},
    }

    data = post_producthunt_graphql(search_graphql)
    used_fallback = False
    if data.get("errors"):
        data = post_producthunt_graphql(fallback_graphql)
        used_fallback = True

    edges = data.get("data", {}).get("posts", {}).get("edges", [])[:limit]
    return [
        raw_record("producthunt", query, edge.get("node", {}), edge.get("node", {}).get("url"), extra={"used_fallback": used_fallback})
        for edge in edges
    ]


def post_producthunt_graphql(payload):
    body = json.dumps(payload).encode("utf-8")
    token = os.environ["PRODUCT_HUNT_TOKEN"]
    request = urllib.request.Request(
        "https://api.producthunt.com/v2/api/graphql",
        data=body,
        headers={
            "User-Agent": USER_AGENT,
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8", errors="replace"))


def collect_project_pages(query, limit, config):
    records = []
    for url in config.get("ai_infra_project_pages", [])[:limit]:
        result = request_url(url, headers={"Accept": "text/html"})
        item = {
            "status": result.status,
            "content_type": result.content_type,
            "body_sample": result.body[:20000],
        }
        records.append(raw_record("ai_infra_project_pages", query, item, result.url, source_kind="html"))
        time.sleep(config.get("request_delay_seconds", 1))
    return records


COLLECTORS = {
    "reddit": collect_reddit,
    "github_repositories": collect_github_repositories,
    "github_issues": collect_github_issues,
    "hackernews": collect_hackernews,
    "npm": collect_npm,
    "pypi": collect_pypi,
    "producthunt": collect_producthunt,
    "ai_infra_project_pages": collect_project_pages,
}


def write_jsonl(records, raw_dir, source, query):
    raw_path = Path(raw_dir)
    raw_path.mkdir(parents=True, exist_ok=True)
    filename = f"{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{source}-{slug(query)}.jsonl"
    output_path = raw_path / filename
    with output_path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    return output_path
