# Structural constraints

What the shape of this repository is allowed to be, and what enforces each rule.
Every rule below names the file that enforces or records it. Nothing here is new
policy: this file indexes rules that already exist in `AGENTS.md`,
`.opencode/permissions.jsonc` and the offline suite.

## Module boundaries

| Area | What belongs there | Enforced by |
|---|---|---|
| `src/tradingagents/` | The vendored TradingAgents package. Subpackages: `agents/`, `graph/`, `dataflows/`, `llm_clients/`, `memory/`, `reporting.py`. | `test/offline/test_layering.py`, `BASELINE.md` |
| `src/cli/` | The `tradingagents` CLI, entry point `src/cli/main.py`. Sits beside the package, not inside it. | `pyproject.toml` (package-dir = `src`) |
| `src/main.py` | Thin launcher only; no logic worth testing lives here. | `AGENTS.md` (Layout) |
| `test/offline/` | The gate suite. No network, no keys. | `test/conftest.py` network-blocking fixture |
| `test/live/` | Tests needing real keys/network; marked `integration`, skipped by default. | `pyproject.toml` (`-m "not integration"`) |
| `docs/` | Requirements, ADRs, status, evidence, report, review. Not code. | `.opencode/permissions.jsonc` per-path owners |

Dependency direction is one-way: `src/cli/` may import `tradingagents`; the package
must never import the CLI or the tests. Vendor libraries are a *third* concern and
have their own rule below.

## The vendor-import rule

Third-party data vendors (`yfinance` today) may be imported **only** under
`src/tradingagents/dataflows/`. Everywhere else, a vendor failure would surface as
a raised vendor exception at an arbitrary point in the graph, where it reads like a
fact about the market instead of an outage.

`test/offline/test_layering.py` walks every `.py` file under `src/tradingagents/`
and `src/cli/`, parses its import graph with `ast`, and asserts that no file outside
`dataflows/` imports a name in `VENDOR_LIBRARIES`. Today that set is `{"yfinance"}`.
Adding a vendor means adding it to that set *and* to `dataflows/` — not weakening
the walk. Do not narrow, skip, or parameterise that test to make a change pass.

Data-layer failures are raised as `VendorError` subclasses so callers can tell
"the vendor was down" apart from "the value is zero".

## The safety guard

The guard lives at `src/tradingagents/safety/` and is **plain code**: deterministic,
zero LLM calls. `AGENTS.md` and `.opencode/rules.md` §1 both state it; no test
enforces it yet, and that absence is the honest status (see the review memo).

`src/tradingagents/agents/rating.py` holds the rating contract: `final_rating` is
one of `Buy`, `Overweight`, `Hold`, `Underweight`, `Sell`, `REVIEW`, and
`REVIEW` is never tradeable. `test/offline/test_rating_invariants.py` covers that
clause.

Ownership is split: **D** writes the guard and does **not** edit
`src/tradingagents/graph/setup.py`; D tells **C** what node/edge/state change the
guard needs, and C makes it. `permissions.jsonc` encodes this per path.

## Frozen paths

Frozen for everyone unless the team agrees in the open:

- `BASELINE.md`, `test/offline/`, `docs/req/requirements.yaml`, `transcripts/`,
  `docs/upstream/`, `docs/evidence/`, `docs/architecture/adr/`.
- `src/tradingagents/dataflows/` is frozen *as vendored*.

`test/offline/` is frozen as the referee, but not immutable: it changes only as a
reviewed change that says why, owned by **E** with maintainer approval. PR #23 is
the worked example — it promoted the INV-03 candidate test into the suite and
merged as `01fd03f`.

## The vendored source is never reformatted

The package under `src/tradingagents/` is a vendor of upstream
`TauricResearch/TradingAgents` at commit
`9fa1196fffbcfd9de5146d2dd2869df84ab99838` (recorded in `BASELINE.md`). Changes to
it must be deliberate and small. Specifically, as part of another change, never:

- reformat a file, or let an auto-formatter touch a file you were not editing;
- reorder or regroup imports;
- delete a file because it looks unused.

This keeps `git diff` against the baseline readable. A reviewer must be able to see
*our* changes and nothing else. `ruff check src/` enforces lint on the tree, but it
does not enforce "did not touch" — that is the reviewer's job, which is why the PR
template asks "what was NOT changed".
