# Requirement trace matrix

Ten requirement ids, and where each one lives in the code. The `source` field of
`requirements.yaml` names the touchpoints; this file adds the test that would catch a
regression and a status that says whether the touchpoint exists.

Status is about the code, not the requirement. `implemented` means the touchpoint
exists and something asserts it. `partial` means the touchpoint exists but a named
piece is missing. `not implemented` means the requirement has no contact point in the
code at all.

| id | touchpoint | test | status |
|---|---|---|---|
| FR-01 | `agents/state.py` (`InvestDebateState`) | `test_debate_opening.py` (5) | implemented |
| FR-02 | `default_config.py` (`max_debate_rounds: 1`), `agents/state.py` (`InvestDebateState.count`) | `test_debate_termination.py` (8) | implemented |
| FR-03 | `agents/schemas.py` (`PortfolioDecision`), `agents/state.py` (`final_trade_decision`) | `test_structured_agents.py` (35) | implemented |
| FR-04 | `cli/stats_handler.py` | `test_reporting.py` (11), `test_cli_updates.py` (24) | partial |
| FR-05 | `safety/guard.py`, `safety/graph_node.py` (last node) | `test_inv01_guard.py` (22), `test_guard_wiring.py` (4) | implemented |
| INV-01 | `agents/rating.py`, `agents/schemas.py` | `test_rating_invariants.py` (4), `test_rating_integrity.py` (16) | implemented |
| INV-02 | `agents/schemas.py:180` (`position_sizing`), `safety/sizing.py` | `test_post_screen.py` (19), `test_inv02_guard.py` (39) | implemented |
| INV-03 | `dataflows/date_window.py`, `agents/state.py`, `safety/freshness.py`, `safety/graph_node.py` | `test_inv03_provenance.py` (28), `test_inv03_freshness.py` (63), `test_guard_wiring.py` (4) | implemented |
| COST-01 | `default_config.py` (8 / 8 / 3), `docs/evidence/cost01-2026-11-19/` | `test_config_cost.py` (4) | implemented |
| GOV-01 | `memory/log.py`, `prompts/prompt_v1.0.yaml`, `prompts/prompt_v1.1.yaml` | `test_memory_log.py` (101) | implemented |

## The one row that matters

**FR-04's export path is unconfirmed.** The source says "CLI-facing today; confirm
programmatic export". `stats_handler.py` renders cost to a terminal; whether a
programmatic consumer can read the same numbers without scraping stdout is the
question the parenthetical leaves open. FR-04's fit criterion is about attribution,
which a CLI display satisfies only if something other than a human reads it.

**INV-02, INV-03 and GOV-01 are no longer partial.** `safety/sizing.py` parses the
percentage and applies the cap, `safety/freshness.py` turns `input_provenance` into a
`REVIEW` verdict and `safety/graph_node.py` calls it at the decision layer, and the
versioned runtime prompts are committed under `prompts/`. Each has tests cited in the
table above.
