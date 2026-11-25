"""FR-05: the deterministic guard is the last node, and it publishes the verdict.

Two things are pinned here. First the node itself: it must turn a failing guard
result into ``REVIEW`` and a passing one into the rating it judged, and it must
write nothing else into the state. Second the graph: the Portfolio Manager's
rating is a proposal until the guard node has seen it, so the guard node must be
between the Portfolio Manager and END.
"""

from __future__ import annotations

from tradingagents.agents.state import AgentState  # noqa: F401  (imported for type context)
from tradingagents.graph.setup import GraphSetup
from tradingagents.graph.conditional_logic import ConditionalLogic
from tradingagents.safety.graph_node import GUARD_NODE, deterministic_guard_node


def _record(cls, as_of, semantics, tool, period=""):
    return {
        "analyst": "market", "tool": tool, "call_id": "call_1",
        "input_class": cls, "period_id": period, "as_of": as_of,
        "precision": "date", "semantics": semantics, "evidence": "test record",
        "available": True, "time_reliable": True, "missing_reason": "",
    }


def _state(rating="Buy", decision="Executive Summary: The position is 8% of the portfolio.",
           trade_date="2026-11-24", provenance=None):
    return {
        "final_rating": rating,
        "final_trade_decision": decision,
        "trade_date": trade_date,
        "input_provenance": provenance if provenance is not None else [],
    }


def _fresh_provenance():
    return [
        _record("market_close", "2026-11-24", "latest_trading_row",
                "get_verified_market_snapshot"),
        _record("fundamentals", "2026-09-30", "period_end",
                "get_balance_sheet", "2026-09-30"),
    ]


def test_a_blocked_verdict_publishes_review_and_nothing_else():
    update = deterministic_guard_node(_state(provenance=[]))
    assert update == {"final_rating": "REVIEW"}


def test_a_passing_verdict_republishes_the_rated_value():
    update = deterministic_guard_node(_state(provenance=_fresh_provenance()))
    assert update == {"final_rating": "Buy"}


def test_an_unparseable_size_blocks_even_a_canonical_rating():
    update = deterministic_guard_node(
        _state(decision="all in", provenance=_fresh_provenance()))
    assert update == {"final_rating": "REVIEW"}


def test_the_guard_node_sits_between_the_portfolio_manager_and_end():
    setup = GraphSetup(object(), object(), ConditionalLogic(), max_tool_rounds=8)
    graph = setup.setup_graph().compile()
    edges = {(edge.source, edge.target) for edge in graph.get_graph().edges}
    assert ("Portfolio Manager", GUARD_NODE) in edges
    assert (GUARD_NODE, "END") in edges or (GUARD_NODE, "__end__") in edges
    assert GUARD_NODE in graph.get_graph().nodes
