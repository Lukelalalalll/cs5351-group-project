# C's cross-review of B's architecture and requirements material

| Item | Content |
|---|---|
| Reviewer | LI Runyao / 60671980, C |
| Review date | 2026-11-21, Asia/Shanghai |
| Review target | B's merged PR #5 documents, and the personal transcript |
| Snapshot | b88ac95021c65022bf6536108ea055c98292113e |

The review covers the merged blueprint, the two ADRs, B's personal transcript and the related implementation code.

## Main review comments

| No. | Basis checked | Observation and suggestion |
|---|---|---|
| C-R01 | [Blueprint FR-02](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/architecture-blueprint.md#L53); [routing](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/src/tradingagents/graph/conditional_logic.py#L26) | The blueprint says routing reads only count; in fact it reads converged first to decide early termination, then checks the count cap. Suggest completing that read contract, so a future count-only implementation does not miss convergence. |
| C-R02 | [ADR 001 correlation](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L25); [this recomputation source](C-REVIEW-SOURCE-INDEX.json) | The Context attributes r(input,total)=0.9995 to the 11-18 ten samples; recomputing on the existing ten Before with the same mean=163633.2 gives 0.9980636644, not 0.9995. Suggest checking that value's batch attribution and computation source. The recomputation index provides the ten records' input/total and source SHA. |
| C-R03 | [ADR 001 Addendum](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L114); [historical recomputation records](C-REVIEW-SOURCE-INDEX.json) | Attributing the article count of the old 11-18 batch to that day's news being unavailable conflates the originally completed measurement with the later optimized version's re-measurement failure. The existing ten old Before all have data_fetch.complete=true, non-empty ticker/news, market_rows=252. Suggest describing the measurement completed at the time and the later re-measurement's fetch failure separately, and clarifying which run batch each conclusion corresponds to. |
| C-R04 | [ADR 001 Evidence](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L97); [ADR 002 Evidence](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/002-context-layers-compaction-and-reinjection.md#L144); [stored statistics](../evidence/cost01-2026-11-19/review/summary_revised.json) | The 11-19 160315.8→147754.2, 124466.1/147754.2 were stored with PR #8 and should not all continue to be marked local/not in repo. Suggest linking the 11-19 results to the repository evidence directory and separately noting the source of the old correlation. |
| C-R05 | [ADR 001 alternatives](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L83); [analyst subgraph](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/src/tradingagents/graph/setup.py#L53) | max_tool_rounds limits the analyst's tool rounds; lowering it forces the analyst to write its report earlier, it does not directly truncate the research debate. Suggest fixing "would truncate the debate" and keeping the conceptual boundary between the analyst tool loop and the research debate loop. |

## Designs that can be kept after checking

- ADR 001 and ADR 002 are both marked Proposed, consistent with the design status of the tool-call budget and the compactor.
- The blueprint writes InvestDebateState.debate_rounds as a list, consistent with state.py; the same-named count in the run summary is an integer, and the two must not be mixed.
- The convergence signature is actually a normalized set of (stance, claim), not merely whether Bullish/Bearish are the same; suggest the blueprint expand the specific meaning of the signature.
- ADR 002 uses an injectable estimate function, per-tool-type summaries, and keeps the ToolMessage body, tool_call_id and position; these are design constraints that can be checked offline.
- COST-01's 11-19 comparison and the 11-18 active baseline registered in the reviewed version are listed separately.

## Review conclusion

Suggest updating the documents' state-read, data-source and loop-boundary descriptions per C-R01 to C-R05.
The cross-annotations on the corresponding B transcript are in [C-CROSS-ANNOTATIONS-B.md](C-CROSS-ANNOTATIONS-B.md),
and the reviewed version and recomputation basis are in [C-REVIEW-SOURCE-INDEX.json](C-REVIEW-SOURCE-INDEX.json).

## 2026-11-22 follow-up review

This review checked PR #11 `456e1ac`, PR #12 `32d4db8` and PR #13 `7af7f50`; all three were pending merge.

- **C-R01 / C-R05**: PR #12 has added the `converged`, `current_response` and zero-round-direct-to-RM routing description, and distinguishes the analyst tool loop from the research debate. ADR 001 Alternatives still has the old "truncate the debate" sentence, which needs deleting. The blueprint's "RM falls back to max_rounds for all illegal reasons" description is inconsistent with the current RM abnormal-state branch and needs syncing with the implementation fix.
- **C-R02 / C-R04**: recomputing on the ten Before included in 11-19 gives `r(input_tokens,total_tokens)=0.9873830660`, consistent with PR #12's 0.9874. In ADR 002 this correlation belongs to Before, while 124466.1 / 147754.2 belong to After; the batches should be labeled separately. The Evidence sections of both ADRs still have the old "not in repo" passages coexisting with the new repository-evidence entries, which need cleaning.
- **C-R03**: it should be made clear that the 11-18 Before already completed and the later optimized version's re-measurement's news fetch failed; ADR 001 Addendum still has the old causal sentence. The seven-day window solves the problem of the model requesting a too-early window; it does not guarantee that the live service will not time out or SSL-fail again.
- **C-B04 / C-B06**: PR #12 has added a version pointer from the historical requirement numbers to the frozen requirements; Annotation 08 in the current commit still keeps the "rejected the previous version" statement and does not yet reflect the narrowing to "instruction and result" described in B's reply this time.
- **PR #11**: the ten included run_ids and statistics match the revised evidence. The two 141-row records' exclusion basis should be "request range and completeness not independently confirmed, excluded and supplemented per the review opinion", not "confirmed 252 rows were requested but only 141 returned"; the originals' `valid` was not overwritten. The cross-UTC-day fact of the supplement is in the evidence package description.
- **PR #13**: setting a freshness limit per input class differs from C's date-window handling responsibility; the seven-day ticker news adapter is only this experiment's protocol, not the application's default freshness rule. Suggest B/D/E clarify the calculation of age relative to `trade_date` and the calendar-day unit, how missing or invalid dates are handled, the rejection path for future dates, and add boundary verification where age equals the limit. This PR changes requirements and does not yet constitute evidence that the safety module implementation or graph wiring is complete.

The above is a document and interface review; the original review snapshot and recomputation sources are unchanged.

## 2026-11-23 follow-up review

- **Baseline migration**: PR #11 is merged into main `0f0a2eeb7d7bb3b6df04be6e5f929e7a533de141`. The COST-01 active baseline is NVDA / 2026-11-19, mean 160315.8, median 159615; 11-18 and 09-01 are kept as superseded history. The C report and evidence index are synced to the effective state; the experiment statistics and the selection list are unchanged.
- **PR #12**: reviewed the current head `ad323ae660ecff5f1f6fbcb69f3e7f2a9f2cf9bc`. The old Alternatives sentence, the old Evidence passages of the two ADRs and the old Addendum causal sentence pointed out last round have been removed; ADR 002 now states Before's correlation and After's input/total mean separately. This PR is still unmerged.
- **C-B06**: reading B's transcript at `32d4db8` and at the current head above separately, the file blob is `ae942374e99c10e85f20d08ec4b4f98ff1e641ac` for both. Annotation 08 still contains the narrative of the previous version being rejected, and the paragraph B described as "What the record shows, and what it does not" was not found; please have B provide the commit or permalink containing that change before confirming closure.
- **141-row exclusion description**: the merged COST-01 note still says "the other ten all returned 252 rows" and on that basis asserts the two 141-row runs were incomplete fetches. Comparing the ten included Before run_ids in `summary_revised.json` against `MARKET-EVIDENCE.csv`, it is actually five 252-row and five 264-row. The same analysis date and config cannot prove the model requested the same range; these two records did not save the request range, so the exclusion reason should stay "request range and completeness cannot be independently confirmed, excluded and supplemented per the review opinion". The sample selection and statistics do not need to change; please have B revise the requirement note later.
- **Follow-up responsibilities**: the Schema definition of `baseline_supplements` is followed up by E; the requirement adjustment and merge order of PR #13 are coordinated by B. C this round only synced documents and will later cooperate with graph wiring per the clarified safety-module interface.

## 2026-11-23 review closure and CI-fix review

- **C-B06 confirmed**: B, in [commit 579d044](https://github.com/Lukelalalalll/cs5351-group-project/commit/579d04480356835f49d5d6b6b92c329f3c66959b), added "What the record shows, and what it does not" to Annotation 08, clarifying that the saved record is not enough to prove the before/after comparison described, narrowing it to the presented requirement and the final file result. This addition was merged with PR #12; the earlier "paragraph not found" locator problem is closed.
- **141-row description confirmed**: [PR #16](https://github.com/Lukelalalalll/cs5351-group-project/pull/16) is merged. Its five semantic changes are all explanatory text, clarifying that without the request range neither the request nor the return completeness can be independently judged; the same day and same config cannot prove the requests are the same. The included samples, run_ids, baseline statistics and raw records are unchanged, and this review comment is closed.
- **Requirement and Schema status**: checked against main `d1dba4f201b4ee43f883233e2fbbce5279904571`, PR #13 and #15 are both merged; INV-03 checks point-in-time inputs per class limit, and the experiment's seven-day ticker news window is not equal to the application's default freshness rule. The Schema and CI config are in the repo; this does not constitute evidence that the safety module or C's graph wiring is already implemented.
- **Ruff independent fix**: [PR #17](https://github.com/Lukelalalalll/cs5351-group-project/pull/17), commit `32e02b00e0c048264bac7c3178d6b6bafef00c22`, only import, annotation and blank-line cleanup of five source files, fixing I001×2, UP035×3, UP037×3, F401×1. Ruff 0.17.6 passes across `src/`; that fix version's local offline test is 1487 passed, 1 skipped, 0 failed.
- **Verification and merge status**: in PR #17's [GitHub CI](https://github.com/Lukelalalalll/cs5351-group-project/actions/runs/45141022084), the Schema Gate, Offline Test Gate and Static Analysis Gate all pass. At this review #17 was not yet merged, so its result must not be written as main fully passing; after the maintainer merges, the responsible owner syncs the technical debt and project status.
