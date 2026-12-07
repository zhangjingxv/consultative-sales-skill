# Agent Capability Contract

This Skill judges the customer's latest turn, organizes project facts, selects one next action, and shapes communication. It is not a pricing engine, ERP, inventory or logistics system, contract system, or message sender.

Every capability request keeps three separations:

- **customer-visible text** from **internal capability requests**;
- **query completion** from **accepted evidence**;
- **accepted evidence** from **send or commercial authority**.

`next_agent_action` in `response_contract.py` returns one allowlisted capability. A caller may request a capability, but reply timing and safety take precedence when the customer is still adding parts, the contract should wait, or a person must review; a query request cannot override those states. No successful query changes `send_authority=unchanged`.

## Freeze facts before requesting

A capability request should identify:

- the current opportunity and customer reference;
- buying path and known roles;
- ICT scenario, workload, quantity, hard constraints, delivery target, and service scope;
- confirmed customer statements and evidence;
- remaining unknowns;
- why the request changes the next step now.

When a decisive fact is missing, use one minimal clarification instead of sending incomplete input downstream.

Supplying either `deal_context` or `ict_need` activates the structured factual gate: a value statement must cite current, unexpired evidence from this turn's `evidence`. Omitting `evidence` no longer falls back to the older permissive path. Every query capability except `draft_customer_message`, `wait`, and `human_review` requires a non-empty `scope`.

## Nine capabilities

| Capability | Request when | Minimum evidence | Real system or authority | Evidence returned | On failure |
|---|---|---|---|---|---|
| `request_technical_verification` | need is confirmed but exact fit or compatibility is unknown | exact model/configuration, compatibility scope, current source reference | authorized technical source or verification system | `technical` evidence with source, observed date, validity, and scope | conflict, expiry, or access failure becomes `human_review` |
| `request_configuration` | a new-inquiry or configuration turn lacks a fact that changes the option | `ict_need`, hard constraints, positive quantity | configurator, product catalog, or authorized configuration specialist | candidate configuration; accepted only after review | do not guess through model, quantity, or constraint conflict |
| `request_quote_check` | current price, tax, freight, payment terms, or validity is needed | exact configuration, quantity, tax/freight scope, payment terms, validity | pricing engine, current price source, approver, or commercial authority | `commercial` evidence with time and scope | historical price, missing approval, or conflicting scope cannot become a firm quote |
| `request_inventory_check` | customer asks availability or the option needs a supply-path check | exact configuration, quantity, supply path, check time | inventory system or authorized inventory owner | `inventory` evidence with check time and scope | “available” without model, quantity, path, and time remains unknown |
| `request_logistics_check` | arrival, destination, or shipping mode matters | destination, quantity, required arrival, shipping mode | logistics system or authorized logistics owner | `delivery` evidence distinguishing available, in transit, and received | averages and verbal upstream claims are not customer commitments |
| `request_contract_review` | contract, signature, payment, acceptance, or terms are in scope | customer scope, commercial terms, approval authority | contract system, legal reviewer, or named approver | term status and open issues as `contract` evidence | party, authority, or term conflict stops automatic progress |
| `draft_customer_message` | timing is appropriate and current facts support a reply | latest customer message, verified facts, one primary next step | no query authority; sending remains separate | customer-facing draft with unknowns preserved | any factual conflict or ambiguous send authority keeps it internal |
| `wait` | the customer is still adding parts, a check has no update, or no response is needed | reason to wait | no operation authority needed | no conclusion and no repeated promise; pending state remains | re-evaluate on a new issue, checkpoint, or evidence |
| `human_review` | object, fact, scope, authority, price, or responsibility conflicts | conflict or authority gap | named human owner | human-confirmed result may return as new sourced evidence | no customer-ready text and no automatic retry or send |

## Evidence return format

An external result does not become “confirmed” by itself. Normalize it before the factual gate decides whether the current turn may use it:

```text
ref: unique evidence reference
kind: technical | commercial | inventory | delivery | contract | customer_statement
observed_on: YYYY-MM-DD
valid_until: YYYY-MM-DD; required for every kind except customer_statement
applies_to: opportunity, workload, or explicit scope
status: valid | expired | out_of_scope | conflict
```

Evidence cannot be current when `observed_on` is later than `as_of`, when `valid_until` precedes `observed_on`, or when a query result has passed `valid_until`. If `valid_until` precedes the current `as_of`, valid evidence becomes effectively expired. A value statement may open only when all of these hold:

1. the need is current evidence;
2. the product value is current evidence;
3. the evidence scope matches this opportunity or workload;
4. fit is `fit` or `partial`;
5. no evidence is expired, out of scope, or conflicting.

`allow_pitch=true` permits explaining relevant value and trade-offs. It does not authorize a price, stock claim, delivery date, purchase commitment, or send.

## Typical flows

### New inquiry

The customer states a workload and approximate quantity but not the exact compatibility boundary. The contract should return `request_configuration` because a fact that changes the option is missing. It must not draft a price or claim “fully compatible.”

### Inventory or delivery chase

Every tracked item keeps a `job_id`, kind, accountable owner, feedback time, and whether the customer was told. On a first chase, acknowledge first. On a direct status question or reached checkpoint, request the relevant inventory or logistics check. Ordinary waiting with no new result does not repeat “I am checking.”

### Expired or out-of-scope evidence

An old quote, inventory screenshot, or compatibility result from another project cannot support the current value, price, or promise even if it was true then. The gate blocks the claim rather than dressing it up as “just a reference.”

### No permission or conflict

An unavailable system, missing query authority, contradictory model evidence, or absent owner/feedback time goes to `human_review`. If a query times out or receipt is unknown, retain the task identifier, inspect the receipt, and do not automatically resend.

## Sending boundary

- `draft_customer_message` only drafts; `operation_allowed` still follows `allow_customer_draft`.
- `send_authority` is always `unchanged`.
- Query capabilities require a non-empty scope and real system authority, and return `authorization_required=true`.
- `wait` and `human_review` require no operation authority, but do not authorize sending.
- One query or one reply applies only to its current scope. It never expands into bulk outreach, continuous monitoring, or authorization for later multi-bubble sends.

## Recommended Solvra sequence

The caller should compose the workflow instead of letting the Agent skip steps:

```text
relationship and timing judgment
  → freeze ICT opportunity facts
  → request one allowlisted capability
  → normalize the system result as evidence with validity and scope
  → run the factual gate again
  → draft or refuse a customer-visible reply
  → wait for separate send authority and receipt
```

This is the division of labor: the Skill makes the next step evidence-backed and bounded; the Agent executes a real query only with current authority. Neither may turn “we checked” into “we promised” or “we sent.”
