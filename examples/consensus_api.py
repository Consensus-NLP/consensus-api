"""Minimal helper for the Consensus API, shared by the examples in this folder.

Only depends on `requests`. Reads your key from the CONSENSUS_API_KEY
environment variable (create one at https://consensus.app/api-mcp).
"""

import os
import sys
import time

import requests

BASE_URL = "https://api.consensus.app"
MIN_INTERVAL_S = 1.0  # the API allows 1 request per second on self-serve plans

_last_request = 0.0


def _api_key() -> str:
    key = os.environ.get("CONSENSUS_API_KEY")
    if not key:
        sys.exit("Set CONSENSUS_API_KEY (create one at https://consensus.app/api-mcp).")
    return key


def search(query: str, max_retries: int = 4, **params) -> dict:
    """Call GET /v1/search and return the JSON body.

    Extra keyword arguments are passed through as filters, for example
    year_min=2015, study_types=["rct", "meta-analysis"], human=True.
    List values are sent as repeated parameters (study_types=rct&study_types=meta-analysis).
    Retries with backoff on 429 and 5xx responses.
    """
    global _last_request
    clean = {k: _encode(v) for k, v in params.items() if v is not None}
    clean["query"] = query

    for attempt in range(max_retries + 1):
        wait = MIN_INTERVAL_S - (time.monotonic() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.monotonic()

        resp = requests.get(
            f"{BASE_URL}/v1/search",
            headers={"x-api-key": _api_key()},
            params=clean,
            timeout=60,
        )
        if resp.status_code == 429 or resp.status_code >= 500:
            if attempt == max_retries:
                resp.raise_for_status()
            time.sleep(2 ** attempt)
            continue
        if not resp.ok:
            sys.exit(f"Consensus API error {resp.status_code}: {resp.text[:500]}")
        return resp.json()
    raise RuntimeError("unreachable")


def search_all(query: str, max_papers: int = 100, **params):
    """Yield papers across pages until max_papers or the last page.

    Pagination needs a paid plan; on Free you get the first page only.
    """
    page = 0
    seen = 0
    while True:
        body = search(query, page=page, **params)
        for paper in body.get("results", []):
            yield paper
            seen += 1
            if seen >= max_papers:
                return
        if body.get("is_end", True) or body.get("next_page") is None:
            return
        page = body["next_page"]


def _encode(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (list, tuple)):
        return [str(v) for v in value]  # requests repeats the parameter for lists
    return value
