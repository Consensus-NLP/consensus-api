"""Export search results to CSV for systematic-review or HEOR screening.

Pulls up to N papers (paginating on paid plans) with the evidence fields a
reviewer screens on: study type, sample size, journal quartile, citations, DOI.

    python export_screening_csv.py "exercise therapy for knee osteoarthritis" --max 300

Each 100 papers returned counts as one API call.
"""

import argparse
import csv

from consensus_api import search_all

FIELDS = [
    "title", "authors", "publish_year", "journal_name", "study_type",
    "sample_size", "sjr_best_quartile", "citation_count", "doi", "url", "takeaway",
]

parser = argparse.ArgumentParser()
parser.add_argument("query")
parser.add_argument("--max", type=int, default=100, help="maximum papers to export")
parser.add_argument(
    "--study-type",
    action="append",
    help="repeat to allow several, e.g. --study-type rct --study-type meta-analysis "
    "(default: rct, systematic review, meta-analysis)",
)
parser.add_argument("--out", default="screening.csv")
args = parser.parse_args()
study_types = args.study_type or ["rct", "systematic review", "meta-analysis"]

with open(args.out, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    count = 0
    for paper in search_all(
        args.query, max_papers=args.max, study_types=study_types, page_size=100
    ):
        row = dict(paper)
        row["authors"] = "; ".join(paper.get("authors") or [])
        writer.writerow(row)
        count += 1

print(f"Wrote {count} papers to {args.out}")
