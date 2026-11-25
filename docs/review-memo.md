# Review memo

How we review, and what we can actually show for each merged change. Written by A.

**Read this caveat first.** This memo distinguishes two kinds of evidence: **CI
results and local command output** (checkable, reproducible) and **a chat message
saying a review happened** (not a review). Where only the latter exists, the table
says "chat claim, not independently verified". That is not a criticism of anyone —
it is the honest state so that a reader does not mistake a claim for a record.

---

## Part 1 — The review standard we apply

1. **Plan first, then stop.** No code until a plan is approved (`Prompt.md` §2).
   The plan states requirement IDs, interface contracts, scope boundaries and the
   tests that will prove each clause.
2. **Every change cites a requirement ID** — FR-01..05, INV-01..03, COST-01, GOV-01.
   Never renumber; additions get new ids.
3. **Scope is the diff.** The reviewer asks "what is in this diff", and equally
   "what should not be". Vendored source is never reformatted, reordered or
   "cleaned" as part of another change.
4. **Tests are the referee.** `test/offline/` must pass. A test is never weakened,
   skipped or deleted to get green. Adding tests is normal; removing one says which
   clause it stops checking (E owns the suite, with maintainer approval).
5. **Evidence, not prose.** A PR that claims a number must show the command that
   produced it. "207 files", "269 files" and "141 rows" are history here precisely
   because the number was trusted instead of recomputed — see `docs/bug-diary.md`.
6. **Who merges.** Only the maintainer merges to `main`. Agents propose and merge
   only when a human has explicitly authorised that specific PR.
7. **Green means three-of-three.** Schema Gate, Offline Test Gate and Static Analysis
   Gate, all on the head commit, plus `mergeable: MERGEABLE`. A `pending` check is
   not green.

---

## Part 2 — Merged PRs

Taken from `git log --merges` and `docs/status.md`. The merge column is the merge
commit on `main`.

| PR | What it changed | What was checked | Decision | Evidence |
|---|---|---|---|---|
| #1 `f9eb8a8` | `docs/req/requirements.yaml` 10 ids, `notes/three-changes.md`, D1 transcript | Merge exists; contents in tree | Merged | Git history; **no CI at the time** (workflow landed in #15) |
| #2 `0d7919c` | COST-01 baseline field from C's measurement | Merge exists; figures in `status.md` | Merged | Git history; no CI yet |
| #4 `c40f8c5` | COST-01 amendment (superseded #3) | Merge exists | Merged | Git history; no CI yet |
| #5 `5024360`→`f96987b` | Blueprint, ADR 001, ADR 002, FR-02 contract | Merge exists | Merged | Git history; no CI yet |
| #6 `522fade` | COST-01 baseline → 2026-11-18 | Merge exists | Merged | Git history; no CI yet |
| #7 `4ff4ad4` | C core: cost config 8/8/3, token metering, two-phase debate | See below | Merged | Git history; no CI yet |
| #8 `b88ac95` | `docs/evidence/cost01-2026-11-19/` — 40 files | Merge exists | Merged | Git history |
| #10 `c291c94` | Offline tests for COST-01, FR-02, INV-01 (`test_config_cost.py`, `test_debate_termination.py`, `test_rating_invariants.py`) | Merge exists; tests in tree | Merged | Git history |
| #11 `0f0a2ee` | COST-01 baseline → 2026-11-19 batch | Merge exists | Merged | Git history |
| #12 `e61afea` | D2 response to C's review; B transcript | Merge exists | Merged | Git history |
| #13 `d1dba4f` | INV-03 per-class freshness rewrite | Merge exists | Merged | Git history |
| #15 `5050189` | CI workflow, `scripts/validate_requirements.py`, `req-schema.json`, debt register | Merge exists; workflow runs today | Merged | Git history; gates running since |
| #16 `6c9e5f0` | COST-01 141-row exclusion wording | Diff read: removed the unobservable "narrower window" inference | Merged | `git show 3844339` |
| #17 `c7e7fb9` | 9 ruff fixes in C sources; static gate green | See below | Merged | Git history |
| #18 `9da00c5` | Governance control plane (`AGENTS.md`, `Prompt.md`, `.opencode/`, `.agent/`) | Merge exists; files in tree | Merged | Git history |
| #19 `650aabb` | Report material, debate evidence, transcripts, cross-review memo | Merge exists | Merged | Git history |
| #20 `936978a` | E's D4 docs | Merge exists | Merged | Git history |
| #21 `3c5dadd` | INV-03 provenance implementation | See below | Merged | CI three gates green; sha recorded |
| #22 `2fec531` | Requirements: drop `macro_latest` | Checks green; **C's confirmation in a chat message, not in the PR API** | Merged on the maintainer's statement | CI three gates green (run 45422537894) |
| #23 `01fd03f` | INV-03 provenance tests promoted into `test/offline/` | See below | Merged | CI three gates green (run 45431080878) |
| #24 `712be41` | ADR-003 revision in `docs/architecture/adr/` | Checks green; `mergeable` came back `UNKNOWN` then `MERGEABLE`/`CLEAN` | Merged after re-query | CI three gates green (run 45431909526) |
| #25 `7f4d5ab` | ADR 003 landed in `docs/architecture/adr/` (commit `1d1194a`) | See below | Merged | CI three gates green (run 45435907195) |
| #26 `0e6e15f` | Delete the stale `docs/review/inv03/test_inv03_provenance.py` copy | See below | Merged | CI three gates green (run 45437092693) |

PR #9 was **closed, not merged** (superseded by #19). PR #14 was **closed**.

---

## Safety-critical sections

### #7 — Core implementation (`4ff4ad4`)

Brought cost config (8/8/3), token metering (FR-04) and the two-phase research
debate (FR-01/FR-02). **Evidence of review: a chat claim only** — no PR-level review
record exists for it, and CI did not exist when it merged (the workflow landed in
#15). What *is* verifiable today: `test/offline/test_config_cost.py` passes and
pins 8/8/3, and `test/offline/test_debate_termination.py` covers FR-02. So the
behaviour is covered by tests now; the review at merge time is **not verified**.

### #17 — Ruff (`c7e7fb9`, commit `32e02b0`)

"style(c): fix 9 Ruff CI errors in C sources". Purpose-built to make the Static
Analysis Gate green after #15 introduced it. Verifiable: `ruff check src/` passes on
`main`. The review question is scope — a lint PR must touch only lint. Reviewed as
in-scope; **no independent diff audit is recorded**.

### #21 — INV-03 provenance (`3c5dadd`)

Implements point-in-time input provenance per ADR 003. Pre-merge: `state OPEN`,
`isDraft: false`, `mergeable: MERGEABLE`, all three gates green. The implementation
is the safety-critical part (INV-03 governs what the analyst *saw*, and when).
`test/offline/test_inv03_provenance.py` proves the contract.

### #23 — Test promotion (`01fd03f`)

Promoted the INV-03 candidate test into `test/offline/`. This is the E + maintainer
approval example: the maintainer approved because it **adds** coverage. It did not
delete the original under `docs/review/inv03/` — that is what #26 fixes. Gates green
(run 45431080878).

### #25 / #26 — ADR landing and duplicate cleanup

- **#25** (`7f4d5ab`) landed ADR 003 in `docs/architecture/adr/` and linked it from
  the blueprint. B's review was explicitly still welcome **after** merge, so a
  missing review is not a gate failure here — it is a stated deferral.
- **#26** (`0e6e15f`) deleted the stale copy. Checked before merging: the old file
  was 323 lines and still headed "review candidate, not yet part of the official
  suite" while the live `test/offline/` copy was 328 lines — they had already
  diverged. Offline suite ran on the cleanup branch before pushing (1525 passed)
  and again after pulling. Gates green (run 45437092693).

---

## What is not verified in this memo

- PR-level review records for #1–#8, #10–#13, #16–#19: the merge commits exist, but
  whether a human reviewed the diff is **not recorded in the repository**.
- C's FRED-window confirmation on #22: the PR has zero reviews and zero comments in
  the GitHub API; the confirmation is a chat statement.
- The exact sequence of "the conflict marker is cleared" claims (bug diary).
- Whether a `parents[2]` root assertion exists in today's tests.

---

## Branch protection (not enabled)

Branch protection is **not enabled**. The repository is private and the account is on
the free plan, where protection rules are unavailable for private repositories. CI
therefore runs on every pull request but cannot block a merge. Mitigation is
procedural: only the maintainer merges, every merged PR is recorded above, and the
guard wiring was merged only after a local full-suite run (1856 passed / 1 skipped).
If the plan is upgraded (GitHub Pro / Student Pack) or the repository becomes public,
the three CI jobs should become required status checks.

## Maintainer fallback

Two pieces were completed by the maintainer as a fallback when the owner was
unavailable: the FR-05 graph wiring (`feat/guard-graph-wiring`, #40) and the status
sync of the architecture registers. They are recorded here so the report does not
attribute them to a different owner.
