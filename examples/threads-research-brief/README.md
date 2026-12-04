# Research brief with the Threads API

Hand a question to the Consensus research agent and get back a written answer with numbered citations and the exact quotes behind each claim. Ask follow-ups in the same Thread and they build on the earlier answer.

Use it when you want the research done for you rather than a list of papers: briefing docs, background sections, answering a stakeholder's "what does the literature say about X?".

**Endpoints:** `POST /v1/threads`, `GET /v1/threads/{thread_id}`, `POST /v1/threads/{thread_id}/interactions` · **Plan:** `pro` mode on any plan, `deep` mode on paid plans

## Run it

```bash
pip install -r requirements.txt
export CONSENSUS_API_KEY="your-key"

python research_brief.py "What is the evidence that intermittent fasting improves insulin sensitivity?" \
  --follow-up "Which of these studies were in people with type 2 diabetes?"
```

It prints a link to the Thread on consensus.app, polls until the answer is ready (usually under three minutes in `pro` mode), and saves `brief.md`:

```markdown
# What is the evidence that intermittent fasting improves insulin sensitivity?

<the agent's Markdown answer, with markers like [1.1] and [3.2]>

## Sources

1. [Paper title](https://consensus.app/papers/...), Author A, Author B (2022), Journal
   - [1.1] "Verbatim quote the agent relied on..."
```

## How it works

1. `POST /v1/threads` starts the agent and returns immediately with a `thread_id`, `poll_after_seconds` and `max_wait_seconds`.
2. The script polls `GET /v1/threads/{thread_id}` at the suggested interval until `status` is `idle`.
3. The latest interaction has the answer in `response` and the sources in `citations`. A marker `[n.m]` in the answer is quote `m` from paper `n`.
4. `--follow-up` posts to `/interactions` on the same Thread, so the agent keeps the earlier context.

Don't retry a failed `POST` blindly: the Thread may already exist. List your Threads with `GET /v1/threads` first.

## Search or Threads?

Use [`/v1/search`](../evidence-table) when your own code (or your own LLM) does the reasoning. Use Threads when you want Consensus to do the whole research task and hand back a cited answer.
