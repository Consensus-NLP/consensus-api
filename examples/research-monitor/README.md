# Research monitor

Track newly published papers across a list of topics and get a weekly digest. Use it for pharmacovigilance, competitive intelligence on a drug or device, or keeping a lab up to date on its field.

**Endpoints:** `GET /v1/search` · **Plan:** Free works for a few topics. Each topic is one call per run.

## Run it

```bash
pip install -r requirements.txt
export CONSENSUS_API_KEY="your-key"

python monitor.py topics.txt --lookback-days 30
```

This writes `digest.md`:

```markdown
# Research digest, 2026-12-04

7 new papers across 4 topics since 2026-11-04.

## GLP-1 receptor agonists and cardiovascular outcomes

- **[Paper title](https://consensus.app/papers/...)** (Journal, 2026-11-18, rct)
  One-line takeaway from the abstract.
```

It also writes `seen.json`, so the next run reports only papers it hasn't shown you yet.

## Run it on a schedule

[`github-action.yml`](github-action.yml) is a ready-made GitHub Actions workflow. Copy it into `.github/workflows/` in your own repo with this folder's files, add a `CONSENSUS_API_KEY` secret, and it commits a fresh digest every Monday. Any cron or scheduler works the same way.

## How it works

- `year_min` + `month_min` limit each search to the lookback window.
- Results are de-duplicated by `paper_id` across runs.
- Requests are spaced 1.1 s apart to stay under the 1 request/second rate limit, with one retry on `429`.

## Ideas to extend it

- Post the digest to Slack or email instead of writing a file.
- Add `study_types=rct,meta-analysis` or `human=true` per topic to cut noise.
- Ask an LLM to flag the papers that change the picture, not just list them.
