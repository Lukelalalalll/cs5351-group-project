# C section report chapter

This chapter records C's cost control, token metering and structured research debate implementation, and the live comparison on NVDA / 2026-11-19.
After the supplement revision, Before and After each include ten samples; After's total-token mean and median are lower by 7.84%
and 7.22% respectively. This comparison uses the 11-19 Before under the same protocol (mean 160315.8, median 159615).
[PR #11](https://github.com/Lukelalalalll/cs5351-group-project/pull/11) is merged, at merge version
`0f0a2eeb7d7bb3b6df04be6e5f929e7a533de141`. As of 2026-11-23, main's `requirements.yaml`
has registered the above 11-19 Before as the COST-01 active baseline; the 11-18 and 09-01 baselines are kept as
superseded history. The reduction is computed against the 11-19 baseline.

## Implementation and scope

C changed `max_tool_rounds`, `news_article_limit`, `global_news_queries` from 20/20/5 to
**8/8/3** (`src/tradingagents/default_config.py`), and provides per-call, per-agent and global token
metering (`src/cli/stats_handler.py`). Missing usage and real zero consumption are expressed separately: `usage_complete` is a boolean
(equivalent to `usage_state == "complete"`), and `usage_state` takes one of `complete / partial / unavailable /
no_calls` to describe how complete the global token totals are, so unknown consumption is not treated as a cost reduction.

The research debate is limited to Bull, Bear and the Research Manager: the **generation phase** uses Idea Cards to save
claim, evidence, stance, uncertainty and the Osborn rules; the **adjudication phase** has the Research Manager cite existing
cards to make a recommendation. State and logs record `termination_reason` (`converged` / `max_rounds`) and
`convergence_rounds` (null when it did not truly converge), as well as the structured `debate_record`
(declared in `src/tradingagents/agents/state.py`, initialized in `src/tradingagents/graph/propagation.py`,
judged by Bear in `.../researchers/bear_researcher.py`, assembled by RM in `.../managers/research_manager.py`).
The `debate` field of the run JSON in the cost evidence package is a summary; it does not contain the full card text.
[Full debate evidence](../evidence/c-debate-2026-11-19/README.md) extracts the original cards, the round trace and the RM adjudication text
from the local full-state of the same ten valid After runs, with per-sample validation and source SHA; the whole full-state is not committed.

Subsequent local optimizations include: Bear eliminating a duplicate opponent statement already present in history; the Research Manager, when parsing the same structured
response fails, reusing only the original text that **satisfies the output contract**; incomplete or invalid adjudications follow the established
fallback or failure path. This measurement evaluates the combined effect of these changes; no single-item ablation was done. Context compaction is a **Proposed** architecture design.

## Experiment protocol

After handling the news-input availability problem, the new comparison fixes **NVDA / 2026-11-19** (intraday basis): Before and After
share one independent **seven-day ticker news window adapter**, with the effective window **2026-11-12 to 2026-11-19**; when an
adjustment occurs, the effective window is stated to the model in the tool return. This adapter applies only to ticker news; global news and market data, etc.
still go through the normal live path and are not fixed.

- Before: upstream `9fa1196`, **20/20/5**.
- After: C's **8/8/3** version (the 16 frozen-file SHAs match the integrated measured version).
- Both sides: course `CS5351/DeepSeek-V4-Flash`, `temperature 0.0`, analysts `market+news`,
  research/risk rounds `1/1`; live Yahoo, with the fixed-news dataset or news Replay NOT enabled.

## Sample selection and results

Among the ten original Before records, two **141-row** records lacked independent market-request evidence; per E's review opinion the originals were kept, they were excluded from the formal
selection list, and two Before runs with actual tool-request and raw-response evidence were re-run to supplement. The final Before = the original eight + two supplement samples.
After had 12 attempts in total: 10 valid runs were included, and the other 2 were retained separately after a market timeout and a news SSL failure respectively (**listed separately**).
Selection is based on validity and evidence requirements, **not filtered by token level**.

| Metric | Before ten samples | After ten samples |
|---|---:|---:|
| total token mean | 160315.8 | 147754.2 |
| total token median | 159615 | 148087 |
| total token sum | 1603158 | 1477542 |
| total token min | 145545 | 132330 |
| total token max | 174399 | 160591 |
| input token mean | 136602.4 | 124466.1 |
| output token mean | 23713.4 | 23288.1 |

Mean reduction (160315.8−147754.2)/160315.8 = **7.84%**; median reduction (159615−148087)/159615 = **7.22%**.
The reduction comes mostly from the input side (−8.9%), while the output side is roughly flat (−1.8%). The request-range distribution on each side is: Before
five 252-row and five 264-row, After five 252-row and five 264-row. The samples are not paired one-to-one on fixed input, and the input
is not fully fixed; the result is a descriptive statistic of this batch of samples.

After's 12 attempts consumed **1729316** tokens in total (the two failures sum to 251774), listed separately as **execution overhead**, and not
mixed with the sum of the ten valid Before samples as the same cost metric. The pre-revision Before 153510.4 / 154416.5 and the old reduction
are no longer used for this set of samples.

## Verification, limitations and status

The check records of the ten valid After runs show that per-call, per-agent and total reconcile; the debate records contain both sides' cards and citations,
four Osborn rules, `debate_rounds=1`, `termination_reason=max_rounds`, `convergence_rounds=null`.
The termination form actually observed in this batch is single-round cap; the structured-output fallback rate is not included in the statistics.

The offline record of the integrated version `b3157c8…` is **1462 passed, 1 skipped, 0 failed** (the skip is the optional
`langchain_aws`). The above result comes from the local offline regression of that integrated version.

- **Cross-UTC-day supplement**: the analysis day of the two Before supplement samples is still 11-19, but they actually ran on UTC 11-20; the different execution time
  may affect the news obtainable within the window and the final market values, and the size of the effect is not quantified.
- **Input not fully fixed**: Before's raw inputs such as news were not fully retained as fixtures, so **Before is not fully replayable**;
  the two supplement samples have the market request and raw response, while the other eight are evidenced by the run summary records.
- **Market range**: After's 252/264 rows correspond to different requested start dates; the completeness check should combine the actual request and raw response.
- The original 2026-11-18 and 2026-09-01 baselines are both kept as superseded history and are not mixed into this batch.

## Human supervision and intervention

The following supervision and interventions are all supported by the personal original transcript (session sources and message-locator index in `transcripts/60671980-LI Runyao.md`, C-A01…C-A10; the full `full/`/`sources/` originals are in the out-of-repo archive, see that transcript's description):

- **C-A01** Only after a read-only audit of the metering path and a minimal plan, and explicit approval, was the cost measurement tool built in an isolated directory.
- **C-A02** Corrected "missing usage shown as zero consumption" and required adding `usage_complete` and similar states to distinguish complete/partial/entirely-missing.
- **C-A03** Implemented the debate-termination requirement down to **zero-round and non-converged** semantics (`termination_reason` / `convergence_rounds`).
- **C-A04** Paused a change crossing the file-ownership boundary and approved migrating the definitions back into the module C owns.
- **C-A05** Stopped incomplete inputs from entering the cost-acceptance statistics.
- **C-A06** Given the duplicate write already embedded in the debate record and a regression failure, first compared fields and consumer dependencies, then approved removing only the duplicate write, keeping all fields of the embedded `debate_record`, without weakening tests or deleting debate evidence.
- **C-A07** Rejected an unauthorized "force-deliver only the latest 60 rows of market data" truncation (which would change the historical range the model explicitly requested).
- **C-A08** Explicitly rejected the wrong After measurement tree and paused the real run.
- **C-A09** Refused to trade an invalid adjudication for fewer calls, and required a full regression.
- **C-A10** Supplemented samples by evidence, not by token, and honestly disclosed the cross-UTC-day limitation.

The personal transcript (LI Runyao / 60671980) keeps ten locatable annotations; the five raw session JSONs and five full message transcripts are kept in the out-of-repo archive (see the `transcripts/60671980-LI Runyao.md` description); the repo keeps only the trimmed transcript, the message-locator index and the SHA manifest.

The cross-review materials include [C's review memo of B](../review/C-PEER-REVIEW-B.md) and the [cross-annotations](../review/C-CROSS-ANNOTATIONS-B.md).

The report numbers, sample locations, code locations and full-transcript entry are in [C-EVIDENCE-INDEX.md](C-EVIDENCE-INDEX.md).
