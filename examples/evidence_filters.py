"""Find only high-quality clinical evidence: RCTs and meta-analyses in humans,
with at least 100 participants, published in top-quartile journals since 2015.

    python evidence_filters.py "metformin and cancer risk"

Filters used (see https://docs.consensus.app/api-reference/search):
  study_types       rct, meta-analysis, systematic review, cohort study, ... (19 types)
  human             human studies only
  sample_size_min   minimum number of participants
  sjr_max           SJR quartile ceiling; 1 = top-quartile journals only
  year_min          earliest publication year
  exclude_preprints drop preprints
"""

import sys

from consensus_api import search

query = " ".join(sys.argv[1:]) or "metformin and cancer risk"
body = search(
    query,
    study_types=["rct", "meta-analysis"],
    human=True,
    sample_size_min=100,
    sjr_max=1,
    year_min=2015,
    exclude_preprints=True,
)

print(f"{'Year':<6}{'Type':<16}{'N':>8}  Title")
for paper in body["results"]:
    print(
        f"{paper.get('publish_year', ''):<6}"
        f"{(paper.get('study_type') or ''):<16}"
        f"{paper.get('sample_size') or '':>8}  "
        f"{paper['title']}"
    )
