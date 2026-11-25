# Invariant register

Five properties must hold in every run regardless of configuration. `AGENTS.md`
states them as rules; this register states them as claims, each with the mechanism
that enforces it and the test that would catch a regression. A rule can be read and
forgotten; a claim with a named test either holds or fails in CI.

An invariant is not a requirement. A requirement has a fit criterion a run either
meets or misses; an invariant is a property of the code that a change either
preserves or breaks. INV-01..03 are both at once — numbered requirements whose
subject is an invariant. COST-01's levers are an invariant too, which is why
changing them is a defect rather than a tuning decision.

| # | invariant | mechanism | test | status |
|---|---|---|---|---|
| 1 | Third-party vendor imports appear only under `src/tradingagents/dataflows/` | import boundary | `test_layering.py` (1 case) | partial |
| 2 | `final_rating` is one of `Buy` / `Overweight` / `Hold` / `Underweight` / `Sell` / `REVIEW` | schema enum | `test_rating_invariants.py` (4), `test_rating_integrity.py` (16) | implemented |
| 3 | `REVIEW` never becomes a tradeable position | decision layer | `test_post_screen.py` (19) | partial |
| 4 | The safety guard is plain code, zero LLM calls | import scan + graph node | `test_inv01_guard.py` (22), `test_guard_wiring.py` (4) | implemented, wired |
| 5 | COST-01 levers stay at 8 / 8 / 3 | config constant, CI gate | `test_config_cost.py` (4) | implemented, gated |

## 1. Vendored import boundary

The project vendors a fork of TradingAgents and does not want a second dependency
path growing beside it. Third-party packages may be imported only under
`src/tradingagents/dataflows/`, which is also a frozen path: the vendored code is a
record of what was retrieved, not a working directory.

The enforcement is one test with one case, and it asserts the boundary for
`yfinance`. That is a real gap rather than a rounding error: a new import of a
different third-party library outside `dataflows/` would not fail CI. Closing it
means parameterising the case over every third-party import actually present, which
is a small change and has not been made.

## 2. `final_rating` enum

Six values, no seventh. `REVIEW` is in the enum rather than being an error state,
because a run that cannot decide must still produce a rating the rest of the
pipeline can read. The enum is declared in `src/tradingagents/agents/schemas.py` and
written in `rating.py`.

Twenty cases across two files assert it. The invariant is about the value, not the
path: any code that writes `final_rating` is bound by it, which is why the tests sit
beside the schema rather than beside one consumer.

## 3. `REVIEW` is not a tradeable position

The distance between "rated REVIEW" and "not traded" is the whole point. A run that
resolves to REVIEW has decided that it cannot decide; a position opened on that
basis is a position with no thesis behind it.

Today this is enforced at the post-screen step (`agents/post_screen.py`, 19 cases).
The gap is upstream: INV-03 requires a deterministic guard to resolve a run to
REVIEW before the decision leaves, and that guard does not exist. Until it does,
REVIEW can only be reached by the model choosing to emit it, which is a judgement
rather than an invariant.

## 4. The safety guard is plain code

Zero LLM calls under `src/tradingagents/safety/`. The guard's job is to be the one
place in the pipeline where an outcome is not a model output, so a model call
inside it would remove the only deterministic check the architecture has.

The modules exist (`guard.py`, `sizing.py`, `freshness.py`, `deterministic_guard.py`)
and the graph calls them: `Portfolio Manager -> Deterministic Guard -> END`
(`src/tradingagents/safety/graph_node.py`). The import scan in `test_inv01_guard.py`
fails if a model, network or vendor module appears under `src/tradingagents/safety/`,
so the property is structural rather than a promise. A blocked run publishes
`REVIEW`; `test_guard_wiring.py` pins both the node's verdict and its position in the
graph.

## 5. COST-01 levers

`max_tool_rounds = 8`, `news_article_limit = 8`, three `global_news_queries`, in
`src/tradingagents/default_config.py`. Changing any of them is not a fix: it moves
the baseline the cost claim is measured against. Four cases in `test_config_cost.py`
assert the values, and `permissions.jsonc` sets `human_approval: always` on the file
so a change cannot land without a human seeing it.

The measurement behind the numbers is committed under
`docs/evidence/cost01-2026-11-19/`; the before/after figures are in
`evaluation-table.md`.

## What is not here

INV-01, INV-02 and INV-03 are numbered requirements, not entries in this register.
Their fit criteria and verification procedures live in
`docs/req/requirements.yaml`; this file records only the code-level properties a
change can silently break.
