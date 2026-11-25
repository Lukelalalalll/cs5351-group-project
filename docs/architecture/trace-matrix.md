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
| FR-05 | — none named | — | **not implemented** |
| INV-01 | `agents/rating.py`, `agents/schemas.py` | `test_rating_invariants.py` (4), `test_rating_integrity.py` (16) | implemented |
| INV-02 | `agents/schemas.py:180` (`position_sizing: str \| None`) | `test_post_screen.py` (19) | partial |
| INV-03 | `dataflows/date_window.py`, `agents/state.py`, `default_config.py` | `test_inv03_provenance.py` (28) | partial |
| COST-01 | `default_config.py` (8 / 8 / 3), `docs/evidence/cost01-2026-11-19/` | `test_config_cost.py` (4) | implemented |
| GOV-01 | `memory/log.py`, `prompts/prompt_v1.0.yaml` | `test_memory_log.py` (101) | partial |

## The two rows that matter

**FR-05 has no contact point.** Its `source` names `notes/three-changes.md goal 3`
and nothing else — no module, no state field, no config value. A requirement whose
only named source is the document that proposed it has not been built. If the
deliverable is scored on the code, FR-05 is the one that reads as missing.

**FR-04's export path is unconfirmed.** The source says "CLI-facing today; confirm
programmatic export". `stats_handler.py` renders cost to a terminal; whether a
programmatic consumer can read the same numbers without scraping stdout is the
question the parenthetical leaves open. FR-04's fit criterion is about attribution,
which a CLI display satisfies only if something other than a human reads it.

## The three partials

**INV-02.** `position_sizing` is `str | None` free text with no numeric validator. The
requirement needs a percentage parsed out of it and a cap applied, with an
unparseable value resolving to REVIEW. `test_post_screen.py` covers the screening
step; the parse does not exist.

**INV-03.** The recording half is implemented and tested: `input_provenance` carries
twelve required fields through the subgraph output schema, and 28 cases assert the
reducer's properties and the two analyst paths. The deciding half — the guard that
reads those records and resolves to REVIEW — is D's and does not exist. Until it
does, INV-03 records provenance but does not act on it.

**GOV-01.** `memory/log.py` is the existing decision log and carries 101 cases.
`prompts/prompt_v1.0.yaml` is named as the version source and is not in the
repository yet — the prompt files are being assembled from the live agent prompts.
The log half exists; the version half is pending.
