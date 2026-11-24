# 003 — Record point-in-time input provenance for INV-03

- Status: Accepted — implemented on main (3c5dadd)
- Date: 2026-11-24
- Related: INV-03, `architecture-blueprint.md`, `docs/report/INV03-INPUT-PROVENANCE.md`
  (interface: fields, JSON samples, tool→class map)


## Context

INV-03 requires D's deterministic guard to judge per-input freshness at the
decision layer, reading provenance from `AgentState`. Two structural facts force a
`graph/setup.py` change:
- Each analyst is a private subgraph `StateGraph(AgentState, output_schema=output)`;
  only keys listed in `output` cross to the parent, so a provenance key written in
  a node is dropped unless added to `output_schema`.
- Analysts run in parallel; their provenance must not overwrite each other.

Vendor tools return formatted strings (not structured metadata), so the real data
cutoff must be extracted deterministically from the tool result text.

## Decision

1. `AgentState.input_provenance: Annotated[list[InputProvenance], reducer]`, all
   keys required (a malformed entry raises rather than being defaulted valid).
2. Add `input_provenance` to each analyst subgraph `output_schema` so it reaches the
   parent graph.
3. Reducer is a pure function: idempotent, commutative, associative, non-mutating,
   keeps every distinct fact version (N); derived fields joined conservatively
   (`time_reliable` AND; a `conflict_kept_all` marker always forces
   `time_reliable=False`); output sorted over all differing fields.
4. `create_initial_state` seeds a fresh empty list per run (cross-run isolation).
5. Phase records only inputs that actually reached the analyst:
   - `market_close` ← verified snapshot's real "Latest trading row used" date
     (validated calendar date; never the requested date).
   - `fundamentals` ← profile (no vintage → null); balance sheet / cashflow /
     income statement each keep one entry per real period (`semantics=period_end`).
     Parsed deterministically across the three real vendor shapes: yfinance CSV
     (`DataFrame.to_csv()` with empty / `Date` / `Unnamed: 0` first header, or a
     `Date` column), SEC EDGAR (`Period` rows, multi-span `<end> (N months)` kept
     distinct per `period_id`), and Alpha Vantage JSON (`annualReports` /
     `quarterlyReports[].fiscalDateEnding`). No filing date is exposed in the
     visible text; the "filed on or before X" bound is NOT a filing date.
   - Distinguish success / ToolMessage error / DATA_UNAVAILABLE / NO_DATA_AVAILABLE /
     **withheld_point_in_time** (a `date_window` withhold notice is a refusal, not
     data; its request date is never used) / no-reliable-date via `available` +
     `missing_reason`. Success-but-no-time is kept distinct from withheld.

### FAIL-CLOSED consumption contract (D's guard — not implemented by C)

This ADR fixes what the deterministic guard (D) must do when it consumes
`input_provenance`; **it is not a claim that C's provenance code already decides
REVIEW**:
- When an input's `input_class` is **not a key in `freshness_limits`**, the guard
  must resolve the run to **REVIEW** (fail closed).
- The guard must **not** substitute a default threshold for an unconfigured class,
  and must **not** raise `KeyError` from directly indexing the limits mapping — a
  missing class is a REVIEW outcome, not a crash.

### When a class is configured but the input's time is unusable

INV-03's statement compares an input's age against its class limit and fails closed when the
class has no limit. Two states fall between those: the input was read but its time cannot be
trusted, or was read with no time at all. Neither can be shown to be within its limit, so both
resolve to REVIEW — the fit criterion counts only decisions where the check passed, and a
comparison that cannot be made is not a pass.

The guard evaluates in this order and stops at the first row that applies:

| state | what the record says | outcome |
|---|---|---|
| not read | `available == false` | outside INV-03: no dated value entered the decision. A missing input is a separate concern (FR-05 / INV-01), not a freshness verdict. |
| read, time untrusted | `available == true`, `time_reliable == false` | REVIEW. The record itself does not trust the time, so neither can a comparison against the limit. This is the state the reducer produces for `conflict_kept_all`. |
| read, no time | `available == true`, `as_of is null` | REVIEW. `missing_reason` keeps the causes distinct — `withheld_point_in_time` (a `date_window` refusal), `no_vintage` (a successful fetch with no timestamp), `no_reliable_date` (a parse failure) — but all three fail closed. |
| read, time trusted | `available == true`, `time_reliable == true`, `as_of` present | compare `as_of` against the class limit: within → normal; older → REVIEW. |
| class has no limit | `input_class` absent from `freshness_limits` | REVIEW, as the section above states. |

The ordering matters. A guard that reached for `as_of` first would find `null` in three of these
states and would have to invent a rule for it, and the rule it invents is unlikely to be REVIEW.
Reading `available` and `time_reliable` first makes the fail-closed outcome the default rather
than a special case.

### Document responsibility

- This ADR records the **decision, rationale and trade-offs**.
- The concrete **field definitions, JSON samples and tool→class mapping** are
  maintained in `docs/report/INV03-INPUT-PROVENANCE.md`.
- If interface details change without changing the decision, only that interface
  document is updated; the ADR is revised only when the decision changes.

## Alternatives rejected

- Node-local variable / side channel: never reaches the guard; lost at the subgraph.
- Single scalar "latest as-of": collapses inputs/classes, hides older inputs.
- First-writer-wins append: order-dependent, loses conflicts, can pass an unreliable
  time.
- Infer provenance from analyst free text: non-deterministic; violates "from tool
  results, not self-report".

## Failure mode prevented

A fresh request returning stale underlying data would look fresh to the guard
without the real cutoff; parallel analysts could silently overwrite provenance. A
missing class would otherwise either crash the guard or silently use a default
threshold instead of failing closed to REVIEW.

## Consequences

- `setup.py` (safety-critical) needs this ADR + human approval every merge.
- Phase is additive and behaviour-neutral for report generation (no new LLM calls,
  no change to prompts / tool rounds / 8-8-3 / RM).
- prediction / insider and other classes remain follow-ups (see interface doc).

## Out of scope

The guard and thresholds (D); window-based inputs, including **macro/FRED**
(`get_macro_data` is a trailing `start..as_of` window with a realtime vintage pin —
window-based, out of INV-03 by the date-window clamp); prediction and insider
classes until D/B confirm their class, criticality and time semantics.

## Evidence

Files at `main` commit `3c5dadd5a9e1b9b706606f89161d3cbd0bfd1280` (fixed-commit
GitHub permalinks, so they survive a later `git mv` of this ADR):

- [`src/tradingagents/agents/state.py`](https://github.com/Lukelalalalll/cs5351-group-project/blob/3c5dadd5a9e1b9b706606f89161d3cbd0bfd1280/src/tradingagents/agents/state.py) — `InputProvenance` + reducer + `AgentState.input_provenance`
- [`src/tradingagents/agents/analysts/market_analyst.py`](https://github.com/Lukelalalalll/cs5351-group-project/blob/3c5dadd5a9e1b9b706606f89161d3cbd0bfd1280/src/tradingagents/agents/analysts/market_analyst.py) — snapshot → `market_close`
- [`src/tradingagents/agents/analysts/fundamentals_analyst.py`](https://github.com/Lukelalalalll/cs5351-group-project/blob/3c5dadd5a9e1b9b706606f89161d3cbd0bfd1280/src/tradingagents/agents/analysts/fundamentals_analyst.py) — profile + statements → `fundamentals`
- [`src/tradingagents/graph/setup.py`](https://github.com/Lukelalalalll/cs5351-group-project/blob/3c5dadd5a9e1b9b706606f89161d3cbd0bfd1280/src/tradingagents/graph/setup.py) — subgraph `output_schema` carries provenance
- [`docs/report/INV03-INPUT-PROVENANCE.md`](https://github.com/Lukelalalalll/cs5351-group-project/blob/3c5dadd5a9e1b9b706606f89161d3cbd0bfd1280/docs/report/INV03-INPUT-PROVENANCE.md) — interface (fields, JSON, tool→class map)
- [`docs/review/inv03/test_inv03_provenance.py`](https://github.com/Lukelalalalll/cs5351-group-project/blob/3c5dadd5a9e1b9b706606f89161d3cbd0bfd1280/docs/review/inv03/test_inv03_provenance.py) — **provenance test candidate** (not the guard's acceptance evidence; the guard and its REVIEW behaviour are D's, and formal test placement is E's)
