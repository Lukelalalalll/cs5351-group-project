# Memory and context design

A run's context is five layers with different lifetimes, and exactly one of them
grows without a bound. This file records the classification, the single decision
that follows from it, and what is implemented today versus proposed.

Source: ADR 002. Where the two disagree, the ADR is authoritative and this file is
wrong.

## The five layers

| layer | what it holds | where | grows during a run? | compactable |
|---|---|---|---|---|
| system prompts | each agent's role and output contract | the agent modules | no, fixed | no |
| analyst reports | four structured reports, one write each | `AgentState`: `market_report`, `sentiment_report`, `news_report`, `fundamentals_report` | no | no |
| tool results | the raw return of every tool call | `messages`, via `add_messages` | **yes, unbounded** | **yes** |
| debate history | bull and bear turns, counted by `count` | `investment_debate_state` | yes, bounded by `2 × max_debate_rounds` | no |
| cross-run memory | lessons from settled decisions, 2-4 sentences | `memory_note`, loaded at run start | no, fixed | no |

## Why only the third layer is compactable

Two conditions, and only tool results meet both.

It must be unbounded. `AgentState` inherits `MessagesState`, so `messages` is
append-only: every tool result stays in the history for the rest of the run, and
every later model call in that agent's phase re-reads it. The 2026-11-19 measurement
says this is where the cost sits — over ten valid Before runs,
`r(input_tokens, total_tokens) = 0.9874`.

It must be unread by a criterion. Analyst reports and debate history are pinned
because FR-02 reads `count` and the debate state, and the manager agents read the
report fields. Compacting a value a criterion asserts on would not degrade the
criterion, it would make it untestable.

## The bound today is a step count, and a step count cannot bound a size

`max_recur_limit: 100` in `default_config.py` becomes `recursion_limit` in
`propagation.py`. It counts super-steps. A single tool call returning 30,000 tokens
consumes one step. This is the same category error as bounding cost by rounds, which
ADR 001 rejects on the other axis.

## What the proposal does

1. Trigger on a **ratio of the declared context window**, at the conditional edge in
   `setup.py` that already inspects the history — the only point where the loop is
   between rounds and the history is readable.
2. Estimate live context as `ceil(characters / 4)`, injected rather than called
   directly so an offline test can supply an exact counter. No estimator configured
   means fail closed, not assume a window.
3. Compact by **deterministic digest**, two tiers: mandatory (tool name, arguments,
   response length) for every tool; tabular (row count, first and last timestamp)
   only for tools that declare a tabular shape. A news payload is prose, so it
   digests to its query, length and publication range instead.
4. Re-inject a **closed set** after compaction: analysis date and `as_of`, resolved
   instrument context, analyst reports, `memory_note`. The first three are typed
   state fields and are untouched by compacting `messages` — which is why this
   design is safe where message trimming is not.
5. **Rewrite in place, never delete.** Compaction replaces the `content` of a
   `ToolMessage` and keeps its `tool_call_id` and position. Deleting a tool result
   while the assistant turn still carries its `tool_call` produces a request the
   provider rejects outright.

## Implemented versus proposed

| element | status |
|---|---|
| the five-layer classification | describes the code as it stands |
| cross-run re-injection (ADR 002 Decision 4) | **implemented**: `Reflector.reflect_on_final_decision` asks for 2-4 sentences; `_memory_step` loads them via `get_past_context(company, as_of=...)` into `memory_note` |
| in-run compaction (Decisions 1-3, 5) | **not implemented** |
| the token threshold | a hypothesis, not a measurement — there is no baseline that says where it should sit |

## The risk that matters

A digest is lossy and the loss is not recoverable inside the run. If a later agent
needs a number that only the raw payload held, the digest will not have it, and the
agent either re-fetches — raising cost, the opposite of the intent — or reasons
without it. The digest therefore carries the requested range and the row count:
enough to tell that a re-fetch would return the same data, which is the only
recovery available short of storing the payload.

The second risk is silent trust. A wrong digest is worse than no digest, because
nothing downstream can tell that it is wrong. That is why the digest is built from
fields the tool already returns rather than from a model's summary of them.
