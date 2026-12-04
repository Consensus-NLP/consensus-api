"""Watch a list of topics for newly published papers and write a Markdown digest.

Run it on a schedule (cron, GitHub Actions, a Vercel Schedule...). Each run searches every
topic for papers from the last LOOKBACK_DAYS, skips anything already reported, and
writes the new papers to digest.md. Seen papers are tracked in seen.json.

Usage:
    python monitor.py topics.txt --lookback-days 30
"""

import argparse
import datetime as dt
import json
import os
import time
from pathlib import Path

import requests

API_URL = "https://api.consensus.app/v1/search"


def search(params: dict) -> list[dict]:
    headers = {"x-api-key": os.environ["CONSENSUS_API_KEY"]}
    for attempt in range(2):
        resp = requests.get(API_URL, headers=headers, params=params, timeout=60)
        if resp.status_code == 429 and attempt == 0:
            time.sleep(float(resp.headers.get("retry-after", 2)))
            continue
        resp.raise_for_status()
        return resp.json()["results"]
    resp.raise_for_status()
    return []


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("topics_file", help="one search query per line; # starts a comment")
    parser.add_argument("--lookback-days", type=int, default=30)
    parser.add_argument("--state", default="seen.json")
    parser.add_argument("--out", default="digest.md")
    args = parser.parse_args()

    topics = [
        line.strip()
        for line in Path(args.topics_file).read_text().splitlines()
        if line.strip() and not line.startswith("#")
    ]
    state_path = Path(args.state)
    seen: set[str] = set(json.loads(state_path.read_text())) if state_path.exists() else set()

    since = dt.date.today() - dt.timedelta(days=args.lookback_days)
    sections = []
    total_new = 0

    for i, topic in enumerate(topics):
        if i:
            time.sleep(1.1)  # the API allows 1 request per second
        papers = search({"query": topic, "year_min": since.year, "month_min": since.month, "page_size": 20})
        new = [p for p in papers if p["paper_id"] not in seen]
        seen.update(p["paper_id"] for p in new)
        total_new += len(new)
        if not new:
            continue
        lines = [f"## {topic}\n"]
        for p in new:
            meta = ", ".join(
                str(x)
                for x in [p.get("journal_name"), p.get("publish_date") or p.get("publish_year"), p.get("study_type")]
                if x
            )
            lines.append(f"- **[{p['title']}]({p['url']})** ({meta})")
            if p.get("takeaway"):
                lines.append(f"  {p['takeaway']}")
        sections.append("\n".join(lines))

    header = f"# Research digest, {dt.date.today():%Y-%m-%d}\n\n{total_new} new papers across {len(topics)} topics since {since:%Y-%m-%d}.\n"
    Path(args.out).write_text(header + "\n" + "\n\n".join(sections) + "\n", encoding="utf-8")
    state_path.write_text(json.dumps(sorted(seen), indent=0))
    print(f"{total_new} new papers -> {args.out}")


if __name__ == "__main__":
    main()
