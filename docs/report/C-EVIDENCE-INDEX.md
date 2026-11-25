# C delivery evidence index

This index takes the experiment evidence package `docs/evidence/cost01-2026-11-19/` already merged into main as the authoritative basis, and uses only
repository-relative paths throughout. The core code was merged into main via **PR #7**; the experiment evidence was merged into main via **PR #8**
(merge commit `b88ac95`).

## Cost and samples (evidence package in main)

- [Experiment evidence description](../evidence/cost01-2026-11-19/README.md) — protocol, sample selection, statistics, recomputation method and limitations
- [Revised statistics](../evidence/cost01-2026-11-19/review/summary_revised.json) — Before/After n/sum/mean/median/min/max
- [Twenty-four-sample selection list](../evidence/cost01-2026-11-19/review/SAMPLE-LIST-REVISED.csv)
- [Per-sample market evidence](../evidence/cost01-2026-11-19/review/MARKET-EVIDENCE.csv)
- [Revised review note](../evidence/cost01-2026-11-19/review/CANDIDATE-REVIEW-REVISED.md)
- [Record locations and per-record SHA](../evidence/cost01-2026-11-19/index/record-locations.json)
- Raw run records: `docs/evidence/cost01-2026-11-19/records/before/` (12: 10 included + 2 excluded)
  and `docs/evidence/cost01-2026-11-19/records/after/` (12: 10 valid + 2 failed).
- [Evidence-package verification manifest](../evidence/cost01-2026-11-19/SHA256SUMS.txt)

Ten Before and ten After support 160315.8 / 159615 and 147754.2 / 148087 respectively; the two excluded Before and the two
failed After keep their locations, without overwriting the original `valid` field. Selection is from SAMPLE-LIST-REVISED.csv, not by token level.

## Supplement and protocol (evidence package in main)

- [Supplement execution and limitations description](../evidence/cost01-2026-11-19/supplement/SUPPLEMENT-README.md)
- [Supplement market evidence list](../evidence/cost01-2026-11-19/supplement/market_evidence/) — the request/response manifests and originals of the two Before supplement samples
- [Shared seven-day ticker news window adapter](../evidence/cost01-2026-11-19/protocol/d4_news_window_adapter.py) (archived, not wired into the application, not a production default)
- [Original batch experiment driver](../evidence/cost01-2026-11-19/protocol/d4_run.py)
- [Supplement driver](../evidence/cost01-2026-11-19/protocol/d4_before_supplement_run.py)
- [Side-channel market evidence](../evidence/cost01-2026-11-19/protocol/d4_market_evidence.py)

## Implementation and offline verification (code in main)

The code entries are the actual paths and line numbers on main (verified against `b88ac95`):

- [8/8/3 config](../../src/tradingagents/default_config.py#L137)
- [Per-call and per-agent metering](../../src/cli/stats_handler.py#L90)
- [Debate termination-state declarations](../../src/tradingagents/agents/state.py#L28)
- [Termination-state initialization](../../src/tradingagents/graph/propagation.py#L50)
- [Bear termination decision](../../src/tradingagents/agents/researchers/bear_researcher.py#L131)
- [RM assembling the debate record](../../src/tradingagents/agents/managers/research_manager.py#L265)
- [Ticker news search supplement (fetch-pool / search supplement)](../../src/tradingagents/dataflows/vendors/yahoo/news.py#L149)
- C core integration PR: <https://github.com/Lukelalalalll/cs5351-group-project/pull/7> (merged)
- C experiment evidence PR: <https://github.com/Lukelalalalll/cs5351-group-project/pull/8> (merged)
- Old 11-18 baseline PR: <https://github.com/Lukelalalalll/cs5351-group-project/pull/6> (historical baseline, must not be mixed with this batch's 11-19)

Offline verification is **local** `pytest test/offline` (1462 passed, 1 skipped, 0 failed; the skip is the optional
`langchain_aws`). The corresponding integrated version is `b3157c8`.

## Baseline registration and comparison measurement

- As checked on 2026-11-23 against main `0f0a2ee`, `requirements.yaml` registers the COST-01 active baseline as NVDA / 2026-11-19, mean 160315.8, median 159615.
- This NVDA / 2026-11-19 comparison uses the ten Before under the same protocol, mean 160315.8, median 159615.
- [Baseline migration PR #11](https://github.com/Lukelalalalll/cs5351-group-project/pull/11) is merged, at merge version `0f0a2eeb7d7bb3b6df04be6e5f929e7a533de141`; the market completeness criterion verifies row count against the request range.
- The 2026-11-18 and 2026-09-01 baselines are both kept as superseded history.

## Full debate evidence and cross-review

- [Full debate extraction of the ten After runs](../evidence/c-debate-2026-11-19/README.md)
- [Per-sample validation of cards and citations](../evidence/c-debate-2026-11-19/validation-summary.json)
- [Extraction sources and SHA](../evidence/c-debate-2026-11-19/source-index.json)
- [C's review of B's architecture and requirements material](../review/C-PEER-REVIEW-B.md)
- [C's cross-annotations on B's transcript](../review/C-CROSS-ANNOTATIONS-B.md)
- [Reviewed version and recomputation basis](../review/C-REVIEW-SOURCE-INDEX.json)

The debate extraction keeps the full cards and the RM adjudication text, and corresponds to the same ten After in the cost package. The cross-review date is 2026-11-21.

## Personal transcript

- [Personal transcript](../../transcripts/60671980-LI Runyao.md) — LI Runyao / 60671980, ten personal annotations, original instruction excerpts and agent-response excerpts.
- [Message-locator index](../../transcripts/evidence-index.json) — annotation-to-raw-message locator, session/message ID and SHA256.
- [Source list](../../transcripts/source-inventory.json) — session sources and whether each is included.
- [Transcript verification manifest (in-repo delivery files)](../../transcripts/SHA256SUMS.txt)
- [Archive verification manifest (out-of-repo originals)](../../transcripts/SHA256SUMS.archive.txt) — records the SHA256 of the out-of-repo `full/`, `sources/` originals.

The full original sessions (five `full/` transcripts and five `sources/` raw JSON files) are not in this repository; they are kept in the out-of-repo archive
`c-transcript-archive-20261123/`; the repo does not place relative links to them, to avoid dead entries.

## Evidence coverage

The debate files provide the cards, trace and RM adjudication fields from the full-state; the whole full-state is kept locally.
The historical-correlation recomputation index lists the per-sample input/total and the raw-record SHA; the old 11-18 raw records are still kept locally.
