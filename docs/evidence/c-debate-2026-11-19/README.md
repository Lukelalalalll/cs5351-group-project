# C full debate evidence NVDA 2026 11 19

The data comes from the full-state records of the same ten valid After runs included in COST-01.
Each records/<run_id>.json saves the whole investment_debate_state object as-is, plus the original Research Manager investment_plan
(named research_manager_decision in the extraction).

- [Sources and SHA](source-index.json): links the stored cost records, the SHA of the source full-state used and the extraction SHA.
- [Per-sample check](validation-summary.json): ten samples and one hundred cards pass the existing IdeaCard model and non-empty-field checks;
  the RM cites at least one valid ID, and in fact all ten samples cite both sides, with the citation set matching the original debate_record.
- The two phases and the four Osborn labels are all present; all ten samples have one round, max_rounds=1, termination_reason=max_rounds, convergence_rounds=null.
- The [verification manifest](SHA256SUMS.txt) excludes itself.

## How to check

Look up the same-run_id cost record via source-index.json's run_record_path. The extraction keeps the specified fields' JSON values and original text,
re-serialized as JSON and checked against the local full-state object by object and string by string. The source SHA identifies the local complete original.

In a repository root with the project dependencies installed, it can be rechecked offline:

```python
import importlib.util, json, re, sys
from pathlib import Path
p = Path('src/tradingagents/agents/researchers/debate_schemas.py')
spec = importlib.util.spec_from_file_location('debate_evidence_schema', p)
m = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = m
spec.loader.exec_module(m)
for p in Path('docs/evidence/c-debate-2026-11-19/records').glob('*.json'):
    d = json.loads(p.read_text())
    s = d['investment_debate_state']
    b = s['debate_record']
    cards = b['bull_idea_cards'] + b['bear_idea_cards']
    assert b['bull_idea_cards'] and b['bear_idea_cards']
    for c in cards:
        m.IdeaCard.model_validate(c)
        assert all(c[k].strip() for k in ('id','claim','evidence','stance','uncertainty'))
    ids = {c['id'] for c in cards}
    cited = set(re.findall(r'\b(?:bull|bear)-\d+-\d+\b', d['research_manager_decision']))
    assert cited and cited <= ids and cited == set(b['rationale_citations'])
    assert b['phases'] == ['generation','adjudication']
    assert len(b['rounds']) <= b['max_rounds']
    assert s['termination_reason'] == b['termination_reason']
    assert s['convergence_rounds'] == b['convergence_rounds']
print('Existing debate evidence checked')
```

## Verification scope

This package supplements accessible evidence for FR-01's cards and citations, and supports FR-02's record check on these ten single-round samples.
All ten samples in this batch are single-round capped. The checks cover field structure, non-empty values, citation consistency, round recording and extraction consistency.
