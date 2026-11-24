# CS5351 Group Project — TradingAgents

Course project for **CS5351 Agentic Software Engineering**: an AI-enabled software
application built with an AI coding agent under human supervision.

We vendored **TradingAgents** (TauricResearch) as our baseline and are changing it
against ten frozen requirement ids. Upstream code is kept intact; our changes are
deliberate and small.

---

## What the project is

A multi-agent stock-analysis pipeline: analyst agents gather data for a ticker,
bull and bear researchers debate it, a research manager adjudicates, risk analysts
take a position, and a portfolio manager emits a final rating.

We make **three changes** to the vendored baseline:

1. **Cost control (COST-01).** Bound spend at the tool-call boundary, not the
   round boundary: `max_tool_rounds = 8`, `news_article_limit = 8`, three
   `global_news_queries`. Token usage is metered per agent per LLM call
   (**FR-04**) and exposed at the end of a run, not only in the CLI.
2. **Two-phase structured research debate (FR-01, FR-02).** Bull and bear each
   produce structured idea cards under Osborn's rules (defer judgement, pursue
   quantity, build on others, combine and improve); the Research Manager adjudicates
   from the cards. The debate stops on convergence or at `max_debate_rounds`, and
   records the round count and the termination reason.
3. **Deterministic safety guard (FR-05, INV-01).** Every final decision passes a
   plain-code checkpoint before any downstream consumer reads it. No LLM decides
   whether a decision is safe. `final_rating` is one of `Buy`, `Overweight`,
   `Hold`, `Underweight`, `Sell`, `REVIEW`; **`REVIEW` is never a tradeable
   position**.

Also in scope: point-in-time input provenance (**INV-03**), position-size parsing
(**INV-02**), and the governance of the project itself (**GOV-01**).

---

## Quick start

Requires **Python >= 3.11**.

```sh
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"        # the package + ruff + pytest
cp .env.example .env           # then fill in the keys you need
tradingagents                  # the CLI
```

Some providers need extras, e.g. `pip install -e ".[bedrock]"` for Amazon Bedrock
(`langchain_aws`).

Keys live only in `.env`, which is git-ignored. Never commit one, never paste one
into a prompt or a transcript.

---

## Repository layout

```
src/tradingagents/          the vendored package
  agents/                   analyst, researcher, manager agents; rating.py
  graph/                    graph wiring (setup.py is C-owned)
  dataflows/                the ONLY place third-party data vendors are imported
  llm_clients/  memory/     provider clients, run memory
  reporting.py
src/cli/                    the "tradingagents" CLI; entry point src/cli/main.py
src/main.py                 thin launcher
test/offline/               the gate suite (no network, no keys)
test/live/                  integration tests (real keys; skipped by default)
docs/req/requirements.yaml  the 10 requirement ids and their fit criteria
docs/architecture/adr/      ADR 001 (cost), ADR 002 (context), ADR 003 (INV-03)
docs/code-governance/       structural, verification, and tool constraints
docs/bug-diary.md           real defects and what invariant was missing
docs/review-memo.md         the review standard and the merged-PR table
docs/ai-use-log.yaml        the course AI-use log
docs/status.md              frozen values, changes, open questions
docs/evidence/              evidence packages (frozen)
docs/report/  docs/review/  report sections and cross-review artefacts
transcripts/                meeting and session records (frozen)
BASELINE.md                 provenance of the vendored code
```

---

## The ten requirement IDs

Frozen: never renumbered, never reused. Additions get new ids.

| ID | Statement (short) |
|---|---|
| **FR-01** | Two-phase research debate: structured idea cards under Osborn's rules; manager adjudicates from the cards |
| **FR-02** | Debate terminates on convergence or at `max_debate_rounds`; records the round count and the reason |
| **FR-03** | A single-ticker analysis emits a structured decision: rating, executive summary, thesis, key evidence |
| **FR-04** | Token usage metered per agent per LLM call and exposed programmatically at the end of a run |
| **FR-05** | Every decision passes a deterministic guard before any downstream consumer reads it |
| **INV-01** | `final_rating` in {Buy, Overweight, Hold, Underweight, Sell, REVIEW}; `REVIEW` is never tradeable; the guard makes no LLM call |
| **INV-02** | The suggested position size parses to a percent |
| **INV-03** | Point-in-time input provenance: each input records what was requested and when it was fetched |
| **COST-01** | Cost bounded with the levers 8 / 8 / 3, measured against a recorded baseline batch |
| **GOV-01** | Project governance: plan-first, ownership, frozen ids, reviewed changes |

Full statements and fit criteria: `docs/req/requirements.yaml`.

---

## Tests and CI

```sh
pytest test/offline            # what we run before committing
python3 scripts/validate_requirements.py
ruff check src/
```

`test/conftest.py` blocks the network for every test without the `integration`
marker, so the offline suite needs no credentials. `test/live/` holds the
integration tests (real keys) and is not part of the gate.

CI runs **three jobs on every PR** (`.github/workflows/ci.yml`):

1. **Schema Gate** — validates `requirements.yaml` against `req-schema.json`.
2. **Offline Test Gate** — `pytest test/offline -v`.
3. **Static Analysis Gate** — `ruff check src/`.

"Green" means all three pass on the PR's head commit and the PR is mergeable.
Branch protection is not yet enforced, so the human is still the gate.

---

## Governance

- `AGENTS.md` — entry point: layout, owners, invariants, frozen paths.
- `Prompt.md` — the static launch instruction: plan, stop, staged gates.
- `docs/code-governance/structural-constraints.md` — boundaries, the vendor-import
  rule, the safety guard, frozen paths.
- `docs/code-governance/verification-constraints.md` — the test pyramid, CI jobs,
  the flaky loopback test, who may change `test/offline/`.
- `docs/code-governance/mcp-tool-manifest.md` — permitted tools and secret handling.
- `docs/review-memo.md` — the review standard and the merged-PR table.
- `docs/bug-diary.md` — real defects and the invariants they exposed.

---

## Where the evidence lives

- `docs/evidence/cost01-2026-11-19/` — the COST-01 Before/After records, protocol
  scripts and `SHA256SUMS.txt`, so the numbers can be recomputed from a clone.
- `docs/evidence/c-debate-2026-11-19/` — debate evidence.
- `docs/report/` — C's report sections and the INV-03 provenance report.
- `docs/review/` — cross-review artefacts.
- `transcripts/` — meeting and session records.
- `docs/status.md` — the single place to check what is done and what is open.

`Report.md` (the release report) is not written yet.

---

## Team roles

| Role | Area |
|---|---|
| **A** | Governance: `AGENTS.md`, `Prompt.md`, `.opencode/`, `.agent/`, `README.md`, CI gates |
| **B** | Requirements and architecture: `docs/req/`, `docs/architecture/`, `docs/status.md` |
| **C** | Implementation and report: graph wiring (`setup.py`), analysts, core changes, `docs/report/` |
| **D** | Safety guard: `src/tradingagents/safety/`, rating and schema handling |
| **E** | Verification: `test/`, CI workflows, the release report |

Ownership is per path in `.opencode/permissions.jsonc`. If you are unsure who owns
a file, stop and ask.

---

## Upstream attribution

The baseline is [TauricResearch/TradingAgents](https://github.com/tauricresearch/tradingagents)
at commit `9fa1196fffbcfd9de5146d2dd2869df84ab99838`, vendored unmodified. See
`BASELINE.md` for the retrieval record and the file-level provenance.

Licensed under the **Apache License 2.0** (see `LICENSE`), inherited from upstream.
