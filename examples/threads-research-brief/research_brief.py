"""Hand a research question to the Consensus research agent and save its cited answer.

The Threads API runs a multi-step research agent (searching, reading full papers,
following citations) and returns a written Markdown answer with numbered citations
and the verbatim quotes it relied on.

Usage:
    python research_brief.py "What is the evidence that intermittent fasting improves insulin sensitivity?"
    python research_brief.py "..." --follow-up "Which of these studies were in people with type 2 diabetes?"
"""

import argparse
import os
import time

import requests

BASE = "https://api.consensus.app/v1"
HEADERS = {"x-api-key": os.environ.get("CONSENSUS_API_KEY", "")}


def dispatch(path: str, body: dict) -> dict:
    resp = requests.post(f"{BASE}{path}", headers=HEADERS, json=body, timeout=60)
    resp.raise_for_status()
    return resp.json()


def wait_for_answer(job: dict) -> dict:
    """Poll the Thread until the latest interaction is done, as the dispatch response suggests."""
    deadline = time.monotonic() + job["max_wait_seconds"]
    while time.monotonic() < deadline:
        time.sleep(job["poll_after_seconds"])
        resp = requests.get(f"{BASE}/threads/{job['thread_id']}", headers=HEADERS, timeout=60)
        resp.raise_for_status()
        thread = resp.json()
        latest = thread["interactions"][-1] if thread["interactions"] else {}
        if latest.get("interaction_id") != job["interaction_id"]:
            continue  # our interaction isn't visible yet
        if thread["status"] == "idle":
            return latest
        if thread["status"] == "failed":
            raise RuntimeError(f"Thread failed: {thread['url']}")
        print(".", end="", flush=True)
    raise TimeoutError(f"Still running after {job['max_wait_seconds']}s: {job['url']}")


def render(question: str, interaction: dict) -> str:
    out = [f"# {question}\n", interaction.get("response") or "", "\n## Sources\n"]
    for c in interaction.get("citations", []):
        authors = ", ".join((c.get("authors") or [])[:3])
        out.append(f"{c['n']}. [{c.get('title')}]({c.get('url')}), {authors} ({c.get('year')}), {c.get('journal') or ''}")
        for s in c.get("snippets", []):
            if s.get("quote"):
                out.append(f"   - [{s.get('marker')}] \"{s['quote']}\"")
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("question")
    parser.add_argument("--mode", choices=["pro", "deep"], default="pro", help="deep needs a paid plan")
    parser.add_argument("--year-min", type=int)
    parser.add_argument("--follow-up", help="a follow-up question to ask in the same Thread")
    parser.add_argument("--out", default="brief.md")
    args = parser.parse_args()

    body = {"input_message": args.question, "mode": args.mode}
    if args.year_min:
        body["filters"] = {"year_min": args.year_min}

    job = dispatch("/threads", body)
    print(f"Researching ({args.mode}): {job['url']}", end="", flush=True)
    interaction = wait_for_answer(job)
    report = render(args.question, interaction)

    if args.follow_up:
        job = dispatch(f"/threads/{job['thread_id']}/interactions", {"input_message": args.follow_up, "mode": args.mode})
        print(f"\nFollow-up", end="", flush=True)
        report += "\n---\n\n" + render(args.follow_up, wait_for_answer(job))

    with open(args.out, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
