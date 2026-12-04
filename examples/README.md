# Consensus API examples

Small, working apps built on the [Consensus API](../README.md). Each folder runs on its own: install its `requirements.txt`, set `CONSENSUS_API_KEY`, and run it. Copy the one closest to what you're building and change it from there.

| Example | What you build | Endpoints | Plan |
|---|---|---|---|
| [Evidence table](evidence-table) | A research question in, a CSV and Markdown table of papers out, sorted by strength of evidence | `/v1/search` | Free |
| [Research monitor](research-monitor) | A scheduled digest of new papers across a list of topics, with a GitHub Actions workflow | `/v1/search` | Free |
| [Research brief](threads-research-brief) | A written answer with numbered citations and quotes from the Consensus research agent, plus follow-ups | `/v1/threads` | Free (`pro`), paid (`deep`) |
| [Claude research agent](claude-research-agent) | An LLM agent that searches the literature itself and cites every claim | `/v1/search` + Claude API | Free |
| [Paper search web app](paper-search-web-app) | A one-file Flask app with search, filters and evidence badges | `/v1/search` | Free |

All examples are Python 3.10+.

## Get an API key

1. Sign in at [consensus.app](https://consensus.app) and open the [API & MCP Dashboard](https://consensus.app/api-mcp).
2. Click **Create API key** and copy it (it's shown once).
3. `export CONSENSUS_API_KEY="your-key"`

The Free plan includes 30 calls a month and 20 papers per request, which is enough to try every example here.

## More ideas

The [use case library](https://docs.consensus.app/use-cases/gallery) has 30+ worked examples with the prompt or API call behind each: abstract screening, PRISMA corpora, drug target dossiers, citation verification, materials comparison and more.

Built something with the API? Open a pull request to add it here.
