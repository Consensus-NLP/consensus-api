"""Search 400M+ papers for a research question and print the top results.

    pip install requests
    export CONSENSUS_API_KEY="your-key"
    python search_quickstart.py "Does creatine improve cognition?"
"""

import sys

from consensus_api import search

query = " ".join(sys.argv[1:]) or "Does creatine improve cognition?"
body = search(query)

for i, paper in enumerate(body["results"], start=1):
    print(f"[{i}] {paper['title']}")
    print(
        f"    {paper.get('journal_name') or 'n/a'}, {paper.get('publish_year')}"
        f" | {paper.get('citation_count', 0)} citations"
        f" | study type: {paper.get('study_type') or 'n/a'}"
    )
    if paper.get("takeaway"):
        print(f"    Takeaway: {paper['takeaway']}")
    print(f"    {paper.get('url')}")
    print()
