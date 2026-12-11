"""Ground an LLM answer in peer-reviewed papers (retrieval for RAG).

Retrieves papers for a question and builds a prompt with numbered sources that
any LLM can answer from, citing [1], [2], ... The script prints the prompt;
pass it to the model client you already use.

    python rag_context.py "Is intermittent fasting better than calorie restriction for weight loss?"

On paid plans, add include_full_text_chunks=True to the search call to also
get query-relevant passages from each paper's full text, labeled by section:
https://docs.consensus.app/api-full-text
"""

import sys

from consensus_api import search

question = " ".join(sys.argv[1:]) or (
    "Is intermittent fasting better than calorie restriction for weight loss?"
)
papers = search(question, exclude_preprints=True)["results"][:10]

sources = []
for i, paper in enumerate(papers, start=1):
    authors = paper.get("authors") or []
    first_author = authors[0] if authors else "Unknown"
    evidence = paper.get("takeaway") or (paper.get("abstract") or "")[:800]
    sources.append(
        f"[{i}] {paper['title']} ({first_author}, {paper.get('publish_year')}, "
        f"{paper.get('journal_name') or 'n/a'}; study type: {paper.get('study_type') or 'n/a'}; "
        f"n={paper.get('sample_size') or 'n/a'}; DOI: {paper.get('doi') or 'n/a'})\n"
        f"    {evidence}\n"
        f"    {paper.get('url')}"
    )

prompt = f"""Answer the question using only the sources below.
Cite sources inline as [1], [2], ... and say so if the evidence is mixed or thin.

Question: {question}

Sources:
{chr(10).join(sources)}
"""
print(prompt)
