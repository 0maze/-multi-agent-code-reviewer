# Multi-agent code reviewer

A small team of LLM agents that reviews a code diff: one checks for bugs,
one checks style, one summarizes — run in parallel and merged into a
single review.

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` file in this folder with:
```
GROQ_API_KEY=your_key_here
```
Get a free key at console.groq.com — no credit card required.

## Day 1 — get the baseline working (do this first)

Don't start with multi-agent. Get one agent doing a full review end to end.

```bash
cd your-own-git-repo
git diff HEAD~1 HEAD   # sanity check there's an actual diff
python /path/to/main.py baseline
```

If `get_local_diff()` returns nothing, pass a different git ref, or just
paste a diff string directly into `baseline_review()` for testing.

Checkpoint: you should have one clean review printed on one real diff from
your own repo before moving on.

## Day 2 — split into specialists + wire the graph

Once baseline works, the multi-agent version is mostly already written in
`agents.py` — narrower prompts, same LLM call pattern. Run:

```bash
python main.py multi
```

This fans out to `bugs`, `style`, and `summary` in parallel via LangGraph,
then merges them in `merge_node`. Compare the output against Day 1's
baseline — the specialist version should catch things the broad prompt
missed, since each agent only has one job.

Then:
- Add a CLI flag or tiny Streamlit UI to paste in a diff instead of reading
  from local git (makes it demoable without needing your terminal open)
- If you want the GitHub PR path, set `GITHUB_TOKEN` and swap
  `get_local_diff()` for `get_github_pr_diff()` in `diff_utils.py`
- Record a 60-90 second demo: show the same diff going through baseline
  vs multi-agent side by side — that contrast is the whole pitch

## Full-fledged version — user pastes/uploads any code

For a real demoable app instead of the CLI, run:

```bash
streamlit run app.py
```

This opens a browser UI where you paste code or upload a file, pick
baseline or multi-agent review, and see the full report rendered live.
This is the version to screen-record for your interview demo.

## What to say about this in an interview

Lead with *why* multi-agent beats one big prompt here: narrow prompts are
easier to evaluate, cheaper to iterate on independently, and you can swap
or drop one specialist without touching the others. That's the real
argument for agent decomposition, not just "it sounds more advanced."
