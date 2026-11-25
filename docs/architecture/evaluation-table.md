# Evaluation table

How each requirement is judged, and what evidence exists at each level. The
distinction this file draws is between a requirement that has been **run** and one
that has been **unit-tested**: a unit test proves the code does what the test says,
a batch proves the claim in `fit_criterion` holds over real runs.

## Four levels

| level | what it establishes | mechanism |
|---|---|---|
| L1 unit | a function or module behaves as asserted | `test/offline/` |
| L2 graph | the assembled graph produces the state a criterion reads | `test_graph_end_to_end.py` (14), the two real-node cases in `test_inv03_provenance.py` |
| L3 batch | the fit criterion holds over repeated runs on real data | `docs/evidence/cost01-2026-11-19/` |
| L4 human | a change that could falsify a claim was seen by a person | 15 `human_approval: always` paths |

## Which requirement reaches which level

| id | L1 | L2 | L3 | L4 | note |
|---|---|---|---|---|---|
| FR-01 | yes | yes | no | yes | |
| FR-02 | yes | yes | no | yes | |
| FR-03 | yes | yes | no | yes | |
| FR-04 | yes | partial | no | yes | export path unconfirmed |
| FR-05 | yes | yes | no | yes | guard modules; wired as the last graph node |
| INV-01 | yes | yes | no | yes | |
| INV-02 | yes | yes | no | yes | sizing check, wired |
| INV-03 | yes | yes | no | yes | freshness check, wired |
| COST-01 | yes | yes | **yes** | yes | the only batch measurement |
| GOV-01 | yes | yes | no | yes | prompts/ committed |

## The finding

**COST-01 is the only requirement with an L3 measurement.** Everything else is
verified by tests that construct their own inputs. That is not a defect in the tests
— a unit test is the right instrument for an invariant — but it does mean the
deliverable can claim "verified" for nine requirements on the strength of assertions
about code paths, and for one on the strength of ten real runs whose records are
committed.

With the guard wired, FR-05 and INV-03 now reach L2 as well: `test_guard_wiring.py`
asserts the node's verdict and its place between the Portfolio Manager and END, and
the end-to-end suite runs the real graph. The only L2 gap left is FR-04's export path.

## COST-01, in full

The one L3 measurement, recorded because it is the model the others would follow.

| field | Before | After |
|---|---|---|
| config | 20 / 20 / 5 | 8 / 8 / 3 |
| valid runs | 10 of 12 records | recorded under `records/after/` |
| mean total tokens | 160315.8 | ~147k, of which 124k is input (ADR 002) |
| median | 159615 | — |
| min / max | 145545 / 174399 | — |

Ticker NVDA, trade date 2026-11-19, model CS5351/DeepSeek-V4-Flash, temperature 0.0,
analysts market+news, seven-day news window anchored to the analysis date.

The 2026-11-18 batch (mean 163633.2, median 160664) is superseded and kept as a
record. One record from the Before batch is excluded: it returned 141 market rows and
carries no field for the requested range, so neither the request nor the completeness
of the return can be confirmed from it — the other ten returned 252 or 264 rows. Its
replacement is recorded as a supplement, with the reason.

Four integrity preconditions are checked per After run, not only in aggregate:
`data_fetch.complete == true`; market rows equal the requested range's row count (252
or 264); ticker news `delivered_count > 0`; global news `delivered_count > 0`. A run
that fails one is retained as a record and never counted as a valid sample — a lower
token count caused by failed data acquisition is not a saving.

## What is not measured

The correlation quoted in ADR 002 (`r(input_tokens, total_tokens) = 0.9874`) comes
from the Before batch, whose records are committed. The 0.9995 figure quoted earlier
in that ADR belongs to the withdrawn 2026-09-01 batch and cannot be recomputed from a
clone. This table quotes only figures a reader can check out and rerun.
