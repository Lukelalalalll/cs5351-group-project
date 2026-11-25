# CS5351 Agentic Software Engineering Project — Project Summary Report

> **Project summary report.** This report covers the project goals, engineering process, requirements, architecture, governance, verification, human oversight and process optimisation. Individual reflections and team-contribution calculations are intentionally presented separately. Repository state recorded for this report: main `5c2e731`, 339 files, full offline suite 1,860 passed / 1 skipped.

| Item | Value |
|---|---|
| Course | CS5351 Software Engineering, 2026-2027 Semester A |
| Team | Group 11 |
| Repository | https://github.com/Lukelalalalll/cs5351-group-project |
| Base application | TradingAgents (TauricResearch), vendored at commit `9fa1196` |
| Report scope | D6 project summary report |
| Date | 2026/11/25 |

## 0. Team, roles, and relative contribution

### 0.1 Team members

| Role | Name | Student ID | GitHub | Main responsibility |
| :--- | :--- | :--- | :--- | :--- |
| A | Zhang Tianhao | 60473323 | Lukelalalalll | Team lead; integration and merge control; governance |
| B | YUAN Wuyang | 60211808 | y0371-yang | Requirements and architecture; evidence review; ADRs |
| C | LI Runyao | 60671980 | liry10 | Cost control, token metering, structured debate, INV-03 provenance |
| D | HUNAG Pengcheng | 60678605 | pucailaomantou | Deterministic safety guard (INV-01/02/03) |
| E | YANG Nuowen | 60994301 | Yngger | Verification tests, CI gates, technical debt and report |

### 0.2 Relative contribution

Contributions are measured by pre-agreed productive hours per sprint. The mean is 52.0 hours; each weight is the member's total divided by that mean. Weights are rounded to two decimals; the exact weights sum to 5.00.

| Member | S1 | S2 | S3 | S4 | S5 | Total | Weight |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A Zhang Tianhao | 8 | 10 | 12 | 10 | 12 | 52 | 1.00 |
| B YUAN Wuyang | 4 | 8 | 10 | 14 | 14 | 50 | 0.96 |
| C LI Runyao | 9 | 13 | 17 | 9 | 11 | 59 | 1.13 |
| D HUNAG Pengcheng | 4 | 8 | 12 | 12 | 12 | 48 | 0.92 |
| E YANG Nuowen | 4 | 8 | 12 | 14 | 13 | 51 | 0.98 |
| **Mean** | | | | | | **52.0** | 1.00 |

Formula: `weight_i = total_i / mean(total)`.

## 1. Project overview

### 1.1 The application and why we selected it

The team enhanced **TradingAgents**, an open-source multi-agent stock-analysis application, using OpenCode as the coding agent under explicit human supervision. The project used **DeepSeek-V4-Flash** as its large language model. The upstream project at commit `9fa1196` was vendored unchanged: 207 files, `sha256` verified, with the retrieval record kept in `BASELINE.md` and the pristine upstream README archived at `docs/upstream/README-9fa1196.md`. The team then made deliberate, requirement-driven changes on top of that frozen baseline rather than rewriting it.

TradingAgents is a good fit for the course for three reasons. First, it contains a genuine AI component: a pipeline of LLM-driven agents that analyse a ticker, debate an investment thesis, take a risk position and emit a final decision. Second, it contains a natural safety boundary: the model's decision is free text and must be converted into a constrained rating and position before any consumer reads it. Third, it has a real, measurable engineering defect that the course cares about: a single-ticker analysis is slow and token-expensive, and the debate is almost entirely free-form.

These three observations became the team's three improvement goals, recorded verbatim from the kick-off meeting in `notes/three-changes.md`:

1. **Cost** — a single ticker analysis burns too many tokens and takes too long; make it cheaper and faster without losing decision quality.
2. **Debate quality** — the bull/bear discussion is free-form; structure it so the Research Manager can weigh arguments.
3. **Safety** — the agent's final decision goes straight out; add a boundary where deterministic code checks the AI's output before anything is acted on.

### 1.2 Scope: ten frozen requirements

The three goals were decomposed into ten requirement ids, frozen on 2026-11-17 and never renumbered: **FR-01..FR-05** (functional), **INV-01..INV-03** (invariants), **COST-01** (cost), and **GOV-01** (governance). In one sentence each:

- **FR-01** — the research debate must run in two phases: bull and bear each produce structured idea cards under Osborn's rules, and the Research Manager adjudicates from those cards.
- **FR-02** — the debate must terminate on convergence or at `max_debate_rounds`, and must record the convergence round and the termination reason.
- **FR-03** — a run must emit a structured final decision with a rating, an executive summary, an investment thesis and cited key evidence.
- **FR-04** — token usage must be metered per agent per call and exposed programmatically, not only through the CLI.
- **FR-05** — every final decision must pass a deterministic guard before any consumer reads it.
- **INV-01** — `final_rating` is one of six values, `REVIEW` is never consumed as a tradeable position, and the guard's pass/fail path contains no LLM call.
- **INV-02** — the suggested position size must parse to a percentage, must respect the configured cap, and an unparseable size must resolve to `REVIEW`.
- **INV-03** — each point-in-time input the decision reads is judged by the class/semantics freshness limit (`market_close` 4; `fundamentals` `filing_date` 120, `period_end` 180); missing or unreliable time, an over-limit input, or a class with no configured limit resolves to `REVIEW`; window-based fetches are out of scope.
- **COST-01** — a run must use `8 / 8 / 3` and a ten-run batch must beat the active baseline on both mean and median total tokens, using only runs whose data-integrity preconditions hold.
- **GOV-01** — every decision record must carry prompt version, model identifier, rule version and input-evidence fingerprint.

The project therefore contains a genuine AI component (the LLM debate and decision path) and a genuine safety boundary (the deterministic guard and the review fallback), which is the course's core expectation.

## 2. Software engineering process

### 2.1 Process model and cadence

The team used a short-sprint, PR-based process with a single integration branch (`main`) and a mandatory human gate before code generation. The process has five repeating stages:

1. **Specify** — turn a discovered need into a requirement with an id and a machine-checkable fit criterion in `docs/req/requirements.yaml`.
2. **Plan** — the coding agent produces an execution plan (files, interfaces, tests) and stops for human approval before writing code.
3. **Build** — the agent implements only the approved scope on a topic branch.
4. **Verify** — offline tests, the schema validator and static analysis run locally and in CI.
5. **Record** — `docs/status.md`, the debt register, ADRs and evidence are updated in the same change.

`AGENTS.md` is the single entry point for the coding agent. It states the build target, the reading order for architecture artifacts, the frozen baseline, what is readable/modifiable/frozen, module ownership, integration contracts and the verification requirements. Ownership is explicit: `src/tradingagents/graph/setup.py` belongs to C; the deterministic guard belongs to D; everything else belongs to the leading workstream and requires a prior agreement. This avoided two agents editing the same wiring file.

```mermaid
flowchart TD
    G[Goal from a meeting] --> R[Requirement id and fit criterion]
    R --> P[Agent execution plan]
    P --> H{Human approval}
    H -->|rejected| P
    H -->|approved| B[Build on a topic branch]
    B --> V[Offline tests, schema and static analysis]
    V --> PR[Pull request and review]
    PR --> S[status.md, debt, ADR and evidence]
    S --> M[Merge to main]
```

### 2.2 Milestone timeline

The team worked in short sprints, but the repository does not record the sprint boundaries. The dated evidence therefore supports a **milestone timeline**, not a complete sprint calendar; the diagram records when the artifacts landed, not how many hours each phase took.

```mermaid
gantt
    dateFormat  YYYY-MM-DD
    title Project milestones (repository evidence)
    section Requirements
    D1 registry frozen                    :2026-11-17, 1d
    COST-01 baseline measurement          :2026-11-18, 1d
    INV-03 per-class rewrite (#13)        :2026-11-23, 1d
    INV-03 freshness semantics (#38)      :2026-11-25, 1d
    section Architecture
    Vendor upstream + D2 blueprint/ADRs   :2026-11-19, 1d
    ADR 003 landed (#25)                  :2026-11-25, 1d
    D2 registers (#33)                    :2026-11-25, 1d
    section Build
    Cost config + structured debate (#7)  :2026-11-20, 1d
    Guard implementation (#34)            :2026-11-25, 1d
    Guard graph wiring (#40)              :2026-11-25, 1d
    section Verification
    Offline tests + CI + evidence (#8/#10/#15) :2026-11-21, 1d
    Provenance recording (#21)            :2026-11-24, 1d
    Provenance tests (#23/#26)            :2026-11-25, 1d
    AI-use log gate (#41/#44)             :2026-11-25, 1d
    section Governance and report
    D4 records (#27/#28)                  :2026-11-25, 1d
    D3 control plane (#18)                :2026-11-23, 1d
    D3/D4 governance docs (#28/#37)       :2026-11-25, 1d
    Report/transcripts start              :2026-11-22, 1d
    Final report/transcripts              :2026-11-25, 1d
```

The dates are read from the merge history and the status file. In particular, the guard implementation and wiring are 2026-11-25 milestones, not the 2026-11-20 "debate and guard" block that an earlier draft showed; the earlier date covered the cost/debate work only.

### 2.3 Human gates

The team enforced the course rule that the human approves tests before implementation. In practice this showed up as **test-first red tests**: where a requirement was not yet implemented (for example the `check_position_size()` guard), the team wrote the test so that it fails with an `ImportError` rather than skipping it. A skipped test would hide an unimplemented requirement; a red test makes the gap visible and keeps the requirement enforceable.

The agent was also required to stop and report rather than silently "fix" a mismatch; the transcript records two such refusals, analysed in Section 7.

### 2.4 Repository and PR discipline

Every change travelled through a topic branch and a pull request. `docs/status.md` is the single place to check what is done, frozen, or open, and it is updated when something merges. The team explicitly records superseded values rather than deleting them, so the history of *why* a value changed survives.

Representative PRs:

| PR | Change | Why |
| :--- | :--- | :--- |
| #5 | Architecture blueprint, ADR 001/002, FR-02 state contract | D2 architecture |
| #10 | Offline verification tests for COST-01, FR-02, INV-01 | E's verification workstream |
| #15 | Schema gate, CI workflow, debt register | E's D3 workstream (merged) |
| #21 | INV-03 provenance recorded in `AgentState.input_provenance` | C's provenance phase 1 |
| #23 | INV-03 provenance tests promoted to `test/offline/` | Make the tests run in CI |
| #34 | Deterministic guard implementation (guard/sizing/freshness + 175 tests) | INV-01/02/03 |
| #38 | `freshness_limits_by_semantics`: filing 120 / period 180 | Align guard with requirements |
| #40 | Deterministic guard wired as the last graph node | Make FR-05/INV-01/INV-03 effective |
| #41/#44 | AI-use log gate added to CI | D7 gate 6 |

D1, the cost-baseline migrations and the 141-row wording change went through PR #1-#11 and #16; `status.md` keeps the full list.

Parallel PRs that both touched `requirements.yaml` were sequenced deliberately. The team lead stated in review that #11 and #13 both edit the registry, that `INV-03` and `COST-01` are adjacent, and that the rebase would be staggered so the two changes would not be merged at the same time. This is a small but concrete example of integration management rather than optimistic merging.

### 2.5 Cross-review

The team used a review loop in which one member audited another member's evidence before merge; the concrete cases are analysed in Section 7.7.

## 3. Requirements engineering (D1)

### 3.1 Machine-readable registry

`docs/req/requirements.yaml` holds ten requirements. Each entry carries an id, a type, a statement, a **metric + threshold + verification** fit criterion, a MoSCoW priority, and a source link. `docs/req/req-schema.json` is the JSON Schema that CI validates the registry against, and `scripts/validate_requirements.py` performs the validation. A non-functional requirement is never expressed as an adjective; it is expressed as a measurable threshold and a verification method.

The following table highlights the five requirements most directly discussed in this report; it is not a replacement for the complete ten-entry registry:

| Id | Type | Fit criterion (abridged) | Verification |
| :--- | :--- | :--- | :--- |
| FR-02 | functional | 100% of records carry `termination_reason` and `convergence_rounds`; 0 runs exceed the cap | Drive the bear writer; `max_debate_rounds=0` terminates |
| INV-01 | invariant | 0 out-of-enum ratings; REVIEW never traded; 0 LLM calls in the guard | Inject bad ratings; assert REVIEW; static inspection |
| INV-02 | invariant | 0 over-cap or unparseable position sizes pass | Unit-test the guard with bad inputs |
| INV-03 | invariant | 0 tradeable decisions on missing, unreliable, over-limit or unconfigured PIT inputs | Provenance + guard tests: limit-1/limit+1, missing as_of, unconfigured class |
| COST-01 | cost | 8/8/3; batch mean < 160315.8 and median < 159615 | Config assertion plus a measured batch under preconditions |

FR-01, FR-03, FR-04, FR-05 and GOV-01 are summarised in Section 1.2; the registry carries the full statement, metric and source for all ten.

### 3.2 MoSCoW and the explicit tradeoff

All ten requirements are **Must**. The tradeoff is stated explicitly in the registry rather than hidden:

- A wall-clock latency budget was **rejected** because the repository defines no latency target and the notes give no duration, so any threshold would be invented.
- A decision-quality regression was **rejected** because no labelled baseline exists to compare against.
- Security (input sanitisation) and reproducibility coverage were **deferred**; ids would be added, never renumbered, if time allowed.

This is a deliberate choice about *what not to specify*, which is as much a part of requirements engineering as what to specify. A requirement with an invented threshold is worse than an absent requirement because it looks enforceable while being unfalsifiable.

### 3.3 Requirement discovery and source linkage

Every requirement carries a `source` link: COST-01 to `default_config.py` and the measurement, INV-01 to `rating.py`/`schemas.py` and the existing REVIEW fail-safe, INV-02 to the free-text `position_sizing`, INV-03 to `state.py` (`input_provenance`), ADR 003, and the per-class/semantics limits, GOV-01 to `memory/log.py`. This turns the registry into a traceability artifact: a reader can follow any requirement back to the code shape that makes it necessary.

### 3.4 Requirement volatility

The clearest evidence of requirement volatility is COST-01, whose acceptance baseline moved three times, each move recorded with a reason:

| Date | Active baseline | Reason for the move |
| :--- | :--- | :--- |
| 2026-09-01 | mean 108901.0 | Initial D1 measurement |
| 2026-11-18 | mean 163633.2 | The 09-01 records carried no `data_fetch` status, so input completeness could not be verified |
| 2026-11-19 | mean 160315.8 | The ticker news window was anchored to the analysis date, so baseline and After now share one protocol |

Only the latest baseline is active; the earlier two are retained with `baseline_status: superseded` and a `superseded_reason`. They are never deleted and never mixed into a result. This is the process answer to volatility: a change is allowed, but it must be recorded, justified, and must not rewrite history.

The registry also records the COST-01 **amendment**: the original criterion assumed a round cap would reduce tokens, the measurement contradicted it, and the criterion was rewritten as a batch comparison on mean and median, with the reason in the `amended` field.

### 3.5 Ambiguity resolution

Several ambiguities were resolved by evidence rather than by preference.

**The 141-row exclusion.** Two Before runs returned 141 market rows while the rest of the batch returned 252, and 141 matches neither requested range the batch observed (252 or 264). The team did not average the difference away: it excluded the runs, retained them as records, and replaced them with same-protocol supplements whose market evidence is committed. A record with no requested-range field cannot independently confirm its own request, and 141 is an incomplete fetch rather than a narrower window.

**Per-run versus batch comparison.** The original criterion asked each run to be strictly below the baseline, but the distribution was bimodal, so a single run could not carry the comparison; the team replaced it with a ten-run batch comparison on **both mean and median**, recorded as an amendment rather than a silent edit.

A third ambiguity was the row-count precondition: `market_rows == 252` would have treated a legitimate 264-row window as a failure, so it was changed to "equals the row count of the requested range". A criterion that looks precise can still be wrong; the fix was to match the request, not a hardcoded number.

**An unsatisfiable invariant, then a provenance invariant.** The first INV-03 required REVIEW whenever any key input's as-of date differed from the trade date; that is unsatisfiable, because a Monday run reads Friday's close. The team rewrote it as per-input-class freshness, then removed `macro` as a window-based fetch and added a semantics override for `fundamentals`: `filing_date` 120, `period_end` 180. The final implementation is provenance-based: the analyst nodes record each point-in-time input's real `as_of` in `state.input_provenance`; the guard fails closed when the time is missing or unreliable, when the input is over its limit, or when the class has no configured limit. Window fetches are out of scope.

### 3.6 Requirement-to-evidence trace

The full trace matrix is `docs/architecture/trace-matrix.md`. On record today: FR-02 maps to `test_debate_termination.py`, INV-01 to `test_rating_invariants.py`, COST-01 to `test_config_cost.py`, and the regression suite covers the remaining functional and governance requirements. INV-02 and INV-03 are covered by the guard tests and provenance tests. INV-03 became effective at runtime after the deterministic guard was wired into the graph in PR #40. The registry's `verification` field is the authoritative mapping.

## 4. Architecture (D2)

### 4.1 Runtime pipeline and module map

`architecture-blueprint.md` is the master constraint document read by the planning agent. It defines scope, architectural drivers, system boundaries, components, authority boundaries, agent workflow, permissions, verification strategy, observability and change policy. The runtime pipeline is:

```mermaid
flowchart TD
    A[Analysts: market and news] --> B[Research debate: bull and bear]
    B --> C[Research Manager]
    C --> D[Trader]
    D --> E[Risk debate: aggressive, neutral, conservative]
    E --> F[Portfolio Manager]
    F --> G{Deterministic guard}
    G -->|pass| H[Consumers: CLI, reporting, HTML, memory log, portfolio]
    G -->|fail or REVIEW| I[REVIEW — not tradeable]
```

The blueprint's central observation is that the last row is five consumers with no single point they all pass through. That is why the architecture introduces a decision boundary: the guard becomes the one place every consumer passes, so FR-05, INV-01, INV-02 and INV-03 can be checked by one assertion instead of four.

The module map assigns one responsibility per area:

| Area | Modules | Responsibility |
| :--- | :--- | :--- |
| Orchestration | `graph/setup.py`, `graph/trading_graph.py`, `graph/conditional_logic.py`, `graph/propagation.py`, `graph/analyst_execution.py` | Wire the agents; own the loop and its termination conditions |
| Agents | `agents/analysts/*`, `agents/researchers/*`, `agents/risk_mgmt/*`, `agents/trader/trader.py`, `agents/managers/*` | One node each; prompt in, structured output out |
| Contract | `agents/state.py`, `agents/schemas.py`, `agents/rating.py`, `agents/structured.py`, `agents/researchers/debate.py`, `agents/researchers/debate_schemas.py` | Shapes that cross a node boundary, and the enum guarding the final rating |
| Data | `dataflows/router.py`, `dataflows/date_window.py`, `dataflows/vendors/*` | Vendor dispatch, date clamping, per-vendor fetch |
| Cost | `default_config.py`, `agents/tools.py` | Configured limits, and the tool functions the model calls directly |
| Provenance | `memory/log.py`, `memory/settlement.py` | The decision record |
| Surface | `cli/*`, `reporting.py`, `report_html.py` | Display and export |

The module map is also a set of seams. A seam is a place where a change may cross a module boundary. The team identified five: the decision boundary (the guard), the tool-usage boundary (`tools.py` and the message history), the date boundary (`date_window.py`), the record boundary (`memory/log.py`), and the context boundary (the message history and the compaction point). Every requirement lands on one of these seams, which is why the architecture can be changed without editing arbitrary files.

### 4.2 ADR 001 — bound cost at the tool-call boundary

The first ADR is the clearest example of architecture being driven by measurement rather than intuition. COST-01 was written assuming that lowering `max_tool_rounds` from 20 to 8 would reduce token usage. The baseline contradicted that assumption:

| Quantity | Observed | Configured | Binds? |
| :--- | :--- | :--- | :--- |
| `tool_rounds` | 3-5 in every run | 20, target 8 | No |
| `tool_calls` | 20-28, mean 24.2 | No limit | — |
| Global news articles | 30 or 70 | 10 per query x 5 queries | Not shown to bind in that batch (later revised) |

The same batch produced three correlations: `r(tool_calls, total_tokens) = 0.79`, `r(input_tokens, total_tokens) = 0.9995`, and `r(global_articles, total_tokens) = -0.19`. Cost is context size, and context grows with each tool result appended; article count did not predict cost in that batch.

The decision was to enforce the budget on **tool calls**, at the one place that already observes them — the conditional edge in `graph/setup.py` — and to demote `max_tool_rounds` to a coarse backstop. The ADR considered and rejected three alternatives: lowering `max_tool_rounds` further to 3 (it would truncate the debate rather than the data fetching), capping article counts harder (the measured correlation was negative), and capping context at the LLM client (it would truncate the model without warning). The consequence is honest: the budget can only act between rounds, not inside a batch of parallel calls, so the overshoot is bounded by the largest batch rather than by zero. The ADR also requires `budget_exhausted` to be written into the decision record rather than swallowed.

The Addendum records that the later 2026-11-19 comparison found a 7.84% mean drop, input-side, which partially contradicts the earlier "not shown to bind" statement. The narrower claim survives: the round cap still did not bind (rounds stayed at 3-5), and the call budget remains the control on the quantity observed to move.

### 4.3 ADR 002 — layered context, compaction and re-injection

The second ADR specifies a proposed context-management design with five layers of different lifetimes. The ADR documents the design rationale and trade-offs; this report does not treat the proposal itself as evidence that runtime compaction has been implemented:

| Layer | What it holds | Where it lives | Grows during a run? |
| :--- | :--- | :--- | :--- |
| System prompts | Each agent's role and output contract | Agent modules | No, fixed |
| Analyst reports | Four structured reports, written once each | `AgentState` fields | No, one write per analyst |
| Tool results | Raw return of every tool call | `messages`, via `add_messages` | **Yes, unbounded** |
| Debate history | Bull and bear turns | `investment_debate_state` | Yes, bounded by `2 x max_debate_rounds` |
| Cross-run memory | Lessons from settled past decisions | `memory_note` | No, fixed size |

The growth is structural, because `AgentState` inherits `MessagesState` and `messages` is append-only. The only existing bound is `max_recur_limit: 100`, which is a super-step count, not a token count; a single tool call returning 30,000 tokens consumes one step. A step count cannot bound a size.

The decision is to compact only the tool-results layer, at the analyst-loop boundary, triggered by a token threshold expressed as a ratio of the model's declared context window. The other four layers are pinned because a criterion or a downstream agent reads them directly: FR-02 reads `count` and the debate state, and the manager agents read the report fields. Compacting a value that a criterion asserts on would make the criterion untestable.

Compaction uses a deterministic digest, not a model summary, in two tiers: every tool gets name, arguments, response length and (where tabular) row count plus first/last timestamp. The digest is injected and testable offline. After compaction, a fixed set is re-injected: analysis date and `as_of`, resolved instrument context, analyst reports, and `memory_note`. Compaction rewrites the `content` of a `ToolMessage` in place and never deletes the message, because deleting a tool result while the assistant turn still requests it produces a request the provider rejects.

The ADR's negative consequences are recorded, not hidden: a digest is lossy and the loss is not recoverable inside the run; a wrong digest is worse than no digest because it is silently trusted; and the threshold ratio is a judgement, not a measurement.

```mermaid
flowchart LR
    L1[Identity and standing constraints] --> ASM[Assemble]
    L2[Retrieved knowledge] --> ASM
    L3[Conversation history] --> ASM
    L4[Resumable state] --> ASM
    L5[Current task] --> ASM
    ASM --> BUD{Token budget cap?}
    BUD -->|under| LLM[Model call]
    BUD -->|over| CMP[Compact tool results to a deterministic digest]
    CMP --> REI[Re-inject the fixed set]
    REI --> LLM
```

### 4.4 Authority boundaries and the FR-02 state contract

The central architectural rule is the separation of **advisory** model output from **authoritative** deterministic code. The LLM may propose a rating or a position size, but only plain code may accept or reject it. The guard is plain code and contains no LLM call, which is both an architectural rule and an invariant (INV-01).

The FR-02 state contract is a good example of architecture constraining tests. The debate outcome lives on `InvestDebateState`, written by the researchers, not by the routing edge. The bear speaks second in each round, so its node closes the round and records the outcome; `conditional_logic.py` only reads `count` to decide whether another round starts.

| Field | Type | Written by | Read by | Allowed values |
| :--- | :--- | :--- | :--- | :--- |
| `count` (existing) | int | Each researcher node, once per turn | Continuation check | 0 .. 2 x `max_debate_rounds` |
| `debate_rounds` | list | Bear researcher, at round close | Record builder | One entry per completed round |
| `convergence_rounds` | int or None | Same point | Decision record; FR-02 test | Round index, or None |
| `termination_reason` | str | Same point | Same | `"converged"` or `"max_rounds"` |

Convergence is structural: a round converges when each side's newly added cards carry the same stance signature as that side's cards in the previous round. The empty case is excluded by construction, because a side that produced no cards (for example when structured output fell back to prose) is not evidence that its position settled. Without that guard, two empty sets would compare equal and every fallback run would report a convergence it did not have.

### 4.5 Invariants and traceability

The invariant register (D2.3) and the trace matrix (D2.4) connect each requirement to its enforcing component, its test/evidence and its runtime monitor. The three invariants are worth stating in full because they define the safety boundary:

| Invariant | Statement | Enforcing component | Verification | Fallback |
| :--- | :--- | :--- | :--- | :--- |
| INV-01 | Rating is one of six values; REVIEW is not tradeable; the guard has no LLM call | `rating.py`, guard, position mapper | Inject out-of-enum ratings; assert REVIEW; static check | Refuse to publish; emit REVIEW |
| INV-02 | Position size parses to a percentage and respects the cap; unparseable resolves to REVIEW | `schemas.py`, guard | Unit-test bad inputs | Refuse; emit REVIEW |
| INV-03 | PIT provenance: market_close 4; fundamentals filing_date 120 / period_end 180; missing/unreliable/over-limit/unconfigured -> REVIEW; window out of scope | `state.py`, `safety/freshness.py`, guard | Provenance tests + guard limit-1/limit+1, missing as_of, unconfigured class | Refuse to trade; emit REVIEW |

### 4.6 Status of D2 artifacts

ADR 001, ADR 002, ADR 003 and the blueprint are present. ADR 003 is Accepted and landed at `docs/architecture/adr/003-inv03-input-provenance.md`. The six D2 documents are merged (#33): invariants, trace matrix, memory design, permission model, runtime policy catalog and evaluation table.

## 5. Coding governance (D3)

### 5.1 The entry point and the reading order

`AGENTS.md` is the single entry point the coding agent reads. It declares the build target, the reading order for architecture artifacts, the code baseline, what is readable/modifiable/frozen, the module organisation, the integration contracts between modules, and the verification requirements that generated code must satisfy. The agent is told to read the requirement it is implementing before writing code, and to make the change that satisfies the fit criterion rather than the one that is easiest to test.

### 5.2 Ownership and permission boundaries

The governance model is a **default-deny ownership map**. Two areas are explicitly assigned because they are the most conflict-prone:

- `src/tradingagents/graph/setup.py` (graph wiring) belongs to C.
- The safety guard (deterministic pre-action checks, plain code) belongs to D.

D adds the guard but **does not edit the wiring**; D tells C what node/edge/state change the guard needs, and C makes it. Everything else belongs to the leading workstream and requires a prior agreement. This is a permission model expressed in prose, with a machine-readable counterpart in `.opencode/permissions.jsonc`: default no read/no write, a per-path whitelist, and human approval on the safety path, `docs/req/` and `test/offline/`.

### 5.3 Structural constraints and the covenant

The structural rules are:

1. Each architectural element maps to exactly one module.
2. New work extends the existing baseline; it never replaces it.
3. Every module and function references the architecture decision and invariant it implements.
4. Third-party imports live only under `src/tradingagents/dataflows/`, where vendor failures become `VendorError` subclasses rather than looking like facts about the market. `test/offline/test_layering.py` enforces this.
5. The safety guard is plain code with no LLM call.
6. Changing safety-critical code requires an architecture decision and human approval.
7. Rules are refreshed within one sprint of a requirements change.

### 5.4 Frozen set

The frozen set protects the artifacts that make the process auditable:

- `test/offline/` — the suite is the referee; it changes only as part of a reviewed change that says why.
- `docs/req/requirements.yaml` — requirement ids and criteria.
- `BASELINE.md` — the vendored baseline record.
- `transcripts/` — meeting and session records.
- The vendored source itself — never reformat, reorder imports, or delete "unused" files as part of another change.

That last rule became decisive when the static-analysis gate found nine style errors in vendored files (Section 6.3). The team kept the baseline unmodified and deferred the fixes rather than silently changing the baseline to make a gate green.

### 5.5 Plan approval in practice

The plan gate was not ceremonial. In the E workstream the agent reviewed the test setup, the frozen requirements and the existing offline suite, then produced a plan that identified three gaps (FR-02 convergence fields, INV-02 position parsing and cap, COST-01 config) and asked two questions before touching anything: whether the guard API existed, and whether to scope to gap-filling tests or also produce a coverage baseline. The human answered both, added a teammate update (C had changed the config to 8/8/3), and only then authorised the test files. This is the pattern the course asks for: plan, question, approval, build.

The D3 governance set is on main: `AGENTS.md` (entry point and ownership), `Prompt.md` (static launch instruction: produce a plan, stop for human approval, build in stages with a human gate at each stage, and never run to completion unattended), `.opencode/permissions.jsonc`, `.opencode/rules.md` and `.agent/rules.md`. The three `docs/code-governance/` documents (`structural-constraints.md`, `verification-constraints.md`, `mcp-tool-manifest.md`) are merged (#28).

## 6. Verification and CI (D4)

### 6.1 Test architecture

The offline suite is the referee. `test/conftest.py` blocks the network for every test without the `integration` marker, so the offline suite needs no API keys and is deterministic. `test/live/` holds the integration tests and is skipped by default. At the time of this report the offline suite includes the original regression suite, the three requirement test files added by E (`test_config_cost.py`, `test_debate_termination.py`, `test_rating_invariants.py`, 25 tests), the INV-03 provenance tests (38 tests) and the guard tests (175 tests). A full run reports **1,860 passed, 1 skipped** locally; the skip is the optional `langchain_aws` dependency. One member's Windows environment observed a failure in the `test_chatgpt_auth` loopback test that does not reproduce in WSL or in the repository's offline run; it is recorded as environment-specific rather than as a code defect.

Verification is three-tiered, as the requirement sheet asks:

| Tier | What it checks | Examples |
| :--- | :--- | :--- |
| Structural | Imports, module boundaries, permissions, architectural fitness | `test_layering.py`; guard reachability |
| Regression | Every change runs all prior suites; a regression blocks the merge | Full offline suite in CI |
| Behavioural | Quality thresholds and zero safety escapes | `REVIEW` never becomes a position; rating enum |

### 6.2 Test design lessons

Two lessons are worth recording because they changed the tests, not the code.

**Test the writer, not the router.** The first FR-02 test asserted that the router writes `termination_reason`. It failed with `KeyError` even after the field existed, because `ConditionalLogic.should_continue_debate()` is a pure decision function. The correct test drives `create_bear_researcher`, the node that closes each round and writes the provenance fields. Rewriting the test made the red light turn green honestly, without weakening the assertion. The test file now states the distinction in its module docstring so the next reader cannot repeat the mistake.

**The honest convergence value is 2, not 1.** A requested test asserted `convergence_rounds == 1`. Simulating the code showed that round 1 cannot converge by construction: convergence compares successive rounds' idea cards, so the earliest possible convergence is the second round the bear closes. The team asserted the honest value (`2`) and recorded why, instead of changing the code to fit the test. The test also checks the negative case, where the bear adds a new card in round 2, so the "not converged" path is covered too.

### 6.3 CI gates

`.github/workflows/ci.yml` implements four jobs on push and pull request to `main`:

```mermaid
flowchart LR
    PR[Push or pull request] --> S[Schema Gate]
    PR --> O[Offline Test Gate]
    PR --> R[Static Analysis Gate]
    PR --> A[AI-use Log Gate]
    S --> M[CI result]
    O --> M
    R --> M
    A --> M
    M -. branch protection not enabled .-> N[Merge remains a human action]
```

1. **Schema Gate** — `python scripts/validate_requirements.py` validates the registry against `req-schema.json`.
2. **Offline Test Gate** — installs the project and runs `pytest test/offline -v`.
3. **Static Analysis Gate** — runs `ruff check src/`.
4. **AI-use Log Gate** — `python3 scripts/check_ai_use_log.py` requires a log update when code or prompts change.

The workflow runs on every push to `main` and every pull request against `main`, on `ubuntu-latest` with Python 3.11 and `contents: read`; the four jobs run in parallel.

| Job | Command | What it covers | Current result |
| :--- | :--- | :--- | :--- |
| Schema Gate | `python scripts/validate_requirements.py` | Registry against `req-schema.json` (Draft 7, every error printed) | PASS, 10 requirements |
| Offline Test Gate | `pip install -e ".[dev]"` then `pytest test/offline -v` | Full deterministic regression suite, network blocked | 1,860 passed, 1 skipped |
| Static Analysis Gate | `pip install "ruff>=0.16"` then `ruff check src/` | Lint on `src/` only | All checks passed |
| AI-use Log Gate | `python3 scripts/check_ai_use_log.py` | Log update when code/prompt changes | Implemented (#41/#44) |

Against the six blocking gates in D7, the current coverage is:

| D7 blocking gate | Current CI | Gap |
| :--- | :--- | :--- |
| Test approval | Human process only | No automated gate |
| Static analysis | `ruff check src/` | No type-check, dependency check, or safety-path contract/security/API/permission check |
| Schema | Schema Gate | None |
| Semantic evaluation | Not implemented | No fixed evaluation replay on a prompt or model change |
| Regression | Offline Test Gate | None |
| AI-use log | AI-use Log Gate | None (runs on every PR) |

The schema gate is green, and it catches real errors: the team verified that main's YAML passes, and that changing a `total_tokens` value to a string is rejected. The offline-test gate is green on the three verification files and on the wider suite.

The static-analysis gate exposed a genuine governance conflict. The vendored baseline must remain unmodified, yet `ruff check src/` found nine pre-existing style errors in vendored files: two I001 import-sorting errors, three UP035 and three UP037 typing-modernisation errors, and one F401 unused import, spread across `bull_researcher.py`, `structured_capture.py`, and the Yahoo vendor files. Auto-fixing them would have changed the vendored source and invalidated the `sha256` baseline record. The team kept the baseline honest and did not hide the findings with ignore rules. After PR #15 introduced the workflow, PR #17 (commit `32e02b0`) fixed the nine vendored errors as a separate, reviewed lint-only change. As of main `5c2e731`, all four CI jobs are green and `DEBT-01` is resolved.

Branch protection is still pending. On the free private-repository plan it could not be enabled at the time of writing, so the CI **runs on every PR but does not yet block the merge**. The team states this honestly rather than claiming enforcement it does not have. This is itself a lesson: the first draft of `status.md` said the gates "must pass before merge", and the team lead's review corrected it because the mechanism behind the claim did not exist.

### 6.4 Technical debt

`debt-register.md` tracks debt by the AI-era categories. Two entries are relevant here:

- **Vendored lint debt inside `src/` — resolved.** The nine pre-existing style errors were fixed in PR #17 (commit 32e02b0) as a separate lint-only change, so `ruff check src/` now exits 0 and `DEBT-01` is resolved. The baseline remains the provenance anchor; the lint change is its own reviewed commit and is recorded in the status file.
- **Lint debt outside `src/`** — 37 unresolved ruff errors in tests and evidence scripts, ungated at the time of writing, because the static-analysis gate runs `ruff check src/` only.

The register separates Open from Resolved and does not delete resolved rows. The team also learned that a clean `git status` is not the same as a clean change: `ruff --fix` rewrote line endings in roughly 90 files (CRLF to LF), and staging them would have polluted the history. The fix was targeted staging plus a `.gitattributes` with `* text=auto`, and the repo-wide renormalisation was separated from the CI PR so it could not hide the real change.

## 7. Human oversight: what the agent did not do alone

The annotated transcripts record where the team interrupted, redirected, approved or rejected the agent. The following cases are the strongest evidence that the human supplied judgement the agent did not.

### 7.1 Rejected: testing only implemented functions

When the agent noticed the guard function did not exist, it asked whether to skip those tests. The team rejected the skip and required test-first red tests. Skipping would have hidden an unimplemented requirement; a red test keeps it enforceable. The agent then wrote the tests so that the missing function produces an `ImportError`, which is an honest failure rather than a quiet pass.

### 7.2 Rejected: a destructive instruction

The team asked the agent to run `git pull` to fix a persistent `KeyError`. The agent refused, analysed the call path, and showed that the failure was a **test-layer bug**: the test asserted a state write on a pure router. The human instruction would have discarded local work and would not have fixed the design flaw. The team approved the refusal and rewrote the test. This is the clearest case of the agent protecting the human from a bad instruction.

### 7.3 Rejected: an impossible assertion

The team lead asked for `convergence_rounds == 1`. The agent simulated the code and showed that round 1 cannot converge. The team rejected its own instruction on the evidence and asserted the honest value. The important point is not that the agent was right; it is that the team accepted an empirical argument against its own request.

### 7.4 Redirected: quality versus velocity

The static analysis gate initially would have blocked every PR on 46 pre-existing errors. The team scoped the gate to `src/` to keep the sprint moving, and logged the remaining debt instead of pretending the tree was clean. This is a deliberate, recorded tradeoff, not an accident. Later, when the vendored baseline was reverted, the team did not re-apply the auto-fix just to make the gate green; it kept the baseline invariant and moved the fix to the code owner.

### 7.5 Approved: preventing Git noise

`ruff --fix` rewrote line endings in roughly 90 files. The agent staged only the files with real content changes and proposed `.gitattributes` (`* text=auto`) to stop the churn. The team approved the targeted staging and later separated the repo-wide renormalisation from the CI change so the PR stayed scoped. This is a case where the agent noticed a problem the human had not asked about, and the human approved the fix without expanding the scope.

### 7.6 Human review caught what CI did not

The team lead's review caught three claims that would have been false in a merged artefact:

1. That the CI "must pass before merge", when branch protection was not enabled.
2. That the static gate auto-fixed the vendored files, when they had been reverted.
3. That the PR was correctly scoped, when stale test and requirement changes were still attached.

CI could not catch these because they are statements about the process, not code defects. The cross-review loop also caught a wording error in the COST-01 exclusion ("the other ten runs returned 252 rows" when the included set was five 252 and five 264), and the lead asked for the wording to match the evidence rather than the convenient summary. This is the clearest answer to "what did human oversight catch that the agent did not".

### 7.7 Cross-review as a control

The team used a second reviewer as a control on evidence, not just code: a schema field was checked against `req-schema.json`, the 141-row wording was matched to the evidence, and a transcript claim was required to have a permanent link. These are **evidence reviews**, which a coding agent cannot perform alone because it does not know which claims matter to the grader.

## 8. Process quality evidence

The project's process quality is best assessed through three connected outcomes: changes remained traceable, defects became visible, and related engineering artifacts were updated together. The detailed requirement history is presented in Section 3, the test and CI evidence in Section 6, and the human review cases in Section 7. This section therefore synthesises those results rather than repeating each case.

### 8.1 Traceability and controlled change

Requirement changes were recorded rather than silently overwritten. COST-01 retains its superseded baselines and amendment rationale; INV-03 retains the reasoning behind its move from an unsatisfiable date-equality rule to per-input freshness limits. These records allow a reviewer to distinguish a deliberate change in acceptance criteria from an accidental change in implementation.

### 8.2 Defect visibility and resolution

The project converted several initially hidden problems into explicit tests, review findings or debt entries:

| Issue | Detection | Recorded response / current status |
| :--- | :--- | :--- |
| FR-02 test asserted a write by the router | Red test and call-path review | Test now drives the bear node that writes the fields |
| First-round convergence expectation | Simulation | Correct expected value is 2; negative path is also tested |
| Original INV-03 rule was unsatisfiable | Requirement review | Replaced by per-class and per-semantics freshness limits; guard wired in PR #40 |
| Nine vendored Ruff errors | Static-analysis gate | Fixed separately in PR #17; DEBT-01 resolved |
| 37 Ruff errors outside `src/` | Wider lint run | Recorded as DEBT-02; outside the current CI lint scope |
| Line-ending churn across about 90 files | Diff and working-tree review | Targeted staging and `.gitattributes` used to avoid unrelated changes |
| 141-row market returns | Evidence audit | Excluded from the valid comparison, retained as records, and replaced with same-protocol supplements |

The pattern is not that defects disappeared; rather, important defects became observable and acquired an explicit disposition. DEBT-02 remains open and should not be described as resolved.

### 8.3 Co-evolving artifacts and review

The team treated requirements, architecture, tests, status records and evidence as a connected set. For example, the COST-01 baseline change was reflected in `requirements.yaml`, `status.md`, the evidence package and comparison rules. The FR-02 state-contract clarification was reflected in the architecture documents and tests. The INV-03 revision was reflected in the requirement registry, invariant register, trace matrix, provenance tests and guard tests. This reduced the risk that one artifact would describe a state different from the code or its verification.

Small topic branches and pull requests provided reviewable change units, and overlapping edits to `requirements.yaml` were deliberately sequenced. However, branch protection was not enabled, so review discipline was partly procedural rather than technically enforced. Section 6.3 records this limitation; it should not be represented as an automated merge control.

## 9. How the team optimised the process

### 9.1 The cost result

The measured Before/After comparison is the strongest quantitative result:

| Metric | Before (20/20/5) | After (8/8/3) | Change |
| :--- | ---: | ---: | ---: |
| Valid runs | 10 | 10 | — |
| Mean total tokens | 160315.8 | 147754.2 | -7.84% |
| Median total tokens | 159615 | 148087 | -7.22% |
| Min / max | 145545 / 174399 | 132330 / 160591 | — |
| Coefficient of variation | 6.4% | 5.9% | — |
| Input tokens | 136602.4 | 124466.1 | -8.9% |
| Output tokens | 23713.4 | 23288.1 | -1.8% |

```mermaid
xychart-beta
    title "COST-01 mean and median total tokens (10 valid runs)"
    x-axis [Before, After]
    y-axis "total tokens" 0 --> 180000
    bar [160315.8, 147754.2]
    bar [159615, 148087]
```

The comparison is controlled: both sides share the ticker, date, model, temperature, analysts and round counts, and each carries five 252-row and five 264-row request ranges, so row count is not confounded. The two failed After runs are listed separately and not summed into the valid batch. The drop is input-side, consistent with fewer global news queries returning fewer articles.

### 9.2 The optimisation levers

1. **Bound cost where it is created; structure the debate; compact context under a budget.** ADR 001, FR-01/FR-02 and ADR 002 act on the quantities the measurements showed to move.
2. **Verify offline first, make requirements executable, keep the baseline frozen, and record rather than rewrite.** The offline suite and schema gate give fast CI feedback; excluded runs, superseded baselines and open debt stay visible.

### 9.3 What did not work

- Lowering `max_tool_rounds` alone did not bind, because observed rounds were already 3-5; the fix was a new measurement, not a new number.
- Auto-fixing the vendored source made the gate green but broke the baseline invariant, so the team reverted it.
- Claiming "must pass before merge" without branch protection was false; the optimisation was process honesty, not code.

## 10. Individual reflections

### 10.1 A — Zhang Tianhao
I joined the project as the integration lead, which in practice meant owning the control plane rather than writing product code. My job was to keep the repository trustworthy: I vendored TradingAgents at a pinned commit, restructured it into `src/` and `test/`, wrote `AGENTS.md`, `Prompt.md` and the `.opencode` / `.agent` rule files, reviewed and merged every pull request, and produced the governance records that make the process checkable.

The hardest part was not the code; it was learning to verify the agent instead of trusting it. Early on I approved a plan that computed the repository root with `parents[3]`; reading it against `test_layering.py` showed the correct depth was `parents[2]`. That cost ten minutes and taught me the pattern I used for the rest of the project: an agent's report is a hypothesis, and the repository is the evidence. Later reviews followed the same rule. When a teammate's CI pull request also reformatted five source files to make ruff green, I compared the diff ignoring whitespace: about twenty real lines hid inside seventeen hundred lines of line-ending churn. We split the lint fixes into C's own pull request and kept the boundary that only the owner changes a module. When a merge failed because the pull request was still a draft, I changed the check from `state`/`mergeable` to `state`/`isDraft`/`mergeable`, because one missing field means no check at all.

Two failures were mine. I never enabled branch protection: the repository is private and the free account does not allow it, so "only the maintainer merges" stayed a social rule, and a teammate merged twice without review. I also let the report and the transcripts sit until the last days, which forced rushed work at the end. If I ran the project again I would enable protection or make the repository public on day one, require a short self-check comment in every pull request (branch, file count, zero deletions, conflict-marker count), and put the five transcripts on the sprint board as deliverables rather than as documentation.

What I take away is that agentic engineering is mostly review engineering. The agent wrote most of the text and code, but the decisions that kept the project coherent were human: refusing to merge unbuilt claims, keeping requirements frozen, closing branches after merge, and recording what oversight caught. That record is what I would defend in an interview.

### 10.2 B — YUAN Wuyang
I owned requirements and architecture, which here meant two jobs that pull against each other: fixing the ten requirement ids so the team could build against them, and reviewing the architecture decisions that kept changing what those ids meant.

The first job was translation. The team meeting produced three sentences — make it cheaper, make the debate structured, put a deterministic boundary before the decision leaves — and the agent's first attempt turned them into seventeen requirements with no traceability. I sent it back. The version we froze has ten ids, each with a metric, a threshold and a verification procedure, under the rule that an id is never renumbered, only amended with a recorded reason. That rule earned its keep: COST-01's baseline moved three times (2026-09-01 to 11-18 to 11-19) and INV-03 was revised twice, and each change stayed visible in the file instead of being silently overwritten.

The second job was harder because it meant reviewing my own work. INV-03 as I first wrote it required REVIEW whenever any key input's as-of date differed from the trade date. It read as strict. It was unsatisfiable: a Monday run reads Friday's close and a quarterly filing is months old by construction, so every run would have resolved to REVIEW and the only way to satisfy the invariant was to never emit a decision. I found that by walking a Monday case through my own text, not by running anything.

The rewrite then failed in the opposite direction. I configured three classes — market_close 4, fundamentals 120, macro_latest 45 — while the statement excluded window-based fetches. The FRED tool takes an end date plus a look-back span, a window by the same test as news. The requirement therefore contradicted its own configuration, and its verification clause demanded a fixture for a class no analyst produced. C flagged it; I confirmed it and removed the limit (#22). Two of my own errors, both caught by reading the text against the code rather than trusting either.

Most of my review work looked like that. C's ADR proposal arrived with the right decisions and two gaps: no rule for a class the guard cannot judge, and nothing about an input that was read but whose time is untrusted or absent. I asked for the first, and when I landed the ADR in `docs/architecture/adr/` I wrote the second in as an evaluation order — `available`, then `time_reliable`, then the comparison, then the limit — because a guard reading only the statement would have let `as_of = null` through, and the fit criterion counts only decisions where the check passed.

The failure I would fix is one of judgement, not code. I accused a teammate of editing files outside their ownership on the strength of a commit author name I had guessed at. The author was C, not D, and the edits were hers to make. I retracted it within the hour, but the lesson stands: an identity is evidence too, and I had not checked it.

### 10.3 C — LI Runyao
My work focused on cost controls, token metering, structured research debate and input provenance. At first, I expected tighter configuration to reduce costs noticeably. The experiments showed me how much depended on the actual execution path. This changed how I approached implementation and evaluation.

The cost comparison took the most effort. Early results did not always support our expectations, so I asked OpenCode to trace token consumption, tool responses and data availability, then assessed which results held up. I rejected a proposal to return only the latest 60 market rows because it would change the historical range explicitly requested by the model. I also required missing usage to be recorded separately from genuine zero consumption. I gradually understood that a cheaper run only counts if it still measures the intended behaviour. The selected samples showed reductions of 7.84% in mean total tokens and 7.22% in the median, but checking sample selection and measurement conditions took considerable work.

Working with OpenCode made me take responsibility for reviewing its output. I had to explain boundaries, inspect reported changes and ask for evidence. When card definitions appeared in a teammate's module, I paused the work and approved moving them into the research module's own schema. Later provenance reviews found invalid calendar dates, unavailable responses marked as available, and checks that ran the subgraph without covering the parent graph. I required negative cases and graph-level verification before accepting the results.

The provenance work helped me appreciate the importance of interfaces. A recent request date can still return old data. I helped carry actual snapshot dates and financial statement periods through AgentState while preserving unknown dates and distinct reporting periods. Coordinating the consumer contract with D, the ADR with B and formal tests with E showed me that completing my code was one part of making the feature usable by the team.

If I started again, I would agree on acceptance examples, recorded fields and delivery size earlier. My first transcript submission was too large and needed a lightweight replacement. Some reviews were also split into too many small rounds. I would group related corrections, maintain a clearer evidence checklist and prepare handoff material alongside the implementation.

### 10.4 D — HUNAG Pengcheng
My work focused on implementing the deterministic safety guard, covering INV-01, INV-02 and INV-03. The central design principle was that safety checks should be performed through deterministic program logic rather than additional LLM calls. I implemented a fail-closed approach, ensuring that missing, invalid or unprocessable inputs would not be silently treated as valid. Different input categories required different validation rules, so I designed separate checking logic according to their respective semantics and requirements. I also introduced a unified audit envelope to make validation results consistent, structured and traceable across the three guards.

One of the most important lessons came from working with OpenCode. Although it was useful for exploring implementation options and generating code, it did not always have sufficient business context to understand why a particular design decision mattered. In some cases, it proposed unnecessarily complicated solutions or developed incomplete and even incorrect ideas based on assumptions in my prompts or earlier conversations. This showed me that an AI agent's apparent familiarity with a project does not necessarily mean it understands the underlying requirements. Human intervention was essential: I had to repeatedly examine its assumptions, reconsider proposed solutions against the actual business logic, and correct its direction before implementation proceeded. I also learned that accepting a technically plausible implementation is not enough if it does not preserve the intended semantics of the system.

If I were to approach the work again, I would improve three aspects. First, I would communicate with teammates earlier to clarify detailed requirements and establish shared agreement, particularly with the owners of upstream components whose outputs were consumed by the deterministic guards. Second, I would spend more time understanding the exact semantics and possible values of different data fields, as well as tracing the critical execution paths, before designing validation rules. Third, before introducing additional safeguards or validation mechanisms, I would first investigate the existing mechanisms to avoid unnecessary duplication or conflicting checks.

Overall, this experience taught me that deterministic safety engineering requires more than writing strict validation code. It depends on understanding the system's actual behaviour, maintaining consistent interfaces between components, and applying human judgement when AI-generated proposals do not adequately reflect the project's requirements.

### 10.5 E — YANG Nuowen
My workstream covered verification, CI, technical debt, transcripts and the final report. One important lesson I learned was that a passing test does not necessarily prove as much as I first thought. My first FR-02 test called the debate router and expected it to write `termination_reason`, but it kept failing even after the field had been added. I eventually understood that the router only makes decisions, while the bear node closes the round and writes the relevant fields. Changing the test to drive `create_bear_researcher` fixed the issue without weakening the assertion. I faced a similar problem with `convergence_rounds`: I initially wanted it to be 1, but the simulation showed that convergence was impossible in the first round by design, so the correct value was 2. These experiences taught me to understand what the code actually does before deciding what a test should assert.

Another lesson was the importance of keeping CI honest. The static gate found nine pre-existing style errors in vendored code. Rather than silently fixing or ignoring them, we kept the baseline unchanged, moved the lint fixes into a separately reviewed change (#17), and recorded the issue as DEBT-01. I also learned that a clean `git status` does not always mean everything is fine: `ruff --fix` unexpectedly changed line endings in around ninety files. We addressed this through targeted staging and `.gitattributes`. Later, while reviewing C's INV-03 provenance tests (#23) and D's guard (#34), I found that the market threshold was 3 instead of the required 4, while `period_end` used 180 while the requirement still had a single `fundamentals` 120. I required the numbers to be aligned; B then added the `freshness_limits_by_semantics` override (#38) so `filing_date` stays 120 and `period_end` is 180. This showed me that passing tests alone cannot guarantee that the implementation matches the requirements.

I also learned that verification must cover the whole chain, from producer to consumer and finally to runtime. The provenance tests checked that analyst nodes produced real as-of dates, while the guard tests checked that missing, untrusted, stale and unconfigured inputs were rejected. At that point the guard was merged but not connected to `graph/setup.py`, so FR-05, INV-01 and INV-03 were not yet effective in the actual system. I flagged the gap; C later wired the guard as the last graph node. I now distinguish "implemented" from "effective", and I do not treat passing tests as proof that the work is finished in the system.

Looking back, my biggest weakness was process discipline under time pressure. I sometimes treated passing tests as completed work and allowed inaccurate claims into `status.md`, which the lead later corrected. For example, I wrote that tests must pass before merging, even though branch protection was not enabled. I also left the transcripts and final report until quite late. If I did the project again, I would identify the requirements and verification layer before writing tests, resolve the vendored-code and lint conflicts earlier, and maintain the transcripts and report from the first merge. Overall, this project changed how I view agentic engineering. AI agents can produce code and tests quickly, but humans still need to check the assumptions, verify the integration and decide whether the evidence is sufficient. To me, agentic engineering is not just about generating code, but also about knowing how to review and verify it.


## 11. Limitations and next steps

The safety path is now implemented: the guard landed in #34 and is wired as the last graph node in #40, so FR-05 and INV-01/02/03 are connected at runtime. The remaining limitations are enforcement and evidence completeness:

- Branch protection is not enabled; CI runs but does not block a merge.
- D7 has no automated test-approval or semantic-evaluation gate.
- CI runs `ruff check src/` only; DEBT-02 (37 findings outside `src/`) remains open.
- `ai-use-log.yaml` still needs B/D/E entries; D and E transcripts are still missing.
- Open measurement questions remain in `docs/status.md`.

Next steps, in order of risk: enable branch protection or an equivalent merge policy; add a test-approval step; define a small semantic-evaluation set; stage static analysis beyond `src/`; complete the AI-use log and transcripts; resolve the measurement questions through controlled runs. These are proposals, not completed features.

## Appendix A — Evidence index

| Evidence | Location |
| :--- | :--- |
| Requirements/schema | `docs/req/` |
| Status/measurements | `docs/status.md` |
| Architecture | `architecture-blueprint.md`, `docs/architecture/adr/` |
| Verification tests | `test/offline/` (including `test_inv03_provenance.py`) |
| COST-01 evidence | `docs/evidence/cost01-2026-11-19/` |
| Debt | `debt-register.md` (root, #43) |
| CI | `.github/workflows/ci.yml` |
| Transcripts | `transcripts/` |
