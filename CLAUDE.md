# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

`concert-setlists-mcp`: an unofficial MCP server (stdio) exposing one tool, `get_setlists_by_artist_name`, over the setlist.fm REST API, plus an eval suite measuring how well Claude uses it. Published on PyPI and the MCP Registry as `concert-setlists-mcp` (registry name `dev.sandersonajalg/concert-setlists-mcp`). Claude Desktop runs the published package via `uvx concert-setlists-mcp` (key passed in the config's `env`), not this checkout.

## Commands

```bash
source .venv/bin/activate
pip install -r requirements.txt                    # server deps
pip install -r evals/requirements.txt              # eval deps (anthropic, pyyaml)

python server.py                                   # run the server from the checkout (stdio)
python try_client.py "Tame Impala"                 # exercise the API client without MCP
python smoke_test.py                               # live end-to-end check, free (7 setlist.fm requests, no Claude calls)

python evals/run_evals.py                          # all cases, 1 rep, variant "baseline" — costs money
python evals/run_evals.py --only <case-id>         # a single case
python evals/run_evals.py --reps 3 --variant v2    # an experiment variant
python evals/ground_truth.py "The National" 2025   # compute reference data for cases.yaml
```

There is no unit test suite or linter config; `smoke_test.py` is the regression check. Keys live in `.env` (`SETLISTFM_API_KEY`, plus `ANTHROPIC_API_KEY` for evals); see `.env.example`.

## Architecture

- `concert_setlists_mcp/setlist_fm_client.py` — API client. Reads the key and builds a `requests_cache` SQLite session **at import time** (raises if `SETLISTFM_API_KEY` is missing). Per-endpoint cache TTLs (setlist data is kept short-term to respect setlist.fm terms), 404s cached, API key excluded from cache keys, retries with backoff on 429/5xx. Without `year`/`country_code` it uses `/artist/{mbid}/setlists`; with either filter it switches to `/search/setlists`. Artist pick: exact case-insensitive name match, else first search result; the rest become `otherMatches`. Must never print — stdout is the MCP protocol.
- `concert_setlists_mcp/server.py` — `MCPServer` tool definition. The tool's docstring and `Field` descriptions are the prompt the model sees, so wording changes there are behaviour changes (evaluate them). Handles compact mode and turns setlist.fm's 404-on-empty-page into an explicit empty result with `total: 0` / a `note`. Every call is logged by `log_tool_call` to `tool_calls.jsonl` (args + exact response).
- `concert_setlists_mcp/paths.py` — decides where `.env`, cache and logs live: in a repo checkout (detected by `pyproject.toml` next to the package) everything stays in the repo (`.env`, `.cache/`, `logs/`); installed, the key comes from the environment and data goes to `~/.cache/concert-setlists-mcp/`. Overrides: `SETLISTFM_CACHE_PATH`, `SETLISTFM_LOG_DIR` (used by the smoke test and the eval runner).
- `server.py` (root) — thin launcher for checkout use; the package entry point is `concert_setlists_mcp.server:main`.

## Evals (`evals/`)

`run_evals.py` starts the real server over stdio, runs each case in `cases.yaml` through Claude (default `claude-sonnet-5-5`) until it answers, then grades: code checks (`tool_ok`, `compact_ok`, `year_ok`, `country_ok`) plus an LLM judge (`claude-opus-5-5`) for `correct`. Results go to `evals/results/<variant>/` and runs resume (existing `(case, rep)` rows are skipped; delete the variant dir to redo). A variant is pinned to one model/judge pair. Each row records the git commit, so commit before an experiment run.

Conventions from `evals/README.md`:
- Cases ask about 2025 or earlier; references describe the data, never which page it is on. Generate references with `ground_truth.py`, not from memory. Don't rename case ids after running.
- When testing a change, rerun the baseline the same day rather than comparing to old results.
- The published experiment record (v1 section, judge check) is frozen as of its decision date; don't rewrite it or its results files after later tool changes.

## Releasing

Bump the version in both `pyproject.toml` and `server.json`, then build and publish to PyPI and the MCP Registry. Released versions are immutable. The README's `<!-- mcp-name: ... -->` comment is required by the registry for PyPI ownership verification — keep it.
