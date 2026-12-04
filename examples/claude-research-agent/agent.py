"""A Claude agent that answers questions from peer-reviewed research, using Consensus as its search tool.

Claude decides what to search for, can run several searches with different filters,
and writes an answer that cites every claim with a real paper.

Usage:
    python agent.py "Is it safe to take ashwagandha long term?"
"""

import json
import os
import sys
import time

import anthropic
import requests
from anthropic import beta_tool

SYSTEM = """You answer questions using peer-reviewed research found with the consensus_search tool.

- Search before answering. Run several searches if the question has more than one part, \
or narrow with filters (study_types, year_min, human) when results are weak.
- Base every claim on a paper the tool returned. Cite inline as [Author, Year](url) using the url from the tool result.
- Say how strong the evidence is: study designs, sample sizes, and where findings disagree.
- If the research doesn't answer the question, say so plainly instead of filling the gap."""


@beta_tool
def consensus_search(
    query: str,
    study_types: str | None = None,
    year_min: int | None = None,
    human: bool | None = None,
) -> str:
    """Search 400M+ scholarly papers with Consensus and return the most relevant ones.

    Args:
        query: A plain-language research question or topic, e.g. "Does creatine improve cognition?".
        study_types: Optional comma-separated study designs to keep, e.g. "rct,meta-analysis,systematic review".
        year_min: Optional earliest publication year.
        human: Optional. True keeps only human studies.
    """
    params: dict = {"query": query, "page_size": 10}
    if study_types:
        params["study_types"] = study_types
    if year_min:
        params["year_min"] = year_min
    if human:
        params["human"] = "true"

    headers = {"x-api-key": os.environ["CONSENSUS_API_KEY"]}
    resp = requests.get("https://api.consensus.app/v1/search", headers=headers, params=params, timeout=60)
    if resp.status_code == 429:  # 1 request/second limit: wait and try once more
        time.sleep(float(resp.headers.get("retry-after", 2)))
        resp = requests.get("https://api.consensus.app/v1/search", headers=headers, params=params, timeout=60)
    if not resp.ok:
        return f"Search failed with HTTP {resp.status_code}: {resp.text[:300]}"

    # Send Claude only the fields it needs, to keep the context small.
    keep = ["title", "authors", "publish_year", "journal_name", "study_type", "sample_size",
            "citation_count", "takeaway", "abstract", "url", "doi"]
    papers = [{k: p.get(k) for k in keep} for p in resp.json()["results"]]
    for p in papers:
        p["authors"] = (p["authors"] or [])[:3]
        p["abstract"] = (p["abstract"] or "")[:1200]
    return json.dumps(papers) if papers else "No papers found. Try a broader query or fewer filters."


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    question = " ".join(sys.argv[1:])

    client = anthropic.Anthropic()
    runner = client.beta.messages.tool_runner(
        model="claude-opus-5-5",
        max_tokens=16000,
        system=SYSTEM,
        tools=[consensus_search],
        output_config={"effort": "high"},
        # If Claude declines a request, the API re-runs it on a fallback model in the same call.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": question}],
    )

    final = None
    for message in runner:
        for block in message.content:
            if block.type == "tool_use":
                print(f"  searching: {json.dumps(block.input)}", file=sys.stderr)
        final = message

    if final is None or final.stop_reason == "refusal":
        sys.exit("The model declined to answer this question.")
    print("\n" + "".join(b.text for b in final.content if b.type == "text"))


if __name__ == "__main__":
    main()
