# INV-03 provenance — interface handoff (for D, and E/B)

## Field structure (AgentState.input_provenance: list[InputProvenance])
Each entry (all keys required; malformed raises):
```
analyst:str        # "market" | "fundamentals" (future: news/social)
tool:str           # tool name, e.g. get_verified_market_snapshot
call_id:str        # LangGraph tool_call_id
input_class:str    # INV-03 class: "market_close" | "fundamentals" (macro_latest not produced)
period_id:str      # period date for statements; "" when not period-scoped
as_of:str|null     # real data cutoff ISO; null when unknowable (never backfilled)
precision:str      # "date" | "datetime" | "unknown"
semantics:str      # "latest_trading_row" | "period_end" | "unknown" (future: filing_date, market_implied_probability)
evidence:str       # normalized source fragment/tag
available:bool     # data actually returned & entered analyst context
time_reliable:bool # time source reliable (NOT a freshness verdict)
missing_reason:str # "" | tool_error | vendor_unavailable | no_data_available | no_vintage | no_reliable_date | conflict_kept_all
```

## Example JSON entries
```json
{"analyst":"market","tool":"get_verified_market_snapshot","call_id":"s1",
 "input_class":"market_close","period_id":"","as_of":"2026-11-18","precision":"date",
 "semantics":"latest_trading_row","evidence":"Latest trading row used: 2026-11-18",
 "available":true,"time_reliable":true,"missing_reason":""}

{"analyst":"fundamentals","tool":"get_balance_sheet","call_id":"b1",
 "input_class":"fundamentals","period_id":"2026-09-30","as_of":"2026-09-30","precision":"date",
 "semantics":"period_end","evidence":"get_balance_sheet: period 2026-09-30",
 "available":true,"time_reliable":true,"missing_reason":""}

{"analyst":"fundamentals","tool":"get_fundamentals","call_id":"f1",
 "input_class":"fundamentals","period_id":"","as_of":null,"precision":"unknown",
 "semantics":"unknown","evidence":"Company Fundamentals (profile, no filing date in output)",
 "available":true,"time_reliable":false,"missing_reason":"no_vintage"}
```

## Tool → class / semantics map
| tool | window/PIT | class | as_of source | phase |
|---|---|---|---|---|
| get_verified_market_snapshot | PIT | market_close | Latest trading row used (validated date) | done |
| get_fundamentals (profile) | PIT | fundamentals | none → null/no_vintage | done |
| get_balance_sheet/cashflow/income_statement | PIT | fundamentals | period_end (per period; yfinance CSV empty/Date header or Date column, SEC EDGAR multi-span, Alpha Vantage annual/quarterlyReports.fiscalDateEnding) | done |
| get_insider_transactions | not a key input (D) | — | kept as a tool; no provenance | out of scope |
| get_prediction_markets | not a key input (D) | — | kept as a tool; no provenance | out of scope |
| get_news / get_global_news | window | — | n/a | out of scope |
| get_macro_indicators (FRED) | window (range + realtime) | — | n/a | out of scope |
| get_stock_data / get_indicators | window | — | n/a | out of scope |
| sentiment prefetch (news/StockTwits/Reddit) | window | — | n/a | out of scope |

## Unknown / conflict handling
- No reliable time → `as_of=null, precision="unknown", time_reliable=false` with a
  `missing_reason`; NEVER backfilled with trade_date/now/request/grab time.
- Unavailable (error/DATA_UNAVAILABLE/NO_DATA_AVAILABLE) → `available=false`, never usable.
- Multi-period → one entry per period (no "latest hides history").
- Conflicts (same identity, differing facts) → keep all N versions, all
  `time_reliable=false`; `conflict_kept_all` marker is never cleared and always
  forces unreliable.

## Consumer contract (fail-closed) — D's guard
This section states what the deterministic guard must do when it reads
`input_provenance`; it is **not** implemented by C's provenance code (C only
records):
- If an input's `input_class` is **not a key in `freshness_limits`**, the guard must
  resolve the run to **REVIEW** (fail closed).
- The guard must **not** use a default threshold for an unconfigured class and must
  **not** raise `KeyError` by indexing the limits mapping directly — a missing class
  is a REVIEW outcome, not a crash.

## Document responsibility
- This document owns the **field definitions, JSON samples and tool→class mapping**
  (interface detail).
- The **decision, rationale and trade-offs** are recorded in the ADR
  [003-inv03-input-provenance.md](../architecture/adr/003-inv03-input-provenance.md)
  (Accepted).
- Interface-only changes update this document; the ADR is revised only when the
  decision changes.

## Open items for D/B
1. **get_prediction_markets**: D decided this is **not a key input** for INV-03; the
   tool keeps its normal behaviour and produces no provenance entry (not treated as
   window). No C action pending.
2. **get_insider_transactions**: D decided this is **not a key input**; the tool
   keeps its normal behaviour and produces no provenance entry. No C action pending.
3. **fundamentals freshness basis**: C records `period_end` (real filing date not in
   the visible text). If D wants filing-date freshness, dataflows must expose it
   (frozen → separate approved change).
4. **macro/FRED**: `get_macro_data` is a trailing `start..as_of` window with a
   realtime vintage pin — window-based, out of INV-03. The current
   `freshness_limits` are `market_close` and `fundamentals` (`macro_latest` was
   removed in PR #22). C produces no `macro_latest` provenance.

## Note
The formal provenance test is in the offline suite at
[`test/offline/test_inv03_provenance.py`](../../test/offline/test_inv03_provenance.py).
It validates provenance recording, the reducer and subgraph→parent propagation; a
passing run is **not** evidence that the guard's REVIEW behaviour (D) or INV-03 as
a whole is accepted.


## Withheld / unavailable notice handling (date_window)
Vendor withheld notices ("… is/are withheld for this date", `DATA_UNAVAILABLE`,
`NO_DATA_AVAILABLE`, or `ToolMessage.status=error`) are recorded as
`available=false` with a specific `missing_reason`
(`withheld_point_in_time` / `vendor_unavailable` / `no_data_available` / `tool_error`)
and `as_of=null`. The request date inside a notice is **never** used as the data time.
This is kept distinct from "success but no time" (`available=true`,
`missing_reason="no_vintage"`).

## Period identity
`period_id` keeps the full period label so distinct spans/periods of one end date do
not merge: EDGAR `2026-09-30`, `2026-09-30 (6 months)`, `2026-09-30 (9 months)` are
three entries (each `period_end=2026-09-30`); distinct invalid dates keep their raw
label with `as_of=null`. Only exact repeated labels collapse.

## Publication status (PR #21)
All INV-03 C-side code and this interface doc are included in PR #21
(`feat/inv03-provenance`):
- `src/tradingagents/agents/state.py` — `InputProvenance` + reducer + `AgentState.input_provenance`
- `src/tradingagents/graph/propagation.py` — per-run init
- `src/tradingagents/graph/setup.py` — subgraph output_schema carries provenance
- `src/tradingagents/agents/analysts/market_analyst.py` — snapshot/market_close
- `src/tradingagents/agents/analysts/fundamentals_analyst.py` — profile + balance/cashflow/income (yfinance CSV / SEC EDGAR / Alpha Vantage), withheld handling, per-period retention
- `docs/report/INV03-INPUT-PROVENANCE.md` — this interface handoff (for D)

Review materials (now landed on main):
- [E] formal test — [`test/offline/test_inv03_provenance.py`](../../test/offline/test_inv03_provenance.py),
  in the offline suite (PR #23).
- [B] ADR — [`docs/architecture/adr/003-inv03-input-provenance.md`](../architecture/adr/003-inv03-input-provenance.md),
  Accepted (PR via B's landing; blueprint linking is B's step).
