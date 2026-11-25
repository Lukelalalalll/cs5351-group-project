# Runtime policy catalog

What actually runs when a change is proposed, and what is only a rule on paper. The
distinction is the point of this file: `AGENTS.md` and `permissions.jsonc` state
policies, CI enforces three of them, and review is what stands behind the rest.

## The three CI jobs

`.github/workflows/ci.yml`, on every pull request:

| job | command | what it proves |
|---|---|---|
| Schema Gate | `python scripts/validate_requirements.py` | `requirements.yaml` conforms to `req-schema.json` |
| Offline Test Gate | `pytest test/offline -v` | the regression suite passes |
| Static Analysis Gate | `ruff check src/` | `src/` is clean under the configured ruff rules |

Each installs its own dependencies and runs in that order. Branch protection is
**not** enabled, so a green run is evidence attached to the PR rather than a merge
lock — the merge is still a human action.

## The six D7 gates, mapped

D7 names six blocking gates. Three have a CI job; three do not.

| gate | mechanism | status |
|---|---|---|
| schema gate | CI job 1 | enforced |
| regression | CI job 2 | enforced |
| static analysis | CI job 3 | enforced, but `src/` only — see below |
| test approval gate | `test/offline/` carries `human_approval: always` in `permissions.jsonc` | human, not automated |
| AI-use log | `docs/ai-use-log.yaml` exists | **no gate**: CI does not read it, and four of five members are `PENDING` |
| semantic evaluation | — | **no mechanism found in the repository** |

The last row is the one to be careful about. This catalogue can state that CI has
three jobs and none of them evaluates output semantics; it cannot state that D7
requires no such gate, because D7's own definition is the authority on that. If a
semantic gate is required, its absence is a gap rather than a decision.

## Where static analysis stops

`ruff check src/` exits 0 — PR #17 cleared the nine pre-existing errors. It does not
look outside `src/`, and `DEBT-02` records why that matters: 37 unresolved errors
remain in tests and evidence scripts, ungated. They are not blocking because they are
not in scope, which is a defensible choice and also a reason a green run says less
than it appears to.

## The human gates

Fifteen paths carry `human_approval: always`, so the owner's write is a proposal:

`AGENTS.md`, `Prompt.md`, `README.md`, `.opencode/`, `.agent/`,
`architecture-blueprint.md`, `notes/`, `pyproject.toml`, `docs/req/`,
`src/tradingagents/graph/setup.py`, `src/tradingagents/default_config.py`,
`src/tradingagents/safety/`, `test/offline/`, `transcripts/`, `docs/evidence/`.

Eleven of the fifteen hold something a requirement depends on — the rules, the frozen
levers, the graph wiring, the guard, the oracle, the registry. The pattern is that a
change there can make a claim in `requirements.yaml` false without touching
`requirements.yaml`, which is what a human reviewer is for. The other four hold
records (`transcripts/`, `docs/evidence/`, `architecture-blueprint.md`, `notes/`), and
the approval exists so a record is not rewritten after the fact.

Three paths are closed to agents outright — `BASELINE.md`, `docs/upstream/`,
`src/tradingagents/dataflows/`. All three are records of what was retrieved, which is
why none of them is editable by anyone.

## What review is standing in for

Two `guard_rules` in `permissions.jsonc` are marked `enforcement: review` rather than
`ci_gate`:

- `safety_guard_is_plain_code` — nothing under `src/tradingagents/safety/` may call
  an LLM. There is no test because there is no directory; when D creates it, a grep
  for LLM imports is a two-line test and should replace the review rule.
- `review_is_not_tradeable` — a `final_rating` of `REVIEW` never becomes a position.
  Partly tested at the post-screen step; the upstream half waits on the same guard.

Both are review-only for the same reason: the mechanism they guard does not exist
yet. A review rule is the right placeholder and the wrong destination.
