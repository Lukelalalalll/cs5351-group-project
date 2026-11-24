# Verification constraints

How this project decides that a change is correct, what counts as evidence, and
what may never be done to get green.

## The test pyramid

| Layer | Where | Needs | In the gate? |
|---|---|---|---|
| Offline unit/contract tests | `test/offline/` | Nothing: no network, no keys, no vendor | **Yes** — must be green |
| Live integration tests | `test/live/` | Real API keys + network; marked `integration` | No — skipped by default |

`test/conftest.py` installs a fixture that **blocks the network** for every test
without the `integration` marker. It patches the socket connection path so an
accidental HTTP call fails fast instead of hanging CI. The only exception is the
loopback test in `test/offline/test_chatgpt_auth.py`, which lets `127.0.0.1`
through deliberately (it exercises the OAuth redirect listener).

`pyproject.toml` sets `testpaths = ["test"]` and `-m "not integration"`, so a bare
`pytest` is offline too. Current offline suite: **99 test files**, and on `main`
the last run reported *1525 passed, 1 skipped* (the skip is
`test_bedrock_provider.py`, missing the optional `langchain_aws` extra).

## What CI runs on every PR

`.github/workflows/ci.yml`, on every `pull_request` and `push` to `main`. Three
jobs, exact names:

| Job name | What it does |
|---|---|
| **Schema Gate** | `pip install pyyaml jsonschema`; `python scripts/validate_requirements.py` — validates `docs/req/requirements.yaml` against `docs/req/req-schema.json` |
| **Offline Test Gate** | `pip install -e ".[dev]"`; `pytest test/offline -v` |
| **Static Analysis Gate** | `pip install "ruff>=0.16"`; `ruff check src/` |

Each job runs on `ubuntu-latest` with Python 3.11 and `permissions: contents: read`
— CI cannot write to the repo.

## What "green" means

Green means **all three jobs pass on the head commit of the PR**, and the PR is
`mergeable: MERGEABLE` with no merge conflict. A run where one job is still
`pending` is *not* green: it is unknown, and merging on two-of-three skips the very
gate that would have caught the problem. Wait for the third.

Branch protection is **not** yet enforced, so a green run is evidence a reviewer
reads, not a lock that stops a merge. The human is still the gate.

A `mergeable: UNKNOWN` reading immediately after another merge is GitHub
recalculating, not a failure — re-query before deciding.

## Local verification before committing

```sh
python3 scripts/validate_requirements.py   # schema, same as Schema Gate
ruff check src/                            # same as Static Analysis Gate
pytest test/offline -q                     # same as Offline Test Gate
```

Paste the summary line of each into the PR body. Do not commit on a red run and
say nothing; if a run is red, say so in the PR and in the handover note.

## The known flaky test

`test/offline/test_chatgpt_auth.py::test_the_browser_answer_reaches_the_loopback_and_strays_are_ignored`
binds a loopback socket to exercise the OAuth redirect. On a busy or sandboxed
machine the bind can fail transiently, so the test can fail once and pass on rerun.

Policy: **report it, never silence it.** Re-run and paste both results. It is
never acceptable to `@pytest.mark.skip` it, delete it, loosen its assertion, or add
a retry plugin to get a green run. A test that only fails under a resource
constraint is telling you something about the environment, and hiding it would hide
a real loopback failure later.

## Who may change `test/offline/`

**E** owns the suite, with maintainer approval. `permissions.jsonc` sets
`test/offline/` to `owner: E, human_approval: always`, with the note: *the
regression oracle, never weakened, skipped or deleted to pass*.

Worked example: PR #23 (`01fd03f`) promoted the INV-03 candidate test from
`docs/review/inv03/` into `test/offline/test_inv03_provenance.py`. It was approved
by the maintainer because it *added* coverage. Later, PR #26 (`0e6e15f`) deleted
the stale original copy so there is one source of truth — also a reviewed change
that said why.

Note the asymmetry: **adding** a test is a normal reviewed change; **removing or
weakening** one is a change to the referee and must say exactly which clause it
stops checking.
