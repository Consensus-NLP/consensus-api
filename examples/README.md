# Consensus API Python examples

Runnable Python scripts for the [Consensus API](https://docs.consensus.app/api-get-started): semantic search over 400M+ scholarly articles, including 350M peer-reviewed papers and all of PubMed.

## Setup

```bash
pip install requests
export CONSENSUS_API_KEY="your-key"   # create one at https://consensus.app/api-mcp
cd examples
```

## Scripts

| Script | What it shows |
|--------|---------------|
| [`search_quickstart.py`](search_quickstart.py) | Search a research question and print ranked papers with takeaways |
| [`evidence_filters.py`](evidence_filters.py) | Only RCTs and meta-analyses in humans, n ≥ 100, top-quartile journals |
| [`rag_context.py`](rag_context.py) | Build a numbered-source prompt so any LLM answers with citations (RAG grounding) |
| [`monitor_new_papers.py`](monitor_new_papers.py) | Scheduled literature monitoring: report papers published since last month |
| [`export_screening_csv.py`](export_screening_csv.py) | Export papers with study type, sample size and journal quartile to CSV for systematic review screening |
| [`consensus_api.py`](consensus_api.py) | Small shared helper: auth, 1 req/s pacing, retries on 429/5xx, pagination |

```bash
python search_quickstart.py "Does creatine improve cognition?"
python evidence_filters.py "metformin and cancer risk"
python rag_context.py "Is intermittent fasting better than calorie restriction for weight loss?"
python monitor_new_papers.py "semaglutide adverse events"
python export_screening_csv.py "exercise therapy for knee osteoarthritis" --max 300
```

## Notes

- Every request counts toward your plan's monthly calls (one call per 100 papers returned). The Free plan returns up to 20 papers per request without pagination. See [plans and access](https://docs.consensus.app/api-plans-and-access).
- Full-text excerpts (`include_full_text_chunks=true`) need a paid plan. See [Full text in the API](https://docs.consensus.app/api-full-text).
- All search parameters: [API reference](https://docs.consensus.app/api-reference/search).
- Want a written, cited answer rather than a list of papers? Use [Threads](https://docs.consensus.app/api-quickstart-threads).
- Using Claude, ChatGPT or Cursor? The [Consensus MCP server](https://github.com/Consensus-NLP/consensus-mcp) gives an assistant the same search with no code.
