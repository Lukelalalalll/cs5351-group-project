# Permission model

Two mechanisms, one table.

The **path table** in `.opencode/permissions.jsonc` decides who may read and write
what. Its default is `{ read: false, write: false }`: a path not listed is closed to
agents entirely, and being listed is the only way in. The **ownership table** in
`AGENTS.md` states the same assignments in prose and adds one rule the path table
cannot express: D specifies the graph change the safety guard needs, C makes it.

Both files are A's, which is why they stay in step. This document reads the path
table as it stands after #36.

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
| `CHANGELOG.md` | A | — | release changelog |
| `scripts/`, `.github/PULL_REQUEST_TEMPLATE.md` | A | — | |
| `.github/workflows/` | E | — | CI; A owns the rest of `.github/` |
| `transcripts/` | A | always | session records: an author may append to or rename their own, never rewrite existing content |
| `docs/evidence/` | A | always | records: existing files never edited; a new batch arrives as an approved PR |
| `docs/req/` | B | always | requirement registry: amendable, not quietly |
| `architecture-blueprint.md`, `notes/` | B | always | the master constraint document, and the notes the requirements cite |
| `docs/architecture/`, `docs/status.md` | B | — | ADRs, these registers, status |
| `src/tradingagents/graph/`, `agents/researchers/`, `agents/managers/`, `agents/analysts/`, `src/cli/stats_handler.py`, `src/tradingagents/reporting.py` | C | — | |
| `src/tradingagents/graph/setup.py` | C | always | safety-critical wiring |
| `src/tradingagents/default_config.py` | C | always | holds the frozen 8 / 8 / 3 |
| `docs/report/`, `docs/review/` | C | — | |
| `src/tradingagents/safety/` | D | always | the guard; plain code only |
| `agents/rating.py`, `agents/schemas.py`, `agents/post_screen.py` | D | — | |
| `test/`, `Report.md` | E | — | |
| `test/offline/` | E | always | the regression oracle: never weakened to pass |
| `BASELINE.md`, `docs/upstream/`, `src/tradingagents/dataflows/` | frozen | — | `write: false` for everyone |

Fifteen paths carry `human_approval: always`; three are closed to agents entirely.
The fifteen are not one kind of thing, and the difference is the useful part. Eleven
hold something a requirement depends on — the rules, the frozen levers, the graph
wiring, the guard, the oracle, the registry — and the approval exists because a
change there can make a claim in `requirements.yaml` false without touching
`requirements.yaml`. The other four hold records (`transcripts/`, `docs/evidence/`,
`architecture-blueprint.md`, `notes/`), and the approval exists so a record is not
rewritten after the fact. Same field, different reason.

## The one rule the table cannot express

`setup.py` is owned by C, but the change it needs comes from D. The table can say
"only C writes here"; it cannot say "D must not write here even though D is the one
who knows what the change is". `AGENTS.md` carries that as prose: D reports the node
or edge the guard needs, C makes it. The cost is that D's work is blocked on C's
availability. That is accepted for the reason in `invariants.md` §4 — the wiring is
where a deterministic check becomes reachable, and one owner keeps it reviewable.

## What #36 changed, and what it settled

The first version of this document recorded three places where the table did not
match the repository. All three are closed, and how they were closed is worth keeping
because it shows what the table is for.

**`transcripts/` was `write: false, owner: frozen`, and was edited anyway.** PR #29
changed eight files including transcripts; the rename PR changed B's. The resolution
is not "allow editing" but a narrower rule: the path is owned by A under
`human_approval: always`, and the note restricts the write to append or rename by the
transcript's own author, with existing content never rewritten. That is the right
shape — a session record is append-only, not read-only, and "frozen" was the wrong
word for a file its author is expected to maintain.

**Files outside the table were closed by default, and several were in daily use.**
`architecture-blueprint.md` and `notes/` are now B's under `human_approval: always`;
`CHANGELOG.md` is A's. The blueprint's approval is the interesting one: B owns it and
can still only propose, because a document that constrains nine other requirements
should not change without a second reader.

**`docs/evidence/` was frozen, which left a new baseline nowhere to go.** It now
carries the same shape as `transcripts/`: existing files are never edited, and a new
batch arrives as an approved PR. The distinction is the whole policy — evidence is
append-only, so an old package can never be quietly corrected to match a new result.

## Enforcement today

CI runs Schema, Offline Test and Static Analysis on every PR. Branch protection is
not enforced, so a green run is evidence, not a lock: the table describes what agents
are told they may do, and review is what checks it. `permissions.jsonc` carries four
`guard_rules` — two are CI gates (`cost_levers_are_frozen`,
`vendored_package_boundary`), two are review-only (`safety_guard_is_plain_code`,
`review_is_not_tradeable`). The enum half of invariant 2 has no guard rule at all,
which is consistent with it being a schema property rather than a behaviour.
