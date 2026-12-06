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
UNDERSTANDING_STATUSES = {"evidence", "hypothesis", "unknown", "conflict"}
UNDERSTANDING_DIMENSIONS = ("value", "need", "trust")
VALUE_FIT_STATUSES = {"fit", "partial", "mismatch", "unknown"}
MEMORY_REQUIRED_FIELDS = (
    "statement",
    "source_ref",
    "observed_on",
    "use_scope",
    "valid_until",
    "visibility",
)


def _require_bool(state: dict[str, Any], key: str) -> bool:
    if key not in state:
        raise ValueError(f"{key} is required")
    value = state[key]
    if type(value) is not bool:
        raise ValueError(f"{key} must be a boolean")
    return value


def _optional_text(value: Any, key: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"customer_understanding.{key} must be a string or null")
    stripped = value.strip()
    return stripped or None


def _string_list(value: Any, key: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(f"customer_understanding.{key} must be an array of strings")
    return list(dict.fromkeys(item.strip() for item in value if item.strip()))


def _normalize_dimension(name: str, raw: Any) -> dict[str, Any]:
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError(f"customer_understanding.{name} must be an object")

    status = raw.get("status", "unknown")
    if status not in UNDERSTANDING_STATUSES:
        raise ValueError(
            f"customer_understanding.{name}.status must be one of "
            f"{sorted(UNDERSTANDING_STATUSES)}"
        )

    statement = raw.get("statement", "")
    if not isinstance(statement, str):
        raise ValueError(f"customer_understanding.{name}.statement must be a string")
    statement = statement.strip()
    if status != "unknown" and not statement:
        raise ValueError(
            f"customer_understanding.{name}.statement is required unless status is unknown"
        )

    evidence_refs = _string_list(
        raw.get("evidence_refs"), f"{name}.evidence_refs"
    )
    if status == "evidence" and not evidence_refs:
        raise ValueError(
            f"customer_understanding.{name}.evidence_refs is required for evidence"
        )

    normalized = {
        "status": status,
        "statement": statement,
        "evidence_refs": evidence_refs,
    }
    if name == "value":
        fit = raw.get("fit", "unknown")
        if fit not in VALUE_FIT_STATUSES:
            raise ValueError(
                "customer_understanding.value.fit must be one of "
                f"{sorted(VALUE_FIT_STATUSES)}"
            )
        if status == "unknown" and fit != "unknown":
            raise ValueError(
                "customer_understanding.value.fit cannot be known when value status is unknown"
            )
        normalized["fit"] = fit
    return normalized


def _normalize_memory_candidate(raw: Any) -> dict[str, Any] | None:
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("customer_understanding.memory_candidate must be an object or null")

    normalized: dict[str, Any] = {}
    missing_fields: list[str] = []
    for field in MEMORY_REQUIRED_FIELDS:
        value = raw.get(field)
        if value is None or (isinstance(value, str) and not value.strip()):
            normalized[field] = ""
            missing_fields.append(field)
            continue
        if not isinstance(value, str):
            raise ValueError(
                f"customer_understanding.memory_candidate.{field} must be a string"
            )
        normalized[field] = value.strip()

    reuse_allowed = raw.get("reuse_allowed", False)
    if type(reuse_allowed) is not bool:
        raise ValueError(
            "customer_understanding.memory_candidate.reuse_allowed must be a boolean"
        )

    metadata_complete = not missing_fields
    if metadata_complete and reuse_allowed:
        status = "reusable"
        recall_rule = (
            "Reference only when directly relevant; never imply a shared experience"
        )
    elif metadata_complete:
        status = "metadata_complete"
        recall_rule = (
            "Do not claim prior memory until current date, scope, purpose, and visibility pass"
        )
    else:
        status = "pending_confirmation"
        recall_rule = "Do not claim prior memory; ask or leave the detail unknown"

    return {
        **normalized,
        "status": status,
        "missing_fields": missing_fields,
        "metadata_complete": metadata_complete,
        "reuse_allowed": reuse_allowed,
        "recall_rule": recall_rule,
    }


def _normalize_understanding(raw: Any) -> dict[str, Any]:
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("customer_understanding must be an object")

    dimensions = {
        name: _normalize_dimension(name, raw.get(name))
        for name in UNDERSTANDING_DIMENSIONS
    }
    conflicts = _string_list(raw.get("conflicts"), "conflicts")
    for name, dimension in dimensions.items():
        if dimension["status"] == "conflict":
            conflicts.append(f"{name} evidence conflicts")

    return {
        "observed_customer_fact": _optional_text(
            raw.get("observed_customer_fact"), "observed_customer_fact"
        ),
        "relationship_signal": _optional_text(
            raw.get("relationship_signal"), "relationship_signal"
        ),
        **dimensions,
        "unknowns": _string_list(raw.get("unknowns"), "unknowns"),
        "conflicts": list(dict.fromkeys(conflicts)),
        "next_relationship_action": _optional_text(
            raw.get("next_relationship_action"), "next_relationship_action"
        ),
        "memory_candidate": _normalize_memory_candidate(raw.get("memory_candidate")),
    }


def _inspect_dependency(
    dependency: dict[str, Any] | None,
) -> tuple[str | None, str | None, bool | None, str | None, str | None]:
    """Validate pending-check metadata without dropping accountability.

    The first three values are safe handoff metadata to carry into an unrelated
    current-turn result. The last two describe a responsibility conflict that
    must become human review before any customer-ready draft is allowed.
    """

    if dependency is None:
        return None, None, None, None, None

    owner = dependency.get("owner")
    if owner not in HANDOFF_OWNERS:
        return (
            None,
            None,
            None,
            "account_owner",
            "a verification is pending without an accountable owner",
        )

    feedback_due = dependency.get("feedback_due")
    if not isinstance(feedback_due, str) or not feedback_due.strip():
        return (
            owner,
            None,
            None,
            owner,
            "a pending verification has no accountable feedback time",
        )

    announced = _require_bool(dependency, "announced")
    return owner, feedback_due.strip(), announced, None, None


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


def _can_present_product(kind: str, understanding: dict[str, Any]) -> bool:
    """Allow value explanation only when both need and fit are evidence-backed.

    This flag permits presenting a relevant product or trade-off; it does not
    authorize a purchase claim, pressure, inventory promise, price, or send.
    """

    if kind != "business":
        return False
    need = understanding["need"]
    value = understanding["value"]
    return (
        need["status"] == "evidence"
        and value["status"] == "evidence"
        and value["fit"] in {"fit", "partial"}
    )


def normalize_decision(state: dict[str, Any]) -> dict[str, Any]:
    """Normalize one turn while preserving a typed customer-understanding view."""

    if not isinstance(state, dict):
        raise ValueError("state must be an object")

    understanding = _normalize_understanding(state.get("customer_understanding"))
    result = _normalize_turn_decision(state, understanding)
    result["customer_understanding"] = understanding
    return result


def _normalize_turn_decision(
    state: dict[str, Any], understanding: dict[str, Any]
) -> dict[str, Any]:
    """Return one internal decision from explicit, observable conversation state.

    Precedence is intentional: safety and timing gates run before deciding what
    the reply should accomplish. A pending dependency without an accountable
    owner is a review result, not a reason to emit a generic "I will check".
    """

    state_conflict = _require_bool(state, "state_conflict") or bool(
        understanding["conflicts"]
    )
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

    dependency = state.get("pending_dependency")
    if dependency is not None and not isinstance(dependency, dict):
        raise ValueError("pending_dependency must be an object or null")
    (
        dependency_owner,
        dependency_due,
        dependency_announced,
        dependency_conflict_owner,
        dependency_conflict_reason,
    ) = _inspect_dependency(dependency)

    if state_conflict:
        return _result(
            timing="human_review",
            mode="human_review",
            solvra_decision="review",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner=dependency_owner or "account_owner",
            handoff_due=dependency_due,
            reason="object, fact, scope or authority conflict",
        )

    if customer_refused:
        if dependency_conflict_owner is not None:
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner=dependency_conflict_owner,
                reason=dependency_conflict_reason or "pending verification is inconsistent",
            )
        return _result(
            timing="close_no_reply",
            mode="acknowledgement_close",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="the current sales push is refused",
        )

    if more_parts_expected:
        if dependency_conflict_owner is not None:
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner=dependency_conflict_owner,
                reason=dependency_conflict_reason or "pending verification is inconsistent",
            )
        return _result(
            timing="wait_for_more_parts",
            mode="wait_for_customer",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="the customer announced additional material for this turn",
        )

    status_or_checkpoint_due = customer_asked_status or feedback_due_reached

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
        if dependency_conflict_owner is not None:
            return _result(
                timing="human_review",
                mode="human_review",
                solvra_decision="review",
                allow_customer_draft=False,
                next_step_count=0,
                handoff_owner=dependency_conflict_owner,
                reason=dependency_conflict_reason or "pending verification is inconsistent",
            )
        if not dependency_announced:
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
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="report the verified current status at the requested or agreed checkpoint",
        )

    if dependency_conflict_owner is not None:
        return _result(
            timing="human_review",
            mode="human_review",
            solvra_decision="review",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner=dependency_conflict_owner,
            reason=dependency_conflict_reason or "pending verification is inconsistent",
        )

    if kind in {"relationship", "social"}:
        return _result(
            timing="send_now",
            mode="relationship_connection" if kind == "relationship" else "social_only",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=0,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="answer the current relationship or social turn without a sales pivot",
        )

    if kind == "acknowledgement" and not optional_reply_requested:
        return _result(
            timing="close_no_reply",
            mode="acknowledgement_close",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="pure acknowledgement with no new issue or obligation",
        )

    if kind == "acknowledgement":
        return _result(
            timing="send_now",
            mode="acknowledgement_close",
            solvra_decision="draft",
            allow_customer_draft=True,
            next_step_count=0,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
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
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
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
            allow_pitch=_can_present_product(kind, understanding),
            next_step_count=1,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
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
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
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
            allow_pitch=_can_present_product(kind, understanding),
            next_step_count=1,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="the current blocker is closed and one concrete next step is available",
        )

    if latest_request_supersedes:
        return _result(
            timing="send_now",
            mode="business_progress",
            solvra_decision="draft",
            allow_customer_draft=True,
            allow_pitch=_can_present_product(kind, understanding),
            next_step_count=0,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="answer the latest request without repeating the earlier fragment",
        )

    if dependency is not None:
        if not dependency_announced:
            return _result(
                timing="send_now",
                mode="business_progress",
                solvra_decision="draft",
                allow_customer_draft=True,
                next_step_count=1,
                handoff_owner=dependency_owner,
                handoff_due=dependency_due,
                reason="acknowledge the request and announce the accountable check and feedback time",
            )
        return _result(
            timing="wait_for_dependency",
            mode="wait_for_customer",
            solvra_decision="wait",
            allow_customer_draft=False,
            next_step_count=0,
            handoff_owner=dependency_owner,
            handoff_due=dependency_due,
            reason="continue the existing check; do not repeat the promise",
        )

    return _result(
        timing="send_now",
        mode="business_progress",
        solvra_decision="draft",
        allow_customer_draft=True,
        allow_pitch=_can_present_product(kind, understanding),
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
