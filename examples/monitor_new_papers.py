"""Watch the literature: report papers on a topic published since last month
that you haven't seen before. Run it on a schedule (cron, GitHub Actions,
Airflow) for drug-safety monitoring, competitive intelligence or a lab digest.

    python monitor_new_papers.py "semaglutide adverse events"

Seen DOIs are stored in seen_papers.json next to this script, so each run
only prints new papers. More: https://docs.consensus.app/use-cases/scheduled-research-pipeline
"""

import datetime as dt
import json
import pathlib
import sys

from consensus_api import search

query = " ".join(sys.argv[1:]) or "semaglutide adverse events"
state_file = pathlib.Path(__file__).with_name("seen_papers.json")
seen = set(json.loads(state_file.read_text())) if state_file.exists() else set()

# Look back to the start of last month.
today = dt.date.today()
start = (today.replace(day=1) - dt.timedelta(days=1)).replace(day=1)

body = search(query, year_min=start.year, month_min=start.month)

new = [p for p in body["results"] if (p.get("doi") or p["title"]) not in seen]
print(f"{len(new)} new papers for '{query}' since {start:%B %Y}\n")
for paper in new:
    print(f"- {paper['title']} ({paper.get('journal_name') or 'n/a'}, {paper.get('publish_year')})")
    print(f"  {paper.get('url')}")
    seen.add(paper.get("doi") or paper["title"])

state_file.write_text(json.dumps(sorted(seen), indent=2))
