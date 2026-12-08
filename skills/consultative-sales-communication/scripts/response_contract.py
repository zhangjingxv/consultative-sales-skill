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
from datetime import date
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
DEAL_STAGES = {
    "new_inquiry",
    "discovery",
    "technical_validation",
    "commercial_review",
    "commitment",
    "delivery",
    "after_sales",
    "unknown",
}
PURCHASE_PATHS = {"direct", "integrator", "channel", "unknown"}
STAKEHOLDER_ROLES = (
    "user",
    "technical",
    "buyer",
    "payer",
    "acceptor",
    "decision_maker",
)
ICT_SCENARIOS = {
    "new_inquiry",
    "configuration",
    "quote",
    "inventory_delivery",
    "multi_party_channel",
    "service_delivery",
    "after_sales",
    "unknown",
}
DEPENDENCY_KINDS = {"inventory", "logistics", "commercial", "technical"}
DEPENDENCY_STATUSES = {"pending", "provided", "closed", "conflict"}
EVIDENCE_KINDS = {
    "customer_statement",
    "technical",
    "commercial",
    "inventory",
    "delivery",
    "contract",
}
EVIDENCE_STATUSES = {"valid", "expired", "out_of_scope", "conflict"}
AGENT_CAPABILITIES = {
    "request_technical_verification",
    "request_configuration",
    "request_quote_check",
    "request_inventory_check",
    "request_logistics_check",
    "request_contract_review",
    "draft_customer_message",
    "wait",
    "human_review",
}
QUERY_CAPABILITIES = AGENT_CAPABILITIES - {
    "draft_customer_message",
    "wait",
    "human_review",
}
DEPENDENCY_CAPABILITIES = {
    "technical": "request_technical_verification",
    "commercial": "request_quote_check",
    "inventory": "request_inventory_check",
    "logistics": "request_logistics_check",
}
BUSINESS_DRAFT_MODES = {"business_progress", "clarify_one_blocker"}
CAPABILITY_EVIDENCE = {
    "request_technical_verification": [
        "exact_model_or_configuration",
        "compatibility_scope",
        "current_source_ref",
    ],
    "request_configuration": [
        "ict_need",
        "hard_constraints",
        "quantity",
    ],
    "request_quote_check": [
        "configuration",
        "quantity",
        "tax_and_freight_scope",
        "payment_terms",
        "quote_validity",
    ],
    "request_inventory_check": [
        "configuration",
        "quantity",
        "supply_path",
        "checked_at",
    ],
    "request_logistics_check": [
        "destination",
        "quantity",
        "required_arrival",
        "shipping_mode",
    ],
    "request_contract_review": [
        "customer_scope",
        "commercial_terms",
        "approval_authority",
    ],
    "draft_customer_message": ["current_customer_message", "verified_facts"],
    "wait": [],
    "human_review": ["conflict_or_authority_gap"],
}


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
    return _text_list(value, f"customer_understanding.{key}")


def _text_list(value: Any, label: str) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        raise ValueError(f"{label} must be an array of strings")
    return list(dict.fromkeys(item.strip() for item in value if item.strip()))


def _optional_string(value: Any, label: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string or null")
    return value.strip() or None


def _iso_date(value: Any, label: str, *, optional: bool = False) -> date | None:
    if value is None and optional:
        return None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be an ISO date")
    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(f"{label} must use YYYY-MM-DD") from exc


def _normalize_deal_context(raw: Any) -> dict[str, Any]:
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("deal_context must be an object")

    stage = raw.get("stage", "unknown")
    if stage not in DEAL_STAGES:
        raise ValueError(f"deal_context.stage must be one of {sorted(DEAL_STAGES)}")
    purchase_path = raw.get("purchase_path", "unknown")
    if purchase_path not in PURCHASE_PATHS:
        raise ValueError(
            f"deal_context.purchase_path must be one of {sorted(PURCHASE_PATHS)}"
        )

    raw_roles = raw.get("roles", {})
    if not isinstance(raw_roles, dict):
        raise ValueError("deal_context.roles must be an object")
    roles = {}
    for role in STAKEHOLDER_ROLES:
        value = raw_roles.get(role, "unknown")
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"deal_context.roles.{role} must be a non-empty string")
        roles[role] = value.strip()

    return {
        "customer_ref": _optional_string(
            raw.get("customer_ref"), "deal_context.customer_ref"
        ),
        "deal_ref": _optional_string(raw.get("deal_ref"), "deal_context.deal_ref"),
        "stage": stage,
        "purchase_path": purchase_path,
        "roles": roles,
    }


def _normalize_ict_need(raw: Any) -> dict[str, Any]:
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise ValueError("ict_need must be an object")

    scenario = raw.get("scenario", "unknown")
    if scenario not in ICT_SCENARIOS:
        raise ValueError(f"ict_need.scenario must be one of {sorted(ICT_SCENARIOS)}")

    quantity = raw.get("quantity")
    if quantity is not None and (type(quantity) is not int or quantity <= 0):
        raise ValueError("ict_need.quantity must be a positive integer or null")

    return {
        "scenario": scenario,
        "workload": _optional_string(raw.get("workload"), "ict_need.workload"),
        "quantity": quantity,
        "hard_constraints": _text_list(
            raw.get("hard_constraints"), "ict_need.hard_constraints"
        ),
        "delivery_target": _optional_string(
            raw.get("delivery_target"), "ict_need.delivery_target"
        ),
        "service_scope": _optional_string(
            raw.get("service_scope"), "ict_need.service_scope"
        ),
        "unknowns": _text_list(raw.get("unknowns"), "ict_need.unknowns"),
    }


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


def _normalize_evidence(raw: Any, as_of: date | None) -> list[dict[str, Any]]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise ValueError("evidence must be an array")
    if raw and as_of is None:
        raise ValueError("as_of is required when evidence is supplied")

    normalized: list[dict[str, Any]] = []
    seen_refs: set[str] = set()
    for index, item in enumerate(raw):
        label = f"evidence[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{label} must be an object")

        ref = item.get("ref")
        if not isinstance(ref, str) or not ref.strip():
            raise ValueError(f"{label}.ref must be a non-empty string")
        ref = ref.strip()
        if ref in seen_refs:
            raise ValueError(f"evidence ref must be unique: {ref}")
        seen_refs.add(ref)

        kind = item.get("kind")
        if kind not in EVIDENCE_KINDS:
            raise ValueError(f"{label}.kind must be one of {sorted(EVIDENCE_KINDS)}")
        status = item.get("status", "valid")
        if status not in EVIDENCE_STATUSES:
            raise ValueError(f"{label}.status must be one of {sorted(EVIDENCE_STATUSES)}")

        observed_on = _iso_date(item.get("observed_on"), f"{label}.observed_on")
        valid_until = _iso_date(
            item.get("valid_until"), f"{label}.valid_until", optional=True
        )
        if valid_until is not None and valid_until < observed_on:
            raise ValueError(f"{label}.valid_until cannot precede observed_on")
        if as_of is not None and observed_on > as_of:
            raise ValueError(f"{label}.observed_on cannot be after as_of")
        if kind != "customer_statement" and valid_until is None:
            raise ValueError(f"{label}.valid_until is required for {kind} evidence")

        applies_to = item.get("applies_to")
        if not isinstance(applies_to, str) or not applies_to.strip():
            raise ValueError(f"{label}.applies_to must be a non-empty string")

        effective_status = status
        if status == "valid" and valid_until is not None and as_of > valid_until:
            effective_status = "expired"

        normalized.append(
            {
                "ref": ref,
                "kind": kind,
                "observed_on": observed_on.isoformat(),
                "valid_until": valid_until.isoformat() if valid_until else None,
                "applies_to": applies_to.strip(),
                "status": status,
                "effective_status": effective_status,
            }
        )
    return normalized


def _normalize_dependency_item(
    raw: dict[str, Any], *, legacy: bool, index: int | None = None
) -> dict[str, Any]:
    label = "pending_dependency" if legacy else f"pending_dependencies[{index}]"
    if not isinstance(raw, dict):
        raise ValueError(f"{label} must be an object")

    status = raw.get("status", "pending")
    if status not in DEPENDENCY_STATUSES:
        raise ValueError(f"{label}.status must be one of {sorted(DEPENDENCY_STATUSES)}")

    if legacy:
        job_id = None
        kind = None
        relevant_to_current_turn = True
    else:
        job_id = raw.get("job_id")
        if not isinstance(job_id, str) or not job_id.strip():
            raise ValueError(f"{label}.job_id must be a non-empty string")
        job_id = job_id.strip()
        kind = raw.get("kind")
        if kind not in DEPENDENCY_KINDS:
            raise ValueError(f"{label}.kind must be one of {sorted(DEPENDENCY_KINDS)}")
        relevant_to_current_turn = raw.get("relevant_to_current_turn", True)
        if type(relevant_to_current_turn) is not bool:
            raise ValueError(f"{label}.relevant_to_current_turn must be a boolean")

    return {
        "job_id": job_id,
        "kind": kind,
        "owner": raw.get("owner"),
        "feedback_due": raw.get("feedback_due"),
        "announced": raw.get("announced"),
        "status": status,
        "relevant_to_current_turn": relevant_to_current_turn,
    }


def _normalize_dependencies(
    state: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any] | None, bool]:
    legacy = state.get("pending_dependency")
    structured = state.get("pending_dependencies")
    if legacy is not None and structured is not None:
        raise ValueError("use either pending_dependency or pending_dependencies, not both")

    dependencies: list[dict[str, Any]] = []
    if structured is not None:
        if not isinstance(structured, list):
            raise ValueError("pending_dependencies must be an array")
        seen_job_ids: set[str] = set()
        for index, item in enumerate(structured):
            normalized = _normalize_dependency_item(item, legacy=False, index=index)
            if normalized["job_id"] in seen_job_ids:
                raise ValueError(
                    "pending_dependencies job_id must be unique; update the existing item"
                )
            seen_job_ids.add(normalized["job_id"])
            dependencies.append(normalized)
    elif legacy is not None:
        dependencies.append(_normalize_dependency_item(legacy, legacy=True))

    active = [
        item
        for item in dependencies
        if item["status"] in {"pending", "conflict"}
        and item["relevant_to_current_turn"]
    ]
    if not active:
        return dependencies, None, False

    conflict_dependency = next(
        (item for item in active if item["status"] == "conflict"), None
    )
    for item in active:
        owner, due, announced, conflict_owner, conflict_reason = _inspect_dependency(item)
        if conflict_owner is not None:
            item["_normalized_handoff"] = {
                "owner": owner,
                "due": due,
                "announced": announced,
                "conflict_owner": conflict_owner,
                "conflict_reason": conflict_reason,
            }
            if conflict_dependency is None:
                conflict_dependency = item
        else:
            item["_normalized_handoff"] = {
                "owner": owner,
                "due": due,
                "announced": announced,
                "conflict_owner": None,
                "conflict_reason": None,
            }

    representative = conflict_dependency or active[0]
    status_conflict = any(item["status"] == "conflict" for item in active)
    return dependencies, representative, status_conflict


def _normalize_agent_request(raw: Any) -> dict[str, Any] | None:
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise ValueError("agent_request must be an object or null")
    capability = raw.get("capability")
    if capability not in AGENT_CAPABILITIES:
        raise ValueError(
            f"agent_request.capability must be one of {sorted(AGENT_CAPABILITIES)}"
        )
    scope = _optional_string(raw.get("scope"), "agent_request.scope")
    if capability in QUERY_CAPABILITIES and scope is None:
        raise ValueError("agent_request.scope is required for query capabilities")
    return {
        "capability": capability,
        "scope": scope,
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


def _public_dependencies(dependencies: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {key: value for key, value in item.items() if not key.startswith("_")}
        for item in dependencies
    ]


def _evidence_applies(
    item: dict[str, Any], *, deal_context: dict[str, Any], ict_need: dict[str, Any]
) -> bool:
    scope = item["applies_to"].strip().lower()
    if scope in {"*", "all", "global"}:
        return True

    scope_refs = {
        value.lower()
        for value in (
            deal_context.get("deal_ref"),
            ict_need.get("workload"),
        )
        if isinstance(value, str) and value.strip()
    }
    if scope in scope_refs:
        return True
    for prefix, value in (
        ("deal:", deal_context.get("deal_ref")),
        ("workload:", ict_need.get("workload")),
    ):
        if isinstance(value, str) and value.strip() and scope == f"{prefix}{value.strip().lower()}":
            return True
    return False


def _pitch_basis(
    value: dict[str, Any],
    evidence: list[dict[str, Any]],
    *,
    structured: bool,
    deal_context: dict[str, Any],
    ict_need: dict[str, Any],
) -> dict[str, Any]:
    refs = list(value["evidence_refs"])
    if not structured:
        return {
            "status": "unstructured",
            "fit": value["fit"],
            "evidence_refs": refs,
            "evidence_ids": [],
            "reason": "no structured evidence was supplied; retain the legacy evidence gate",
        }
    if not refs:
        return {
            "status": "not_applicable",
            "fit": value["fit"],
            "evidence_refs": [],
            "evidence_ids": [],
            "reason": "no value evidence is claimed on this turn",
        }

    by_ref = {item["ref"]: item for item in evidence}
    matched = [by_ref[ref] for ref in refs if ref in by_ref]
    missing = [ref for ref in refs if ref not in by_ref]
    status_unsuitable = [
        item["ref"]
        for item in matched
        if item["effective_status"] != "valid"
        or item["kind"] not in {"technical", "commercial"}
    ]
    out_of_scope = [
        item["ref"]
        for item in matched
        if not _evidence_applies(item, deal_context=deal_context, ict_need=ict_need)
    ]

    if missing or status_unsuitable or out_of_scope:
        return {
            "status": "blocked",
            "fit": value["fit"],
            "evidence_refs": refs,
            "evidence_ids": [item["ref"] for item in matched],
            "missing_refs": missing,
            "unsuitable_refs": status_unsuitable,
            "out_of_scope_refs": out_of_scope,
            "reason": "current value or fit references missing, expired, conflicting, out-of-scope, or non-value evidence",
        }
    return {
        "status": "allowed",
        "fit": value["fit"],
        "evidence_refs": refs,
        "evidence_ids": [item["ref"] for item in matched],
        "reason": "the current value and fit references resolve to valid in-scope evidence",
    }


def _default_capability(
    *,
    mode: str,
    allow_customer_draft: bool,
    dependency: dict[str, Any] | None,
    feedback_due_reached: bool,
    customer_asked_status: bool,
    ict_need: dict[str, Any],
    understanding: dict[str, Any],
) -> tuple[str, str]:
    if mode == "human_review":
        return "human_review", "a fact, scope, evidence or authority conflict needs a person"

    if mode in {"relationship_connection", "social_only"}:
        return "draft_customer_message", "this mode answers the current turn without a sales query"

    if mode == "acknowledgement_close":
        if allow_customer_draft:
            return (
                "draft_customer_message",
                "the caller requested a bounded acknowledgement without a sales query",
            )
        return "wait", "the acknowledgement closes without a customer draft"

    if dependency is not None:
        dependency_kind = dependency.get("kind") or dependency.get("owner")
        if dependency_kind in DEPENDENCY_CAPABILITIES and (
            feedback_due_reached or customer_asked_status
        ):
            return (
                DEPENDENCY_CAPABILITIES[dependency_kind],
                "the current reply needs an updated result for the tracked item",
            )

    if not allow_customer_draft:
        return "wait", "the contract is waiting for more customer input or an existing check"

    if dependency is not None and not dependency.get("announced"):
        return "draft_customer_message", "the customer needs an honest acknowledgement and feedback time"

    if ict_need["scenario"] in {"new_inquiry", "configuration"} and (
        not ict_need["hard_constraints"] or ict_need["quantity"] is None
    ):
        return "request_configuration", "the ICT requirement is missing a field that changes the option"

    if ict_need["scenario"] == "quote":
        return "request_quote_check", "the customer needs a current commercial quote check"

    if ict_need["scenario"] == "inventory_delivery":
        if ict_need["delivery_target"]:
            return "request_logistics_check", "the current requirement needs arrival and shipping verification"
        return "request_inventory_check", "the current requirement needs a stock and supply-path check"

    value = understanding["value"]
    if (
        understanding["need"]["status"] == "evidence"
        and value["fit"] == "unknown"
        and value["status"] != "conflict"
    ):
        return "request_technical_verification", "need is known but current product fit is not verified"

    return "draft_customer_message", "the turn can be answered from current verified facts"


def _agent_action(
    *,
    result: dict[str, Any],
    requested: dict[str, Any] | None,
    dependency: dict[str, Any] | None,
    ict_need: dict[str, Any],
    understanding: dict[str, Any],
    feedback_due_reached: bool,
    customer_asked_status: bool,
) -> dict[str, Any]:
    requested_is_safe = requested is not None and (
        requested["capability"] == "human_review"
        or (
            requested["capability"] == "wait"
            and result["solvra_decision"] in {"draft", "wait"}
        )
        or (
            requested["capability"] == "draft_customer_message"
            and result["solvra_decision"] == "draft"
            and result["allow_customer_draft"]
        )
        or (
            requested["capability"] in QUERY_CAPABILITIES
            and result["solvra_decision"] == "draft"
            and result["mode"] in BUSINESS_DRAFT_MODES
        )
    )
    if requested is not None and requested_is_safe:
        capability = requested["capability"]
        scope = requested["scope"]
        reason = "the caller requested one bounded capability"
    else:
        capability, reason = _default_capability(
            mode=result["mode"],
            allow_customer_draft=result["allow_customer_draft"],
            dependency=dependency,
            feedback_due_reached=feedback_due_reached,
            customer_asked_status=customer_asked_status,
            ict_need=ict_need,
            understanding=understanding,
        )
        scope = ict_need["workload"] or (
            dependency.get("job_id") if dependency is not None else None
        )
        if requested is not None:
            reason = "the contract's timing or safety state overrides the requested capability"

    is_draft = capability == "draft_customer_message"
    is_passive = capability in {"wait", "human_review"}
    return {
        "capability": capability,
        "scope": scope,
        "reason": reason,
        "required_evidence": CAPABILITY_EVIDENCE[capability],
        "operation_allowed": (
            result["allow_customer_draft"]
            if is_draft
            else is_passive
        ),
        "authorization_required": not is_draft and not is_passive,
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

    input_conflict = _require_bool(state, "state_conflict")
    understanding = _normalize_understanding(state.get("customer_understanding"))
    deal_context = _normalize_deal_context(state.get("deal_context"))
    ict_need = _normalize_ict_need(state.get("ict_need"))
    as_of = (
        _iso_date(state.get("as_of"), "as_of", optional=True)
        if state.get("as_of") is not None
        else None
    )
    evidence_supplied = "evidence" in state
    ict_context_supplied = (
        state.get("deal_context") is not None or state.get("ict_need") is not None
    )
    evidence = _normalize_evidence(state.get("evidence"), as_of)
    dependencies, dependency, dependency_status_conflict = _normalize_dependencies(state)
    agent_request = _normalize_agent_request(state.get("agent_request"))

    pitch_basis = _pitch_basis(
        understanding["value"],
        evidence,
        structured=evidence_supplied or ict_context_supplied,
        deal_context=deal_context,
        ict_need=ict_need,
    )
    evidence_conflict = (
        evidence_supplied
        and understanding["value"]["status"] == "evidence"
        and pitch_basis["status"] == "blocked"
    )

    effective_state = dict(state)
    effective_state["state_conflict"] = (
        input_conflict or dependency_status_conflict or evidence_conflict
    )
    effective_state["pending_dependency"] = dependency
    effective_state.pop("pending_dependencies", None)

    result = _normalize_turn_decision(
        effective_state,
        understanding,
        ict_need=ict_need,
        deal_context=deal_context,
    )
    result["customer_understanding"] = understanding
    result["deal_context"] = deal_context
    result["ict_need"] = ict_need
    result["evidence"] = evidence
    result["pending_dependencies"] = _public_dependencies(dependencies)
    result["pitch_basis"] = pitch_basis
    if result["allow_pitch"] and pitch_basis["status"] == "blocked":
        result["allow_pitch"] = False
    result["next_agent_action"] = _agent_action(
        result=result,
        requested=agent_request,
        dependency=dependency,
        ict_need=ict_need,
        understanding=understanding,
        feedback_due_reached=_require_bool(state, "feedback_due_reached"),
        customer_asked_status=_require_bool(state, "customer_asked_status"),
    )
    return result


def _normalize_turn_decision(
    state: dict[str, Any],
    understanding: dict[str, Any],
    *,
    ict_need: dict[str, Any],
    deal_context: dict[str, Any],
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

    service_scope = (
        ict_need["scenario"] in {"service_delivery", "after_sales"}
        or deal_context["stage"] in {"delivery", "after_sales"}
    )
    current_service_obligation = (
        kind == "business"
        and (
            customer_asked_status
            or feedback_due_reached
            or (
                service_scope
                and (
                    latest_request_supersedes
                    or missing_decisive_fact
                    or next_action_needed
                )
            )
        )
    )

    if customer_refused and not current_service_obligation:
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

    has_current_business_issue = (
        latest_request_supersedes
        or missing_decisive_fact
        or next_action_needed
    )

    if (
        kind == "acknowledgement"
        and not optional_reply_requested
        and not has_current_business_issue
    ):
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

    if kind == "acknowledgement" and not has_current_business_issue:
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
