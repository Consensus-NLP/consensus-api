"""A small paper search web app on top of the Consensus API.

The API key stays on the server: the browser calls this app, and the app calls Consensus.

Usage:
    flask --app app run
    # then open http://127.0.0.1:5000
"""

import os

import requests
from flask import Flask, render_template_string, request

app = Flask(__name__)

STUDY_TYPES = ["", "meta-analysis", "systematic review", "rct", "cohort study", "case-control study", "cross-sectional study"]

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Paper search</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 760px; margin: 2rem auto; padding: 0 1rem; color: #1a1a1a; }
    form { display: flex; flex-wrap: wrap; gap: .5rem; margin-bottom: 1.5rem; }
    input[type=text] { flex: 1 1 320px; padding: .6rem; font-size: 1rem; }
    select, input[type=number], button { padding: .6rem; font-size: 1rem; }
    .paper { border-bottom: 1px solid #e5e5e5; padding: 1rem 0; }
    .paper a { font-weight: 600; color: #0b63c4; text-decoration: none; }
    .meta { color: #666; font-size: .875rem; margin: .25rem 0; }
    .tag { background: #eef4ff; color: #0b63c4; border-radius: 4px; padding: 0 .4rem; margin-right: .3rem; }
    .error { color: #b00020; }
  </style>
</head>
<body>
  <h1>Paper search</h1>
  <form method="get">
    <input type="text" name="q" value="{{ q }}" placeholder="Ask a research question" autofocus>
    <select name="study_type">
      {% for t in study_types %}<option value="{{ t }}" {{ 'selected' if t == study_type }}>{{ t or 'Any study type' }}</option>{% endfor %}
    </select>
    <input type="number" name="year_min" value="{{ year_min }}" placeholder="From year" min="1900" max="2100">
    <button>Search</button>
  </form>
  {% if error %}<p class="error">{{ error }}</p>{% endif %}
  {% for p in papers %}
  <div class="paper">
    <a href="{{ p.url }}" target="_blank" rel="noopener">{{ p.title }}</a>
    <div class="meta">
      {% if p.study_type %}<span class="tag">{{ p.study_type }}</span>{% endif %}
      {% if p.sample_size %}<span class="tag">n={{ p.sample_size }}</span>{% endif %}
      {% if p.sjr_best_quartile %}<span class="tag">Q{{ p.sjr_best_quartile }} journal</span>{% endif %}
      {{ (p.authors or [])[:3] | join(", ") }} · {{ p.journal_name }} · {{ p.publish_year }} · {{ p.citation_count }} citations
    </div>
    {% if p.takeaway %}<div>{{ p.takeaway }}</div>{% endif %}
  </div>
  {% endfor %}
</body>
</html>"""


@app.get("/")
def index():
    q = request.args.get("q", "").strip()
    study_type = request.args.get("study_type", "")
    year_min = request.args.get("year_min", "").strip()
    papers, error = [], None

    if q:
        params = {"query": q}
        if study_type in STUDY_TYPES and study_type:
            params["study_types"] = study_type
        if year_min.isdigit():
            params["year_min"] = year_min
        resp = requests.get(
            "https://api.consensus.app/v1/search",
            headers={"x-api-key": os.environ["CONSENSUS_API_KEY"]},
            params=params,
            timeout=60,
        )
        if resp.status_code == 429:
            error = "Too many searches at once. Wait a second and try again."
        elif not resp.ok:
            error = f"Search failed (HTTP {resp.status_code})."
        else:
            papers = resp.json()["results"]
            if not papers:
                error = "No papers matched. Try a broader question or fewer filters."

    return render_template_string(
        PAGE, q=q, study_type=study_type, year_min=year_min, study_types=STUDY_TYPES, papers=papers, error=error
    )


if __name__ == "__main__":
    app.run(debug=True)
