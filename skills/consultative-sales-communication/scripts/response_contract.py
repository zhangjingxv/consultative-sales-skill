#!/usr/bin/env python3
"""Normalize a relationship-sales turn into a draft/wait/review result.

This is a dependency-free contract normalizer, not a classifier. The caller
must supply observable flags instead of expecting this module to infer hidden
intent, read private data, or override factual and send gates. Solvra and
other runtimes may adapt the result without changing send authority.
"""

from __future__ import annotations

import json
import sys
from typing import Any


TURN_KINDS = {"business", "relationship", "social", "acknowledgement"}
HANDOFF_OWNERS = {"inventory", "logistics", "commercial", "technical", "account_owner"}
ACTION_OWNERS = {"self", "customer", "third_party", "none"}


def _require_bool(state: dict[str, Any], key: str) -> bool:
    if key not in state:
        raise ValueError(f"{key} is required")
    value = state[key]
    if type(value) is not bool:
        raise ValueError(f"{key} must be a boolean")
    return value


def _result(
    *,
    timing: str,
    mode: str,
    solvra_decision: str,
    allow_customer_draft: bool,
    next_step_count: int,
    allow_pitch: bool = False,
    handoff_owner: str | None = None,
    handoff_due: str | None = None,
    reason: str,
) -> dict[str, Any]:
    return {
        "timing": timing,
        "mode": mode,
        "solvra_decision": solvra_decision,
        "allow_customer_draft": allow_customer_draft,
        "allow_pitch": allow_pitch,
        "next_step_count": next_step_count,
        "handoff_owner": handoff_owner,
        "handoff_due": handoff_due,
        "send_authority": "unchanged",
        "reason": reason,
    }


def normalize_decision(state: dict[str, Any]) -> dict[str, Any]:
    """Return one internal decision from explicit, observable conversation state.

    Precedence is intentional: safety and timing gates run before deciding what
    the reply should accomplish. A pending dependency without an accountable
    owner is a review result, not a reason to emit a generic "I will check".
    """

    if not isinstance(state, dict):
        raise ValueError("state must be an object")

    state_conflict = _require_bool(state, "state_conflict")
    customer_refused = _require_bool(state, "customer_refused")
    more_parts_expected = _require_bool(state, "more_parts_expected")
    optional_reply_requested = _require_bool(state, "optional_reply_requested")
    latest_request_supersedes = _require_bool(state, "latest_request_supersedes")
    customer_asked_status = _require_bool(state, "customer_asked_status")
    feedback_due_reached = _require_bool(state, "feedback_due_reached")
    missing_decisive_fact = _require_bool(state, "missing_decisive_fact")
    next_action_needed = _require_bool(state, "next_action_needed")

    kind = state.get("turn_kind")
    if kind not in TURN_KINDS:
        raise ValueError(f"turn_kind must be one of {sorted(TURN_KINDS)}")

    if state_conflict:
        return _result(
            timing="human_review",
            mode="human_review",
            solvra_decision="review",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner="account_owner",
            reason="object, fact, scope or authority conflict",
        )

    if customer_refused:
        return _result(
            timing="close_no_reply",
            mode="acknowledgement_close",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            reason="the current sales push is refused",
        )

    if more_parts_expected:
        return _result(
            timing="wait_for_more_parts",
            mode="wait_for_customer",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            reason="the customer announced additional material for this turn",
        )

    status_or_checkpoint_due = customer_asked_status or feedback_due_reached
    dependency = state.get("pending_dependency")
    if dependency is not None and not isinstance(dependency, dict):
        raise ValueError("pending_dependency must be an object or null")

    if status_or_checkpoint_due:
        if dependency is None:
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner="account_owner",
                reason="status or checkpoint state has no tracked pending dependency",
            )
        owner = dependency.get("owner")
        if owner not in HANDOFF_OWNERS:
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner="account_owner",
                reason="a verification is pending without an accountable owner",
            )
        feedback_due = dependency.get("feedback_due")
        if not isinstance(feedback_due, str) or not feedback_due.strip():
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner=owner,
                reason="a pending verification has no accountable feedback time",
            )
        if not _require_bool(dependency, "announced"):
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner="account_owner",
                reason="status or checkpoint state conflicts with an undisclosed pending check",
            )
        return _result(
            timing="send_now",
            mode="business_progress",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=0,
            handoff_owner=owner,
            handoff_due=feedback_due.strip(),
            reason="report the verified current status at the requested or agreed checkpoint",
        )

    if kind in {"relationship", "social"}:
        return _result(
            timing="send_now",
            mode="relationship_connection" if kind == "relationship" else "social_only",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=0,
            reason="answer the current relationship or social turn without a sales pivot",
        )

    if kind == "acknowledgement" and not optional_reply_requested:
        return _result(
            timing="close_no_reply",
            mode="acknowledgement_close",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            reason="pure acknowledgement with no new issue or obligation",
        )

    if kind == "acknowledgement":
        return _result(
            timing="send_now",
            mode="acknowledgement_close",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=0,
            reason="acknowledge the explicit reply request without repeating an unrelated pending check",
        )

    if latest_request_supersedes and missing_decisive_fact:
        action_owner = state.get("action_owner", "customer")
        if action_owner not in ACTION_OWNERS - {"none"}:
            raise ValueError("a decisive clarification requires an action owner")
        return _result(
            timing="send_now",
            mode="clarify_one_blocker",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=1,
            reason="one missing fact determines the next commercial step",
        )

    if latest_request_supersedes and next_action_needed:
        action_owner = state.get("action_owner")
        if action_owner not in ACTION_OWNERS - {"none"}:
            raise ValueError("a business next step requires an action owner")
        return _result(
            timing="send_now",
            mode="business_progress",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=1,
            reason="the current blocker is closed and one concrete next step is available",
        )

    if missing_decisive_fact:
        action_owner = state.get("action_owner", "customer")
        if action_owner not in ACTION_OWNERS - {"none"}:
            raise ValueError("a decisive clarification requires an action owner")
        return _result(
            timing="send_now",
            mode="clarify_one_blocker",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=1,
            reason="one missing fact determines the next commercial step",
        )

    if next_action_needed:
        action_owner = state.get("action_owner")
        if action_owner not in ACTION_OWNERS - {"none"}:
            raise ValueError("a business next step requires an action owner")
        return _result(
            timing="send_now",
            mode="business_progress",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=1,
            reason="the current blocker is closed and one concrete next step is available",
        )

    if latest_request_supersedes:
        return _result(
            timing="send_now",
            mode="business_progress",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=0,
            reason="answer the latest request without repeating the earlier fragment",
        )

    if dependency is not None:
        owner = dependency.get("owner")
        if owner not in HANDOFF_OWNERS:
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner="account_owner",
                reason="a verification is pending without an accountable owner",
            )
        feedback_due = dependency.get("feedback_due")
        if not isinstance(feedback_due, str) or not feedback_due.strip():
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner=owner,
                reason="a pending verification has no accountable feedback time",
            )
        announced = _require_bool(dependency, "announced")
        if not announced:
            return _result(
                timing="send_now",
                mode="business_progress",
                solvra_decision="draft",
                allow_customer_draft=True,
                next_step_count=1,
                handoff_owner=owner,
                handoff_due=feedback_due.strip(),
                reason="acknowledge the request and announce the accountable check and feedback time",
            )
        return _result(
            timing="wait_for_dependency",
            mode="wait_for_customer",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner=owner,
            handoff_due=feedback_due.strip(),
            reason="continue the existing check; do not repeat the promise",
        )

    return _result(
        timing="send_now",
        mode="business_progress",
        solvra_decision="draft",
        allow_customer_draft=True,
        next_step_count=0,
        reason="answer the current business question without adding pressure",
    )


def main() -> int:
    try:
        state = json.load(sys.stdin)
        result = normalize_decision(state)
    except (json.JSONDecodeError, ValueError) as exc:
        print(f"invalid decision state: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
