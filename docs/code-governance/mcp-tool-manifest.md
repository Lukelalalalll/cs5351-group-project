# MCP tool manifest

Which tools an agent may use on this project, and under what conditions. This is a
policy document; it does not grant anything that `.opencode/permissions.jsonc` does
not already grant. Where the two disagree, `permissions.jsonc` wins.

## Permitted tools

| Tool | Purpose | Read / write | Approval needed |
|---|---|---|---|
| **Repo files & git (local)** | Read every tracked file; branch, edit, stage, commit on your own branch | Read + write to a branch | None to read; the human approves the PR before merge |
| **`git fetch` / `git pull --ff-only`** | Sync the local clone to `origin/main` | Write (local refs only) | None. Never `--force`, never `push --force` |
| **`gh` CLI (API path)** | Open/read/merge PRs, read checks and reviews. This is the **primary** route when github.com:443 is flaky | Write (remote PR state) | Merging a PR needs the maintainer's approval; agents do not self-merge |
| **OpenCode itself** | Agents, skills, subagents, the task/session tooling | Read + write to sessions | None; it is the harness |
| **`pytest`** | Run `test/offline` (and `test/live` with `-m integration` when keys exist) | Read-only w.r.t. the repo | None |
| **`ruff`** | Lint `src/`; the same check the Static Analysis Gate runs | Read-only | None; **do not** run `ruff --fix` as a drive-by on vendored files |
| **`python3` / the project venv** | Run `scripts/validate_requirements.py`, one-off read-only probes | Read-only w.r.t. repo contents | None. Do not `pip install` without a stated reason |

## Transport note

`github.com:443` is **flaky on this machine**. A `git fetch` may time out after ~75 s.
When it does: say "fetch blocked", and either fall back to the `gh` API route (which
speaks to the GitHub API host and often works when git's HTTPS does not) or stop.
Do not retry in a loop.

## Not permitted

- **Database clients.** No SQL/NoSQL shell against anything; the project stores
  data as files in the repository.
- **Package installers without a stated reason.** `pip install` / `npm install` /
  `brew install` only when a verification step requires it, and say why in the
  commit or PR. Never install a tool to route around a failing gate.
- **Deployment CLIs.** Nothing here deploys; do not invoke `docker push`, cloud
  CLIs, or anything that publishes.
- **Anything that rewrites history.** No `git push --force`, no `--force-with-lease`,
  no `git rebase` of pushed commits, no `git filter-branch`, no amending a merged
  branch.
- **Anything that deletes files** unless the change *is* that deletion, on its own
  reviewed branch (e.g. #26). Never `rm -rf`, never delete "unused" vendored files.
- **Anything that moves data outside the repo.** No uploading evidence, records, or
  transcripts to a third-party service. Evidence is committed, not exported.

## Secret handling

- Keys live in `.env`, which is git-ignored. `.env.example` documents the variable
  *names* with placeholder or empty values.
- **Never** put a key in a prompt, a commit, a PR body, a transcript, a test
  fixture, or an evidence record.
- When a live test needs a key (`test/live/`, `integration` marker), it reads it from
  the environment; it does not embed it.
- If a key is ever committed, treat it as leaked: rotate it first, then remove it in
  a reviewed change. Removing the commit is not enough on a public remote.

## Scope reminder

An approval to run a tool is not approval to run it on paths the agent does not own.
`src/tradingagents/graph/setup.py` (C), `test/offline/` (E) and the frozen paths in
`AGENTS.md` remain closed regardless of which CLI is doing the writing.
