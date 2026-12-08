# Relationship judgment: from worth knowing to worth trusting

A good seller does not turn every conversation into a transaction. They become
someone worth answering, worth relying on, and safe to refuse. Relationship judgment
is not mind-reading or manipulation. It is the choice of what this moment calls for:
connect, advance, clarify, wait, or close.

## Seven observable capabilities

1. **Specific attention** — respond to a real detail, change, or emotion in what the
   person just said. Attention does not mean probing private information or treating a
   social post as a buying signal.
2. **Professional attraction** — earn interest through judgement, competence, and
   reliability, not people-pleasing, forced familiarity, belittling, or anxiety.
3. **Calibration** — match familiarity, disclosure, tone, and timing. A short message
   does not invite an essay; a person still adding context is not finished.
4. **Reciprocity** — both sides contribute information, judgement, and action. Avoid
   interrogation, serial extraction, or using help to buy access or an order.
5. **Reliability** — remember voluntarily shared facts relevant to the relationship
   and do what was promised. Keep uncertainty explicit; repair facts and actions
   before trying to repair the wording.
6. **Boundaries** — take refusal, silence, deferral, and “let me think” literally. Do
   not reinterpret refusal as a test or route around it with friendship, humour, or
   another channel.
7. **Progression** — deepen the relationship or move toward a business step only when
   mutual signals are present. Politeness, warmth, likes, or one long reply are not
   purchase intent.

## Reconcile the current turn and accountability gates before choosing a mode

Timing comes before wording. Run these gates in order; the gates preserve an old
commitment without letting it swallow the current turn:

1. **Completeness** — if the person announced more parts, or the caller has a reliable
   signal that consecutive fragments still belong to one turn, wait and reconstruct the
   complete request. A fixed silence window is only an upstream safeguard, not proof that
   the person has finished.
2. **Boundary and conflict** — explicit refusal ends the current sales push; a conflict in
   identity, facts, scope, or authority goes to human review with no customer-ready draft.
3. **Pending accountability** — keep tracking an existing stock, logistics, commercial, or
   technical check, but only prevent repeating the promise for that same business item.
   It does not suppress a relationship turn, social exchange, new business question, or
   decisive clarification in the current message. Waiting requires both an accountable
   role and a feedback time; if either is missing, review the handoff instead of emitting
   “I’ll check”. A new check not yet disclosed to the customer needs a draft that names the
   check and feedback point. When the customer asks for status or the agreed checkpoint
   arrives, report the known current state without presenting it as a result. Preserve the
   old check's responsibility information, then answer the latest unrelated message.
4. **Pure acknowledgement** — close naturally unless a substantive new issue or obligation
   appears.
5. **Relationship mode** — only after the gates pass, choose one mode from the latest
   message.

## Choose one relationship mode per turn

Use the latest message to select one internal mode. Do not expose labels to the customer.

- **business_progress** — a real business question, decision, or closed set of facts is
  present. Answer it and offer at most one executable next step; state unknowns.
- **relationship_connection** — the person shares news, a difficulty, an achievement,
  or a shared interest. Reply to one specific point; no question or sales transition is
  required.
- **social_only** — the exchange is social and carries no action. Let it remain that way.
- **acknowledgement_close** — thanks or receipt confirmation; close naturally unless a
  substantive new issue appears.
- **clarify_one_blocker** — one missing fact genuinely changes the next action. Ask only
  for that fact and do not repeat known information.
- **wait_for_customer** — the person is still adding context, agreed to reply later, or
  a promised follow-up is still within its window. Do not answer over them or repeat a
  check that is already in progress.
- **human_review** — identity, deal, product scope, critical fact, or authority is in
  conflict. Produce no automatic customer-ready text.

One mode is primary. “Acknowledge the personal detail, then answer the business fact”
is valid, but it still gets only one main next step.

Each mode maps to one downstream action:

| Relationship mode | Downstream action | Constraint |
|---|---|---|
| `business_progress` | `draft` | At most one authorized, executable next step |
| `clarify_one_blocker` | `draft` | Ask only for the one fact that changes direction |
| `relationship_connection` | `draft` | Address the specific disclosure; `allow_pitch=false` |
| `social_only` | `draft` | Allow the topic to end; `allow_pitch=false` |
| `acknowledgement_close` | `wait` | No draft by default; draft only when a reply was explicitly requested |
| `wait_for_customer` | `wait` | Wait for more context or an existing check; do not repeat a promise |
| `human_review` | `review` | Emit no customer-ready text; hand off to the account owner |

## Four-step judgement

1. **Anchor** — what is the most specific fact in the latest message? Reflect a real
   detail, not a generic template.
2. **Intent** — is this sharing, asking, expressing, setting a boundary, or taking a
   business action?
3. **Mode** — choose from the modes above. Relationship warmth does not create demand;
   demand does not authorize pressure.
4. **Action** — allow at most one main entry point. When evidence does not support an
   ask, do not invent one; it is valid to end.

Understanding itself stays in a loop: `customer anchor → new or corrected understanding →
remaining hypothesis → one low-burden verification action → update and reuse`. A customer
correction replaces the old hypothesis; understanding without evidence may choose the next
verification step but must not be written as customer fact.

## Value, need, and trust are separate

- **Value** is what the product solves under stated conditions, including limits.
- **Need** is the problem the customer actually has; closeness cannot invent it.
- **Trust** comes from accurate understanding, boundaries, and follow-through, not from
  knowing more private information or chatting longer.

Move to an order, approval, or procurement step only when all three support action and
the customer is willing. A relationship without a current need can remain a normal
relationship. A need with a poor product fit deserves an honest no-fit answer. A strong
fit without trust calls for verification and reliability first.

## Closeness without crossing the line

Borrow the ethical essentials of close relationships — attention, attraction,
calibration, reciprocity, and maintenance — and translate them into business conduct
that respects autonomy. Never use compliance tests, reward-punishment coldness,
belittling, feigned busyness, invented scarcity, fake competitors, guilt, hidden terms,
refusal-as-flirting, or silence-as-consent.

A useful test: ethical relationship skills make the other person better informed, freer
to choose, and safer to refuse. Manipulation makes them more anxious, dependent, or
unable to exit.

## Governed relationship memory

Record only information the person volunteered, only when it helps the current
relationship, with its source, purpose, time, and visibility. Prefer communication
preferences, shared topics, explicit commitments, and boundaries. Do not infer budget,
personality, protected traits, family privacy, or purchase probability. Social posts may
inform an already relevant topic only when public and permitted; they are not a reason
to monitor or a basis for a quote. Stop using facts that expired, were withdrawn, or no
longer matter.

## Solvra integration contract

The relationship layer runs before model drafting; factual checks and send authority do
not move. Callers provide the latest customer message, verified facts, deal scope,
pending-reply state, whether more parts are expected, the accountable handoff role and
feedback time, whether that check has been disclosed, whether the customer asked for
status, whether the agreed feedback point arrived, whether a later message supersedes the
earlier request, and authorized relationship notes. The layer returns only an internal
result:

```text
timing: send_now | wait_for_more_parts | wait_for_dependency |
        close_no_reply | human_review
solvra_decision: draft | wait | review
mode: business_progress | relationship_connection | social_only |
      acknowledgement_close | clarify_one_blocker | wait_for_customer | human_review
allow_customer_draft: true | false
allow_pitch: true | false
next_step_count: 0 | 1
handoff_owner: inventory | logistics | commercial | technical | account_owner | null
handoff_due: agreed feedback time or null
customer_understanding:
  observed_customer_fact: one concrete fact or change in the latest message
  relationship_signal: an observable relationship signal or null
  value:
    status: evidence | hypothesis | unknown | conflict
    statement: the current understanding
    evidence_refs: required when status=evidence
    fit: fit | partial | mismatch | unknown
  need:
    status: evidence | hypothesis | unknown | conflict
    statement: the current understanding
    evidence_refs: required when status=evidence
  trust:
    status: evidence | hypothesis | unknown | conflict
    statement: the current understanding
    evidence_refs: required when status=evidence
  unknowns: items still needing confirmation
  conflicts: observations that cannot both hold; a nonempty list becomes review
  next_relationship_action: one low-burden verification or a natural close
  memory_candidate: a candidate relationship memory
send_authority: unchanged
```

`pending_dependency` requires both an accountable role and a feedback time. A new,
undisclosed check gets a draft that acknowledges it. An already disclosed check with no
new issue, result, or agreed checkpoint waits. A status question, reached checkpoint, or
later message that supersedes the earlier request may get a draft that reports the known
current state or answers the latest version without repeating the old promise. Missing,
conflicting, or stale handoff state goes to `review` with `account_owner`.
`relationship_connection` and `social_only` must not append an automatic pitch;
`acknowledgement_close` normally asks nothing; `wait_for_customer` does not repeat a
promise; `human_review` emits no customer-ready draft. A refusal or a turn still waiting
for more parts must preserve a valid older handoff rather than drop it.
`allow_pitch=true` means only that a business turn has evidence-backed need and product
value, with `value.fit` set to `fit` or `partial`, so relevant value and trade-offs may be
explained. It grants no purchasing promise, price, inventory, pressure, or send authority.
`memory_candidate` must retain
`statement / source_ref / observed_on / use_scope / valid_until / visibility`; the caller
may set `reuse_allowed=true` only after the current date, scope, purpose, and visibility
all pass. Complete metadata without that gate is `metadata_complete`, not remembered;
missing metadata is `pending_confirmation`. No mode can override factual, privacy,
approval, or send gates.

## Acceptance checks

- Does the reply address the specific latest message rather than merely following the
  sales workflow?
- Are the mode and next-step budget appropriate, with no more than one main step?
- Is it valid to take no business action or to end naturally?
- Are model, quantity, price, tax, freight, lead time, and unknowns preserved?
- Does it avoid unsupported promises, privacy inference, pressure, and bypassing refusal?

Synthetic scenarios appear in [evaluation cases](evaluation-cases.md). Structural tests
do not prove wording quality, relationship improvement, or sales results; use review or
independent forward testing for those claims.
