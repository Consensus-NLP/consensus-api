# Evidence table

Turn a research question into an evidence table: one row per paper with study type, sample size, journal quartile, citations and a one-line takeaway. You get a CSV for a spreadsheet and a Markdown table for a doc or a PR.

It's the starting point for systematic reviews, clinical evidence summaries, claim substantiation and grant background sections.

**Endpoints:** `GET /v1/search` · **Plan:** Free works (20 papers per request)

## Run it

```bash
pip install -r requirements.txt
export CONSENSUS_API_KEY="your-key"

python evidence_table.py "Does creatine improve cognition?" \
  --study-types rct,meta-analysis --year-min 2015 --out creatine.csv
```

The Markdown table goes to stdout and the CSV to `creatine.csv`. Shape of the output (rows shortened):

```
| Year | Study type | N | Q | Cites | Paper | Takeaway |
|---|---|---|---|---|---|---|
| 2024 | meta-analysis |  | 1 | 31 | [Paper title](https://consensus.app/papers/...) | One-line takeaway... |
| 2023 | rct | 123 | 1 | 47 | [Paper title](https://consensus.app/papers/...) | One-line takeaway... |
```

## How it works

1. One call to `/v1/search` with the filters you pass (`study_types`, `year_min`, `human`, `sjr_max`).
2. Rows are sorted so the strongest designs come first: meta-analyses, then systematic reviews, then RCTs, with citations breaking ties.
3. The fields come straight from the search result. There's no extra parsing or LLM step.

## Ideas to extend it

- Add `include_full_text_chunks=true` (paid plans) and put the most relevant passage in a column.
- Page through results with `page` and `page_size` to build a larger table (paid plans).
- Feed the table to an LLM to write a summary that cites each row.
