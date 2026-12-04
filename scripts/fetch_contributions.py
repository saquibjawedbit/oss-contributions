"""Fetch merged and open upstream pull requests for the dashboard."""

import json
import os
import urllib.parse
import urllib.request
from datetime import datetime, timezone

USER = "saquibjawedbit"
# Own, work, college and friends' repos are not upstream open-source contributions.
EXCLUDE_OWNERS = {
    USER.lower(), "ping-browser", "darp-bit", "mocklly", "adnan2k5", "ayush-aditya",
    "bitwebapp", "samyamabypreeti", "ieeebitmesra", "nischal07bot", "unesquo",
    "masterk0927", "anishmehta24", "shivamsharma43",
}
OUT = os.path.join(os.path.dirname(__file__), "..", "site", "data", "contributions.json")


def search(query: str) -> list[dict]:
    items, page = [], 1
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "oss-dashboard"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    while True:
        url = "https://api.github.com/search/issues?" + urllib.parse.urlencode(
            {"q": query, "per_page": 100, "page": page, "sort": "updated"}
        )
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers)) as r:
            data = json.load(r)
        items += data["items"]
        if len(data["items"]) < 100 or page == 10:
            return items
        page += 1


def keep(item: dict) -> bool:
    repo = item["repository_url"].split("/repos/")[1]
    owner = repo.split("/")[0].lower()
    return owner not in EXCLUDE_OWNERS and "awesome" not in repo.lower()


def row(item: dict, state: str) -> dict:
    repo = item["repository_url"].split("/repos/")[1]
    merged = (item.get("pull_request") or {}).get("merged_at")
    return {
        "repo": repo,
        "number": item["number"],
        "title": item["title"],
        "url": item["html_url"],
        "state": state,
        "date": (merged or item["created_at"])[:10],
    }


def main() -> None:
    merged = [row(i, "merged") for i in search(f"author:{USER} type:pr is:merged") if keep(i)]
    opened = [row(i, "open") for i in search(f"author:{USER} type:pr is:open") if keep(i)]
    prs = sorted(merged + opened, key=lambda p: p["date"], reverse=True)
    data = {
        "user": USER,
        "updated": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "merged": len(merged),
        "open": len(opened),
        "repos": len({p["repo"] for p in merged}),
        "prs": prs,
    }
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print(f"{len(merged)} merged, {len(opened)} open")


if __name__ == "__main__":
    main()
