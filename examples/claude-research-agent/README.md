# Research agent with Claude + Consensus search

Give an LLM agent a literature search tool. Claude decides what to search for, runs several searches with different filters if it needs to, and writes an answer where every claim links to a real paper.

This is the pattern for adding a citable evidence layer to a chatbot, copilot or agent you already ship. The same tool definition works with any framework that supports function calling.

**Endpoints:** `GET /v1/search` · **Plan:** Free works · **Also needs:** a Claude API account

## Run it

```bash
pip install -r requirements.txt
export CONSENSUS_API_KEY="your-key"
ant auth login   # or set ANTHROPIC_API_KEY

python agent.py "Is it safe to take ashwagandha long term?"
```

Searches print as Claude runs them, then the answer. Shape of the output (shortened):

```
  searching: {"query": "ashwagandha long-term safety", "human": true}
  searching: {"query": "ashwagandha liver injury case reports"}
  searching: {"query": "ashwagandha randomized controlled trial adverse events", "study_types": "rct,meta-analysis"}

<answer in Markdown, each claim cited as [Author, Year](https://consensus.app/papers/...)>
```

## How it works

- `consensus_search` is a plain Python function. The `@beta_tool` decorator turns its signature and docstring into the tool schema.
- The Anthropic SDK's [tool runner](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) runs the loop: Claude calls the tool, the SDK runs the function and sends the results back, until Claude writes its answer.
- The tool sends Claude only the fields it needs (title, authors, year, study type, sample size, takeaway, a trimmed abstract and the link), which keeps each search small.
- The system prompt tells Claude to cite every claim with the `url` from the results and to say when the research doesn't answer the question.
- The model is `claude-opus-5-5`. If it declines a request, server-side fallbacks (`fallbacks="default"`) re-run it on another model in the same call. Remove those two lines if you don't want that.

## Ideas to extend it

- Add `include_full_text_chunks=true` (paid plans) so Claude can quote the paper's results section, not only the abstract.
- Add a second tool that starts a [Thread](../threads-research-brief) for questions that need deep research.
- Prefer no code? Connect Claude to the [Consensus MCP server](https://github.com/Consensus-NLP/consensus-mcp) at `https://mcp.consensus.app/mcp` instead.
