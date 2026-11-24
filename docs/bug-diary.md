# Bug diary

Real entries from this repository's history. Each entry records a symptom that
actually occurred, how it reproduced, an honest classification, and the invariant
that would have caught it earlier. Where a detail could not be verified from the
repository, the entry says **not verified** rather than guessing.

Classification is deliberately plain:
**implementation** (code does not do what it says), **logic** (the reasoning is
wrong), **contract** (two artifacts disagree about a shape), **environment**
(the machine/network/tooling is at fault, not the code).

---

## 2026-11-25 — Off-by-one in a planned test path (`parents[3]` vs `parents[2]`)

**Symptom.** A planned test computed the repository root from its own file with
`Path(__file__).resolve().parents[3]`, one level above the package, so the path it
built pointed outside `src/`.

**Reproduced.** Not by running it — by reading the plan. The correct depth is
`parents[2]` from `test/offline/<file>.py`. The working reference is
`test/offline/test_layering.py`, which uses `parents[2]`.

**Classification.** Implementation (in a plan; caught before it was code).

**Root cause.** `parents[n]` counts directories above the *file*, not the repository
root; two levels up from `test/offline/x.py` is the repo root, so the code had one
`..` too many.

**Fix.** Caught in plan review; the test was written with `parents[2]`.

**Missing invariant.** A path helper should be asserted once — e.g. `assert
ROOT/"src".is_dir()` — so a wrong depth fails loudly instead of resolving to a real
but wrong directory. Not verified that such an assertion exists today.

## 2026-11-20 — ADR 001 addendum appeared twice

**Symptom.** The addendum recording the 2026-11-19 measurement appeared under two
`## Addendum, 2026-11-20` headings in the same ADR.

**Reproduced.** `git show cafa457:docs/architecture/adr/001-bound-cost-at-tool-calls.md
| grep -n '^## Addendum'` printed two lines (99 and 120). The file was later merged
with the addendum repeated.

**Classification.** Contract (the ADR duplicated a record of fact; two copies can
drift).

**Root cause.** A second append added the section again instead of amending it.

**Fix.** `b1f7f06` ("address review") reduced it to one heading; it has been one
since.

**Missing invariant.** Edited-artifact reviews should diff structure, not just
prose — a `grep -c '^## '` check would have shown the duplicate immediately.

## 2026-11-21 — `docs/status.md` shipped a merge-conflict marker

**Symptom.** `docs/status.md` on `main` contained a literal `>>>>>>> b88ac95…`
line — a conflict marker committed as content.

**Reproduced.** `git show caae14d^:docs/status.md | grep '>>>>>>>'` showed the marker
at line 32. The merge commit that was *meant* to resolve the conflict
(`13b8fb3`, "Resolve merge conflict in status.md") left it in.

**Classification.** Implementation (a resolution step that did not resolve).

**Root cause.** The conflict was resolved for the intended files but the marker in
`status.md` survived; a "conflict resolved" commit was accepted without grepping
the result.

**Fix.** Removed in `caae14d` ("docs: record PR #10 in status.md"). Reporting history:
the marker was reported cleared more than once before it actually was —
**the exact sequence of "cleared" claims is not verified** from this repository;
what is verified is that it was present in `caae14d^` and absent after.

**Missing invariant.** No post-merge check greps tracked files for `<<<<<<<` /
`>>>>>>>`. That check belongs in the Schema or Static gate.

## 2026-11-22 — File-count claims that did not match the tree

**Symptom.** A "207 files" claim did not match the repository, and a "269 files"
claim was used while the tree held a different number.

**Reproduced.** `git ls-tree -r --name-only <commit> | wc -l`:
`65383c7` and `4c45ee8` both report **212**; the vendored baseline is recorded in
`BASELINE.md` as **207 files vendored**. At `c291c94` (PR #10) the tree reports
**272**, not 269.

**Classification.** Logic (a summary number was trusted instead of recomputed).

**Root cause.** Counts were carried forward from earlier notes and not re-run against
the commit being described. The vendored count (207) and the whole-tree count (212)
are different quantities that were being used interchangeably.

**Fix.** Counts are now produced by re-running `git ls-tree` / `git ls-files` on the
commit in question.

**Missing invariant.** A number in a document should carry the command that produced
it. "207 vendored" and "212 tracked" are both true; "207 files" as a whole-tree
count was not.

## 2026-11-23 — The 141-row wording asserted facts the records could not support

**Symptom.** The COST-01 exclusion notes said the two excluded runs returned 141
market rows where the rest returned 252, and concluded "an incomplete fetch, not a
narrower window" — but the records carry **no field for the requested range**, so
which request produced 141 rows is not observed.

**Reproduced.** Reading the exclusion text against the records: the row count (141)
is recorded; the requested range is not.

**Classification.** Logic (an inference presented as an observation).

**Root cause.** The number 141 was real, but "141 matches neither requested window"
required knowing the request, which was never persisted.

**Fix.** PR #16 (`6c9e5f0`, `req(COST-01): stop asserting what the excluded runs
requested`) rewrote the notes to state only that 141 rows were returned with no
recorded request range, excluded on that basis.

**Missing invariant.** An evidence note may only assert what a committed record
contains. If a distinguishing fact is not in the record, say "not recorded".

## 2026-11-24 — New commits pushed to an already-merged PR branch

**Symptom.** Work pushed to a branch whose PR had merged produced **no PR entry** —
the commits were invisible to review because GitHub does not reopen a merged PR.

**Reproduced.** Process failure, not a code path: the branch still existed and
accepted a push, but the merged PR did not show the new commits.

**Classification.** Environment / process (git allows it; the review tool does not
represent it).

**Root cause.** A merged branch was treated as still open.

**Fix.** `AGENTS.md` rule: a branch whose PR is merged is closed; new work starts
from a fresh branch off `main`. Never push to a merged branch, never force-push.

**Missing invariant.** No tool prevents the push; the discipline is procedural. This
is why the PR template asks for "branched from main".

## 2026-11-24 — The draft PR that could not be merged (#19)

**Symptom.** `gh pr merge 19` failed with `GraphQL: Pull Request is still a draft`.

**Reproduced.** `gh pr view 19 --json state` reported `OPEN`, so the state field
looked mergeable, but the merge rejected it.

**Classification.** Implementation (the query used was insufficient to decide).

**Root cause.** `state: OPEN` is true for drafts. Draft-ness is a separate field,
`isDraft`, which the check did not read.

**Fix.** `gh pr ready 19`, then merged. The pre-merge check now reads
`state,isDraft,mergeable` together.

**Missing invariant.** A merge precondition should be stated as the conjunction that
the merge API actually enforces: open **and** not a draft **and** mergeable **and**
gates green.

## 2026-11-25 — The flaky loopback test, and the temptation to skip it

**Symptom.** `test/offline/test_chatgpt_auth.py::
test_the_browser_answer_reaches_the_loopback_and_strays_are_ignored` can fail once on
a busy machine because it binds a `127.0.0.1` socket, and then pass on rerun.

**Reproduced.** Intermittent; the test lets loopback through the
network-blocking fixture on purpose (the OAuth redirect listener is the unit under
test), so it is genuinely doing real I/O on `localhost`.

**Classification.** **Environment**, not code. The bind can lose a port race; the
logic under test is not wrong.

**Root cause.** The test depends on a loopback port being bindable at run time.

**Fix.** None that changes the test. Policy: report it, re-run and paste both results;
**never** skip, delete, loosen or add a retry to get green. A skipped test is a
deleted test with better manners.

**Missing invariant.** Distinguish "flaky because the environment is contended" from
"flaky because the assertion is wrong". Only the second is fixed by changing the
test — and this one is the first.

## 2026-11-25 — A hand-built API tree that deleted 298 files

**Symptom.** The first commit for `chore/a-governance-docs`, created through the
GitHub API because `git push` over HTTPS was failing, produced a branch whose tree
held **only the 10 new files**. Had it been opened as a PR, merging it would have
deleted every other tracked file in the repository.

**Reproduced.** `git diff --stat origin/main origin/chore/a-governance-docs` printed
`315 files changed, 966 insertions(+), 55296 deletions(-)`, and
`git ls-tree -r --name-only origin/chore/a-governance-docs | wc -l` returned `10`
against `308` on `main`.

**Classification.** Implementation (tooling misuse), caught before the PR existed.

**Root cause.** The trees API needs `base_tree` to preserve files that the change
does not touch. The tree was built from a list of the 10 new blobs alone, with no
`base_tree`, so the resulting tree described a repository containing nothing else.
Passing `--input` with a payload that has both `tree` and `base_tree` is what makes
the API merge onto the existing tree.

**Fix.** Rebuilt the tree with `base_tree` set to the parent commit (giving 315
blobs = 308 + 7 new files, + 3 modified) and moved the ref, then verified the diff
was exactly the 10 intended files with **zero deletions** and that
`git diff HEAD origin/chore/a-governance-docs` was empty.

**Missing invariant.** Before creating a PR from a hand-built tree (or any
non-`git push` route), assert **0 deletions and file count == before + new** against
the parent commit. A 10-file branch with 298 deletions is not a subtle failure; it
is a checked number away from being caught.

## 2026-11-25 — The README described unbuilt work as done

**Symptom.** `README.md` said "every final decision passes a plain-code checkpoint"
in the present tense, and listed position-size parsing as in scope, when
`src/tradingagents/safety/` does not exist on `main` and INV-02 has no
implementation.

**Reproduced.** `ls src/tradingagents/safety` returns "No such file or directory" on
`main`; nothing in `src/` parses a position size into a percent.

**Classification.** Contract (the document disagreed with the tree it describes).

**Root cause.** The README was written from the requirements' intent — what the
project is *meant* to do — rather than from the tree — what it currently does. A
"three changes" narrative has no slot for "change half-built", so the gap went
unmarked.

**Fix.** Rewrote the three changes with delivery status inline, and added explicit
**Implemented** and **Not yet implemented** lists that name FR-05, the guard half of
INV-01, the consumption half of INV-03, and INV-02 as absent.

**Missing invariant.** A document that describes the system must derive its tense
from the tree: for every "implemented" claim, name a path or a test that exists on
`main`. "Specified" and "implemented" are different verbs and must never share a
sentence.
