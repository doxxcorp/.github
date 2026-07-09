#!/usr/bin/env python3
"""Collect structured data from websites and export to CSV."""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (compatible; website-to-csv/1.0; +https://github.com/doxxcorp)"
    ),
    "Accept": "text/html,application/xhtml+xml,application/json",
}


class LinkExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[dict[str, str]] = []
        self._current_href: str | None = None
        self._current_text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag != "a":
            return
        href = dict(attrs).get("href")
        if href:
            self._current_href = href
            self._current_text = []

    def handle_data(self, data: str) -> None:
        if self._current_href is not None:
            self._current_text.append(data.strip())

    def handle_endtag(self, tag: str) -> None:
        if tag != "a" or self._current_href is None:
            return
        text = " ".join(part for part in self._current_text if part)
        self.links.append({"href": self._current_href, "text": text})
        self._current_href = None
        self._current_text = []


def fetch(url: str, timeout: int = 30) -> requests.Response:
    response = requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)
    response.raise_for_status()
    return response


def github_org_repos(org: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    page = 1
    while True:
        data = fetch(
            f"https://api.github.com/orgs/{org}/repos?per_page=100&page={page}",
            timeout=30,
        ).json()
        if not data:
            break
        for repo in data:
            rows.append(
                {
                    "name": repo.get("name", ""),
                    "full_name": repo.get("full_name", ""),
                    "description": repo.get("description") or "",
                    "url": repo.get("html_url", ""),
                    "language": repo.get("language") or "",
                    "stars": repo.get("stargazers_count", 0),
                    "forks": repo.get("forks_count", 0),
                    "open_issues": repo.get("open_issues_count", 0),
                    "default_branch": repo.get("default_branch", ""),
                    "updated_at": repo.get("updated_at", ""),
                    "private": repo.get("private", False),
                }
            )
        if len(data) < 100:
            break
        page += 1
    return rows


def extract_tables(html: str, base_url: str) -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "lxml")
    rows: list[dict[str, str]] = []
    for table_index, table in enumerate(soup.find_all("table"), start=1):
        headers = [
            cell.get_text(" ", strip=True)
            for cell in table.find("tr").find_all(["th", "td"])
        ]
        if not headers:
            continue
        for row in table.find_all("tr")[1:]:
            cells = row.find_all(["th", "td"])
            if not cells:
                continue
            record = {"table_index": str(table_index)}
            for header, cell in zip(headers, cells):
                key = re.sub(r"\s+", "_", header.lower()) or "column"
                link = cell.find("a")
                value = cell.get_text(" ", strip=True)
                if link and link.get("href"):
                    record[f"{key}_url"] = urljoin(base_url, link["href"])
                record[key] = value
            rows.append(record)
    return rows


def extract_links(html: str, base_url: str) -> list[dict[str, str]]:
    parser = LinkExtractor()
    parser.feed(html)
    seen: set[str] = set()
    rows: list[dict[str, str]] = []
    for link in parser.links:
        absolute = urljoin(base_url, link["href"])
        if absolute in seen:
            continue
        seen.add(absolute)
        rows.append({"text": link["text"], "url": absolute})
    return rows


def extract_headings(html: str) -> list[dict[str, str]]:
    soup = BeautifulSoup(html, "lxml")
    rows: list[dict[str, str]] = []
    for level in range(1, 7):
        for heading in soup.find_all(f"h{level}"):
            rows.append(
                {
                    "level": f"h{level}",
                    "text": heading.get_text(" ", strip=True),
                }
            )
    return rows


def write_csv(path: str, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError("No rows to write")

    fieldnames: list[str] = []
    for row in rows:
        for key in row:
            if key not in fieldnames:
                fieldnames.append(key)

    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def is_github_org_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.netloc not in {"github.com", "www.github.com"}:
        return False
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    return len(parts) == 1


def detect_mode(url: str, mode: str) -> str:
    if mode != "auto":
        return mode
    parsed = urlparse(url)
    if parsed.netloc == "api.github.com" and "/repos" in parsed.path:
        return "json"
    if is_github_org_url(url):
        return "github-org"
    return "tables"


def collect(url: str, mode: str) -> list[dict[str, Any]]:
    resolved_mode = detect_mode(url, mode)

    if resolved_mode == "github-org":
        org = urlparse(url).path.strip("/").split("/")[0]
        return github_org_repos(org)

    response = fetch(url)
    content_type = response.headers.get("Content-Type", "")

    if resolved_mode == "json" or "application/json" in content_type:
        payload = response.json()
        if isinstance(payload, list):
            return [item if isinstance(item, dict) else {"value": item} for item in payload]
        if isinstance(payload, dict):
            for key in ("items", "data", "results", "records"):
                if isinstance(payload.get(key), list):
                    return payload[key]
            return [payload]
        return [{"value": payload}]

    html = response.text
    if resolved_mode == "links":
        return extract_links(html, url)
    if resolved_mode == "headings":
        return extract_headings(html)

    # Default: tables, with links fallback.
    rows = extract_tables(html, url)
    if rows:
        return rows
    return extract_links(html, url)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Collect data from a website and save it as CSV.",
    )
    parser.add_argument("url", help="Website or API URL to scrape")
    parser.add_argument(
        "-o",
        "--output",
        default="output.csv",
        help="Output CSV file path (default: output.csv)",
    )
    parser.add_argument(
        "-m",
        "--mode",
        choices=["auto", "tables", "links", "headings", "json", "github-org"],
        default="auto",
        help="Extraction mode (default: auto)",
    )
    parser.add_argument(
        "--preview",
        action="store_true",
        help="Print the first five rows as JSON instead of writing a file",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        rows = collect(args.url, args.mode)
    except requests.RequestException as exc:
        print(f"Request failed: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if args.preview:
        print(json.dumps(rows[:5], indent=2))
        print(f"\n{len(rows)} total rows")
        return 0

    write_csv(args.output, rows)
    print(f"Wrote {len(rows)} rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
