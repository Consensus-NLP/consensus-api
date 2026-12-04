# Paper search web app

A one-file web app for searching research papers: a search box, a study-type filter and a year filter, with each result showing its study type, sample size, journal quartile and takeaway.

Start here if you're adding paper search to an internal tool, a product page or a customer portal. The API key stays on the server and never reaches the browser.

**Endpoints:** `GET /v1/search` · **Plan:** Free works

## Run it

```bash
pip install -r requirements.txt
export CONSENSUS_API_KEY="your-key"

flask --app app run
```

Open http://127.0.0.1:5000 and search, for example, "Does exercise reduce depression symptoms?" with study type *meta-analysis*.

## How it works

- `GET /` renders the page. With a `q` parameter, the server calls `/v1/search` and renders the results.
- The filters map straight onto API parameters: `study_types` and `year_min`.
- A `429` (more than 1 request per second) shows a friendly message instead of an error page.

## Ideas to extend it

- Add more filters from the [search reference](https://docs.consensus.app/api-reference/search): `human`, `sample_size_min`, `sjr_max`, `domain`, `medical_mode`.
- Add a "Load more" button with `page` (paid plans).
- Add an "Answer this" button that starts a [Thread](../threads-research-brief) and shows the cited answer.
- Cache results for repeated queries so popular searches don't spend calls.
