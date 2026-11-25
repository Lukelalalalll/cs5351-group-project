# Permission model

Two mechanisms, one table.

The **path table** in `.opencode/permissions.jsonc` decides who may read and write
what. Its default is `{ read: false, write: false }`: a path not listed is closed to
agents entirely, and being listed is the only way in. The **ownership table** in
`AGENTS.md` states the same assignments in prose and adds one rule the path table
cannot express: D specifies the graph change the safety guard needs, C makes it.

Where the two disagree, this file records the disagreement rather than resolving it.
Resolving it is A's call, since A owns both files.

## The shape of a rule

Four fields, and their combination is the whole model:

- `read` — may the agent read this path.
- `write` — may the named owner write here. `false` means nobody writes here outside
  a human edit.
- `owner` — exactly one per path. A more specific key may repeat its parent path
  only to tighten approval; it never changes the owner.
- `human_approval: always` — the owner's write is a **proposal** a human must approve
  before merge. It never grants write to a non-owner and never turns `write: false`
  into `write`.

So `write: true` plus `human_approval: always` means "the owner may propose"; plain
`write: true` means "the owner may merge"; `write: false` means closed to agents.

## Who owns what

| path | owner | approval | why |
|---|---|---|---|
| `AGENTS.md`, `Prompt.md`, `README.md` | A | always | the rules themselves |
| `.opencode/`, `.agent/` | A | always | an agent may never edit its own constraints |
| `pyproject.toml` | A | always | packaging and tooling |
| `scripts/`, `.github/PULL_REQUEST_TEMPLATE.md` | A | — | |
| `.github/workflows/` | E | — | CI; A owns the rest of `.github/` |
| `docs/req/` | B | always | requirement registry: amendable, not quietly |
| `docs/architecture/`, `docs/status.md` | B | — | ADRs, blueprint, status |
| `src/tradingagents/graph/`, `agents/researchers/`, `agents/managers/`, `agents/analysts/`, `src/cli/stats_handler.py`, `src/tradingagents/reporting.py` | C | — | |
| `src/tradingagents/graph/setup.py` | C | always | safety-critical wiring |
| `src/tradingagents/default_config.py` | C | always | holds the frozen 8 / 8 / 3 |
| `docs/report/`, `docs/review/` | C | — | |
| `src/tradingagents/safety/` | D | always | the guard; plain code only |
| `agents/rating.py`, `agents/schemas.py`, `agents/post_screen.py` | D | — | |
| `test/`, `Report.md` | E | — | |
| `test/offline/` | E | always | the regression oracle: never weakened to pass |
| `BASELINE.md`, `transcripts/`, `docs/upstream/`, `docs/evidence/`, `src/tradingagents/dataflows/` | frozen | — | `write: false` for everyone |

Eleven paths carry `human_approval: always`. Five are closed to agents entirely.
The interesting cases are where the two overlap: `setup.py` and
`default_config.py` are owned by C but need a human because each holds something a
requirement depends on, and `docs/req/` is owned by B for the same reason.

## The one rule the table cannot express

`setup.py` is owned by C, but the change it needs comes from D. The table can say
"only C writes here"; it cannot say "D must not write here even though D is the one
who knows what the change is". `AGENTS.md` carries that as prose: D reports the node
or edge the guard needs, C makes it. The cost is that D's work is blocked on C's
availability. That is accepted for the reason in `invariants.md` §4 — the wiring is
where a deterministic check becomes reachable, and one owner keeps it reviewable.

## Where the table does not match the repository

Three gaps, recorded rather than silently worked around.

**1. `transcripts/` is marked `write: false, owner: frozen`, and is edited anyway.**
PR #29 changed eight files including transcripts (English replacement, ten
annotations intact). The `chore/rename-b-transcript` PR renames B's transcript and
updates two relative paths. Both were reviewed and merged. Either `write: false` is
wrong, or "frozen" means "no additions or deletions" rather than "no edits" — and
the two files that state it do not agree: `permissions.jsonc` says `write: false`,
`AGENTS.md` only says "meeting and session records". One wording needs to win.

**2. Files outside the table are closed by default, and several are in daily use.**
`architecture-blueprint.md` and `notes/three-changes.md` are not listed. Under
default-deny that makes them unreadable and unwritable to agents, yet the blueprint
is B's D2 deliverable and has been edited twice in two days (#25 landed ADR 003,
#27 linked the three ADR references). `CHANGELOG.md` sits in the same position. The
table needs a rule for repository-root documents, or an explicit entry for each.

**3. `docs/evidence/` is frozen, which leaves a new baseline nowhere to go.** The
existing package is committed run records, correct under "evidence is a record, not
a working directory". A future baseline would need a new directory created by a
human. That is presumably the intended answer and is worth writing down, because the
alternative reading — that evidence can be appended — is the one that quietly
invalidates the existing package.

## Enforcement today

CI runs Schema, Offline Test and Static Analysis on every PR. Branch protection is
not enforced, so a green run is evidence, not a lock: the table describes what
agents are told they may do, and review is what checks it. `permissions.jsonc`
carries four `guard_rules` — two are CI gates (`cost_levers_are_frozen`,
`vendored_package_boundary`), two are review-only (`safety_guard_is_plain_code`,
`review_is_not_tradeable`). The enum half of invariant 2 has no guard rule at all,
which is consistent with it being a schema property rather than a behaviour.
