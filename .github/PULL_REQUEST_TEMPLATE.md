<!--
Fill every section. "None" is a valid answer; an empty section is not.
Do not claim a check you did not run: paste real command output.
-->

## What changed

<!-- One or two sentences. Name the files or areas touched. -->

## Requirement IDs

<!-- Cite at least one. Additions get a NEW id, never a renumber. -->

- [ ] FR-01
- [ ] FR-02
- [ ] FR-03
- [ ] FR-04
- [ ] FR-05
- [ ] INV-01
- [ ] INV-02
- [ ] INV-03
- [ ] COST-01
- [ ] GOV-01
- [ ] none — docs/tooling only (say why below)

## What was NOT changed

<!-- Explicitly name out-of-scope files and frozen paths you deliberately left alone
     (e.g. src/tradingagents/graph/setup.py, COST-01 levers 8/8/3, test/offline/). -->

## Verification

<!-- The commands you ran, and their real summary lines. -->

```sh
python3 scripts/validate_requirements.py
ruff check src/
pytest test/offline -q
```

Paste the summary line of each below:

- schema:
- ruff:
- pytest:

## Risk and rollback

<!-- What could break downstream, and how to undo it (revert which commit, restore which file). -->

## Checklist

- [ ] Branched from `main` (not from another open PR branch)
- [ ] All three CI gates green on this head commit (Schema, Offline Test, Static Analysis)
- [ ] No force-push, no history rewrite
- [ ] `test/offline/` not weakened, skipped or deleted
- [ ] COST-01 levers still 8 / 8 / 3
- [ ] No secrets, keys or `.env` contents in this diff
