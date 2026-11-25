"""The graph node that puts the deterministic guard in front of every decision.

The checks live in ``guard``, ``sizing`` and ``freshness``; this module only
makes the decision layer call them. It is the wiring required by FR-05: the
Portfolio Manager's rating is a *proposal* until this node has judged it.

A failed gate publishes ``REVIEW`` and never a tradeable tier. Passing keeps the
rating the Portfolio Manager published, unchanged. The node is plain code: no
model call, no I/O, and it writes only ``final_rating`` back into the state.
"""

from __future__ import annotations

import logging
from typing import Any

from .deterministic_guard import evaluate_guard

logger = logging.getLogger(__name__)

GUARD_NODE = "Deterministic Guard"


def deterministic_guard_node(state: Any) -> dict[str, str]:
    """Judge the finished run and publish the rating the gate allows.

    ``evaluate_guard`` reads ``final_rating``, ``final_trade_decision``,
    ``trade_date`` and ``input_provenance`` from the state and returns a frozen
    result; this node turns that result into the single state update LangGraph
    accepts. A blocked run publishes ``REVIEW``; a passing run republishes the
    rating it judged, so an absent or unexpected value never becomes tradeable.
    """
    result = evaluate_guard(state)
    if not result.passed:
        logger.warning("deterministic guard blocked the decision: %s", result.final_rating)
    return {"final_rating": result.final_rating}
