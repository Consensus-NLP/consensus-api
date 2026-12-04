"""Turn a research question into an evidence table (CSV + Markdown).

Usage:
    python evidence_table.py "Does creatine improve cognition?" \
        --study-types rct,meta-analysis --year-min 2015 --out creatine.csv
"""

import argparse
import csv
import os
import sys
import time

import requests

API_URL = "https://api.consensus.app/v1/search"

COLUMNS = [
    ("publish_year", "Year"),
    ("title", "Title"),
    ("study_type", "Study type"),
    ("sample_size", "N"),
    ("sjr_best_quartile", "Journal quartile"),
    ("citation_count", "Citations"),
    ("takeaway", "Takeaway"),
    ("doi", "DOI"),
    ("url", "Consensus link"),
]


def search(params: dict) -> dict:
    """Call /v1/search, waiting and retrying once if rate-limited."""
    headers = {"x-api-key": os.environ["CONSENSUS_API_KEY"]}
    for attempt in range(2):
        resp = requests.get(API_URL, headers=headers, params=params, timeout=60)
        if resp.status_code == 429 and attempt == 0:
            time.sleep(float(resp.headers.get("retry-after", 2)))
            continue
        resp.raise_for_status()
        return resp.json()
    resp.raise_for_status()
    return {}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("question")
    parser.add_argument("--study-types", help="e.g. rct,meta-analysis,systematic review")
    parser.add_argument("--year-min", type=int)
    parser.add_argument("--human", action="store_true", help="only human studies")
    parser.add_argument("--sjr-max", type=int, help="1 = top-quartile journals only")
    parser.add_argument("--page-size", type=int, default=20, help="max 20 on the Free plan")
    parser.add_argument("--out", default="evidence_table.csv")
    args = parser.parse_args()

    params = {"query": args.question, "page_size": args.page_size}
    if args.study_types:
        params["study_types"] = args.study_types
    if args.year_min:
        params["year_min"] = args.year_min
    if args.human:
        params["human"] = "true"
    if args.sjr_max:
        params["sjr_max"] = args.sjr_max

    papers = search(params)["results"]
    if not papers:
        sys.exit("No papers matched. Try loosening the filters.")

    # Strongest evidence first: meta-analyses and systematic reviews, then RCTs, then the rest.
    rank = {"meta-analysis": 0, "systematic review": 1, "rct": 2}
    papers.sort(key=lambda p: (rank.get(p.get("study_type") or "", 9), -(p.get("citation_count") or 0)))

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([label for _, label in COLUMNS])
        for p in papers:
            writer.writerow([p.get(key) if p.get(key) is not None else "" for key, _ in COLUMNS])

    print(f"## {args.question}\n")
    print("| Year | Study type | N | Q | Cites | Paper | Takeaway |")
    print("|---|---|---|---|---|---|---|")
    for p in papers:
        title = (p["title"] or "").replace("|", "/")
        takeaway = (p.get("takeaway") or "").replace("|", "/")
        print(
            f"| {p.get('publish_year') or ''} | {p.get('study_type') or ''} | {p.get('sample_size') or ''} "
            f"| {p.get('sjr_best_quartile') or ''} | {p.get('citation_count') or 0} "
            f"| [{title}]({p['url']}) | {takeaway} |"
        )
    print(f"\nWrote {len(papers)} papers to {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
