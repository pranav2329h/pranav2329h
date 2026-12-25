#!/usr/bin/env python3
"""Fetch account totals and language bytes -> data/analytics.json.

Languages are summed over my own public repos (forks excluded). If any request
fails the previous file is kept, so the card never shows partial numbers.
"""
import json
import os
from collections import Counter

import requests

from fetch_repos import github_headers
from theme import DATA, load_profile

API = "https://api.github.com"


def get(url, **params):
    r = requests.get(url, params=params, headers=github_headers(), timeout=30)
    r.raise_for_status()
    return r.json()


def main():
    owner = os.getenv("GITHUB_USERNAME", load_profile()["handle"])
    try:
        repos, page = [], 1
        while batch := get(f"{API}/users/{owner}/repos", type="owner", per_page=100, page=page):
            repos += batch
            page += 1
            if len(batch) < 100:
                break
        languages = Counter()
        for repo in repos:
            if not repo["fork"] and repo["language"]:
                languages.update(get(f"{API}/repos/{owner}/{repo['name']}/languages"))
        data = {
            "commits": get(f"{API}/search/commits", q=f"author:{owner}", per_page=1)["total_count"],
            "pull_requests": get(f"{API}/search/issues", q=f"author:{owner} type:pr", per_page=1)["total_count"],
            "languages": dict(languages.most_common()),
        }
    except requests.RequestException as exc:
        print(f"warning: analytics: {exc}; keeping previous data")
        return
    (DATA / "analytics.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"Saved analytics for {len(repos)} repos")


if __name__ == "__main__":
    main()
