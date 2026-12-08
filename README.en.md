# Customer Relationships and Sales Assistant Skill

[中文](README.md) | [English](README.en.md)

Become a partner who understands the customer and earns lasting trust, matching suitable products to real needs.
This bilingual B2B sales assistant works with Codex and other runtimes that support `SKILL.md` packages.

**v1.17.6 — One skill, Chinese and English.** The unified package includes 26 operational
judgment rules with triggers, stop lines and counterexamples. They are communication
guidance, not claims of guaranteed conversion or psychological laws.

v1.17.6 adds precedence when reply-timing signals overlap. If the customer is still
adding details on the same matter and no immediate time-bound risk is clear, wait for
the complete turn and answer once. If an urgent chase or due obligation is already
clear, acknowledge the part that is known now and fold the remaining details into the
later update. Two synthetic WeChat checks cover an urgent deadline with unfinished
configuration and a thank-you carrying an agreed checkpoint. Factual gates, single-draft
segmentation, multi-bubble authorization, and send authority are unchanged.

v1.17.5 fixes reply-contract consistency. When a pure acknowledgement or a closed sales
push produces no customer draft, `next_agent_action` now returns `wait` instead of labelling
the unexecuted close as a draft. The English schema uses integer `next_step_count: 0 | 1` to
match the actual output, and both language guides now present `need` and `trust` as separate
fields. A regression also confirms that a requested draft cannot reopen an acknowledgement
that has no actionable issue. Existing WeChat timing, factual gates, message-length
preferences, multi-bubble boundaries, and send authority are unchanged.

v1.17.4 closes a reply-timing and refusal-scope execution gap. When a customer rejects a
new sales pitch but still asks about the current order, delivery, or service, the new pitch
stops and only the existing obligation continues. If no current issue or verified service
obligation remains, the turn closes naturally. Relationship, social, and acknowledgement-only
draft turns can no longer be overridden by caller-requested quote or stock queries, and
announced additions still take precedence. State regressions and a bilingual synthetic review
were added without changing factual gates, message-length preferences, multi-bubble boundaries,
or send authority.

v1.17.3 fixes an execution gap in reply timing. When a customer says “thanks, and also …”,
a clear new request, a decisive fact gap, or a concrete next action must continue through the
current business branch instead of closing as a pure acknowledgement. A thank-you closes only
when no substantive new issue or service obligation remains. Three state regressions and one
bilingual synthetic review were added without new input fields or changes to factual gates,
message-length preferences, multi-bubble boundaries, or send authority.

v1.17.2 adds reply timing to the compressed core intended for one-shot injection into a
running Agent. Clear new questions get a prompt reply; announced additional details are
waited for; urgent stock or delivery chases acknowledge the deadline and go to someone who
can verify them; an acknowledged check with no new progress is not repeated; a pure
thank-you may close; and outbound follow-up needs a due agreement, relevant new evidence,
or a service obligation. Bilingual synthetic checks were added without changing factual
gates, message-length preferences, or send authority.

v1.17.1 makes WeChat reply timing visible in the synthetic exchange table. Each example now
states whether to reply now, wait for the current batch of messages, update at the agreed
checkpoint, or close naturally. A new case combines a still-pending stock check with a new
question that current evidence can answer: the current question gets a reply while the older
pending responsibility remains tracked. This adds no fixed wait time, factual promise, or
send authority.

v1.17.0 focuses the package more sharply on **ICT opportunities**. It adds an
[ICT project playbook](skills/consultative-sales-communication/languages/en/references/ict-project-playbook.md)
and an [Agent capability contract](skills/consultative-sales-communication/languages/en/references/agent-capabilities.md).
The Skill first freezes customer statements, buying path, roles, scenario, quantity, hard constraints,
delivery target, service scope, and pending checks. `response_contract.py` then returns one of
`draft / wait / review` plus one allowlisted Agent capability. The Skill does not query price,
stock, compatibility, delivery, or contracts by itself, and it does not send messages. A real
query needs current authority and an explicit scope; its result must return as evidence with
source, observation date, validity, and scope. Future-dated, expired, out-of-scope, conflicting,
or missing structured evidence blocks value presentation. Historical source material is used only
to distill original methods; no source files, real customers, or private data are included.

v1.16.1 fixes an over-conservative decision gap that could make Solvra silent when it should
present value. A business turn now returns `allow_pitch=true` only when both the need and the
product value are evidence-backed and `value.fit` is `fit` or `partial`. Unknown need, unknown
value, mismatch, relationship turns, and social turns remain `allow_pitch=false`. This signal
does not grant purchasing promises, prices, inventory, pressure, or send authority. A
document-level regression test now guards the five Chinese short-reply scenarios and their
timing rules, including one multiline draft versus multiple independently authorized sends.

v1.16.0 closes two practical gaps. When a relationship turn, a refusal, or a new business question is
answered, the earlier pending owner and feedback time remain attached; a missing owner,
missing feedback time, or conflicting state goes to human review instead of letting the
latest reply erase an older commitment. Customer understanding now follows a testable loop:
customer anchor → new or corrected understanding → remaining hypothesis → one low-burden
verification action → update and reuse. A correction replaces the old hypothesis; likes,
warmth, and social posts are not trust scores or purchase probabilities. Complete
relationship-note metadata still does not authorize reuse; the caller must pass the current
date, purpose, and visibility gate. Synthetic Chinese/English behavioral equivalence and
cross-turn responsibility tests are included.

v1.15.0 turns “judge timing before wording” into an executable contract: `draft / wait /
review`, waiting for announced follow-up parts, closing pure acknowledgements, relationship
turns without an automatic pitch, and accountable roles plus feedback times for pending
inventory, logistics, commercial, or technical checks. A new request is acknowledged before
the check is disclosed; an existing check waits without new progress, while a direct status
question, reached checkpoint, or superseding message may receive an honest current update
without repeating the old promise. A pending check without an owner or feedback time goes
to human review. It adds synthetic behavioral review and state-machine tests; factual gates,
send authority, and the single bilingual package remain unchanged.

v1.14.0 adds [relationship judgment](skills/consultative-sales-communication/languages/en/references/relationship-judgment.md): specific attention, professional attraction, calibration, reciprocity, reliability, boundaries, and progression; choose whether this turn should connect, advance, clarify, wait, or close. Value, need, and trust stay separate, and it is valid to take no business action. Relationship memory is limited to volunteered, relevant, unexpired information, while factual and send gates remain outside the relationship layer.

v1.13.1 clarifies reply sequencing in WeChat: when a later message changes the quantity, time or conditions for the same matter, reply from the latest state rather than answering obsolete fragments one by one. When several independent new questions arrive together, handle the one that most affects the next step and say when the others will be updated.

v1.13.0 added [friendship-first rapport and guided selling](skills/consultative-sales-communication/languages/en/references/relationship-first-selling.md): be a partner rather than a help desk, remember and deliver before guiding, and keep guidance on the side of fuller information and easier refusal, never manufactured urgency or favours. The distilled core carries the same section.

v1.12 added a [distilled core](skills/consultative-sales-communication/references/distilled-core.md):
the whole skill compressed into one prompt that can be injected into a running agent — a
three-layer decision chain, eleven hard boundaries, an output contract, scenario lookups and
counterexamples. It also adds a rule that spec answers cite only retrieved evidence cards,
naming the platform, generation and version, and say "not confirmed yet" when a component is
not covered.

This version adds **memory within one deal**: keep the model, unit count and capacity the
customer already gave; when they correct themselves (“sorry, G7”), the later statement wins and
everything derived from the old value is recalculated; keep unit count, per-unit capacity and
order total apart; report the same part's results under different configurator knowledge-base
versions separately; and do not revive a topic the customer closed.

v1.10 covered four realities of channel selling: **dual counterparty roles** for
brokers (buyer and supplier are both counterparties; a price, quantity or identity stays
with the party that produced it), **commercial term precision** (tax basis, invoicing,
freight, payment terms, lead time and validity — no exact number until all six close),
**message noise** (voice-to-text errors, split messages and self-corrections, read
receipts that prove nothing), and **first contact** (a specific basis before writing,
three sentences, and stopping on a literal reading when a cold message is called
advertising). The same rules feed the pre-send check.

The conversation foundations distinguish sharing, questions, feelings
and boundaries; respond to specific content and contribute truthful information;
revise judgments after correction. Do not force a recap, question or advice into every
turn. This updates skill instructions, examples and checks, not model weights or a
claim of complete understanding of learning materials.

| Core objective | What to establish or do |
|---|---|
| Product value | Explain which problems the product can solve, the conditions where it fits, and its limits |
| Real need | Establish whether the customer actually has a relevant requirement, including their goals, constraints, and priorities |
| Trust: understanding and follow-through | Understand their working circumstances, genuine concerns, communication preferences, and voluntarily shared interests; consistently deliver on commitments |

Assess these objectives separately. Familiarity and purchase probability do not establish
trust, and a good relationship does not establish product fit. Understanding someone goes
beyond finding social-post topics or assigning profile scores. Do not force conversations
into demand discovery. Stay in touch naturally when there is no current need, explain a
mismatch honestly, and propose a specific purchasing step when need, fit, and buying
conditions are confirmed.

The default is practical help with the conversation at hand. A social exchange can
end with genuine interest or congratulations; it does not need a product pitch.
Actual customer feedback informs the next action; relationship and deal outcomes stay separate.

The language links above switch this GitHub documentation only. They do not save
a language preference or change the skill's output language.

The WeChat playbook covers when to reply, wait for the customer to finish,
and follow up. It includes synthetic Chinese exchanges with an explicit reply-timing
column and a reusable multiline draft for a single message.
[WeChat playbook](skills/consultative-sales-communication/references/channel-playbooks.md)

## Main reference modules

| Module | Purpose |
|---|---|
| [Conversation foundations](skills/consultative-sales-communication/languages/en/references/conversation-foundations.md) | Identify the turn's purpose, respond specifically, share reciprocally, appreciate concrete actions, explain simply and repair misunderstanding |
| [Customer context](skills/consultative-sales-communication/languages/en/references/customer-context.md) | Understand circumstances, concerns, and preferences; respond naturally to available facts, retain sources and dates, and avoid inferring buying intent from social posts |
| [Understanding and trust](skills/consultative-sales-communication/languages/en/references/ethics-and-trust.md) | Listen and welcome correction, respect preferences, keep commitments and repair missed ones; familiarity does not establish trust |
| [Deal progress](skills/consultative-sales-communication/languages/en/references/deal-progress.md) | Map ICT buying roles, define the present blocker and closure evidence, then ask for a concrete purchasing action |
| [ICT project playbook](skills/consultative-sales-communication/languages/en/references/ict-project-playbook.md) | Freeze the facts, blockers, and next step in inquiry, configuration, quote, inventory/delivery, and multi-party channel work |
| [Agent capability contract](skills/consultative-sales-communication/languages/en/references/agent-capabilities.md) | Turn project facts into an authorized query, draft, wait, or human review while separating facts, execution, and sending |
| [Value comparison](skills/consultative-sales-communication/languages/en/references/value-comparison.md) | Align scope, use checkable cost formulas and explicit assumptions, and distinguish labor-cost equivalents from cash savings |

These modules have Chinese counterparts in the same package. Selective reference
loading, factual checks, contact boundaries, service obligations, and bilingual draft checking remain supported.

For WeChat Moments and similar customer posts, use material the user supplies, or
material they explicitly authorize and the current tools can actually read. This version
does not implement automatic reading, monitoring, or scraping of Moments. It must not
claim to have seen content it has not read.

## What it does

- Uses available customer context to understand their circumstances, concerns, and preferences, respond appropriately, and follow through on commitments.
- Assesses customer engagement without mistaking politeness for purchase intent.
- Selects one objective and at most one response entry point per turn; social exchanges may need no question or request.
- Drafts concise messages for chat, calls, meetings, objections, and follow-ups.
- Separates confirmed facts, seller assumptions, and unknown information.
- Applies evidence gates to price, inventory, compatibility, delivery, and other commercial claims.
- Stops pressure after explicit rejection or repeated weak responses.
- Explains comparable value and asks for a purchasing step when the necessary conditions are confirmed.
- Uses actual customer feedback to improve the next action and tracks relationship and deal outcomes separately.
- Synthesizes long customer answers before proposing a solution or asking another question.
- Separates one contact's support from the buying organization's technical, commercial, budget, and approval path.
- Separates the seller's own urge to follow up from an actual reason to contact the customer.
- Adapts delivery — pace, pauses, channel, message length — and keeps one goal per turn.
- Keeps humor, small talk, and relationship maintenance inside explicit stop lines.

## Core model

```text
Signal → Stage → Concern → One-turn goal → Action
```

First identify what this turn is doing, then choose the useful parts:

```text
Acknowledge / Add one useful contribution / Offer one easy next step if needed
```

Any part may be omitted when the situation calls for a shorter response. Social exchanges need not turn into a pitch. Explicit rejection should normally lead to acknowledgment and closure of the rejected outreach.

## Install

Clone the repository and run:

```bash
python3 scripts/install.py
```

One installation includes both languages; no language-specific package is needed.
Use `--force` to update an installation with a recoverable backup.
The skill needs no remote service or API credential at use time.

To upgrade from v1.4.0's separate packages:

```bash
python3 scripts/install.py --force --migrate-legacy-en
```

This installs the unified package and archives the old separate English installation
outside skill discovery. No existing installation is deleted.

The installer copies the skill to `~/.codex/skills/consultative-sales-communication` by default. It never installs the repository documentation or tests into the skill directory.
When `--force` replaces an installation, the previous copy is stored in `~/.codex/skill-backups` so it cannot be discovered as a second active Skill.

To choose another skills directory:

```bash
python3 scripts/install.py --skills-dir /path/to/skills
```

## Use

Invoke the skill explicitly:

```text
Use $consultative-sales-communication. The customer said “we already have a long-term supplier.” What should I reply?
```

English-first invocation:

```text
Use $consultative-sales-communication. The customer said “we already have a long-term supplier.” Draft a concise English reply.
```

An explicit output-language request takes priority. Otherwise, the skill follows
the language of your request, falling back to Chinese when unclear. Chinese and
English M01–M26 rules and stop lines align within the same package. English
references are loaded only for English tasks.

For a running Agent such as Solvra, use this sequence: `judge timing → freeze ICT opportunity facts →
request one bounded capability → return evidence → rerun the factual gate → draft or refuse →
seek separate send authority and wait for a receipt`. A successful query is not accepted evidence,
and a draft is not send permission; `send_authority` remains `unchanged`.

Or describe the situation naturally:

```text
The customer hasn't replied to our quote for a week, and there is no new development. Should I follow up? If so, give me a copy-ready reply.
```

The default output is:

```text
Decision: send now / wait / close this turn
Copy-ready reply: ...
Evidence: customer signal ...; one-turn goal ...
Unknowns: ...
```

When the user asks for a short answer, the skill returns only the decision and a reply if one is needed.
For silent waiting, it says “Do not send this turn” and omits the draft.

Try:

```text
Natural contact: The customer posted about finishing a half marathon. We have talked about running before. Help me congratulate them without a product pitch.
Deal progress: The configuration and service scope are confirmed, but the customer has not ordered. Help me propose one concrete purchasing step.
Draft editing: Keep my voice and fix the most important problem in this message.
```

From the installed skill directory, check a draft using a file or standard input:

```bash
python3 scripts/message_lint.py --file /path/to/customer-message.txt
```

`ok` means no implemented rule matched. `matches` provides matched text and locations;
`scope` identifies the heuristic checking boundary. The checker does not verify prices,
stock, compatibility or authority online; review its findings in the conversation's context.

## Repository layout

```text
skills/consultative-sales-communication/  Installable skill package
  languages/en/                           English guide and references inside the same package
  scripts/response_contract.py             Draft / wait / review contract
README.md                                 Chinese documentation
README.en.md                              English documentation
tests/                                    Behavioral and structural cases
scripts/install.py                        Local installer
scripts/audit_public_tree.py              Privacy and release guard
.github/workflows/validate.yml            Continuous validation
```

## Design principles

1. Evidence before confidence.
2. One turn, one primary objective.
3. Progress should match customer commitment.
4. Unknown facts remain unknown.
5. No fake scarcity, fake urgency, hidden conditions, or repeated pressure.
6. Customer-visible messages never contain internal costs, margins, supplier details, or private scoring.
7. Conversation advice does not replace technical, legal, pricing, or procurement validation.

## Privacy and content policy

This repository contains only original workflow instructions, synthetic examples, and validation cases.

Do not contribute:

- private customer conversations or identifying information;
- books, course files, PDFs, EPUBs, archives, or copied source passages;
- internal prices, costs, margins, supplier identities, credentials, or tokens;
- examples that make unsupported technical or commercial claims.

Use synthetic or fully anonymized cases when contributing tests.

A visible social post is not necessarily public material. Keep real customer screenshots,
conversations, and records within the user's designated private scope, outside this public
package. Do not enumerate friends or use a social topic to bypass a no-contact request.

## Validate

```bash
python3 scripts/audit_public_tree.py
python3 scripts/validate_skill.py
python3 scripts/audit_case_vocabulary.py
python3 -m unittest discover -s tests -v
python3 skills/consultative-sales-communication/scripts/response_contract.py < tests/response-contract-example.json
```

The local release process additionally runs the official Codex `quick_validate.py` script when it is available.

The v1.17.6 reply-timing precedence contract is reviewed in the
[v1.17.6 behavioral review](tests/behavioral-review-1.17.6.md); the v1.17.5 pure-acknowledgement close and schema consistency contract is reviewed in the
[v1.17.5 behavioral review](tests/behavioral-review-1.17.5.md); the v1.17.4 refusal-scope and current-obligation execution contract is reviewed in the
[v1.17.4 behavioral review](tests/behavioral-review-1.17.4.md); the v1.17.3 acknowledgement
execution contract is reviewed in the [v1.17.3 behavioral review](tests/behavioral-review-1.17.3.md); the v1.17.2 compressed-core
and reply-timing scenarios are in the
[v1.17.2 behavioral review](tests/behavioral-review-1.17.2.md); the fuller WeChat exchange
table is in the [v1.17.1 behavioral review](tests/behavioral-review-1.17.1.md). The v1.17.0 ICT and Agent
capability scenarios are reviewed in the [v1.17.0 behavioral review](tests/behavioral-review-1.17.0.md). The v1.16.1
`value.fit / allow_pitch` scenarios appear in the [v1.16.1 behavioral review](tests/behavioral-review-1.16.1.md); v1.16.0 cross-turn
responsibility and understanding-loop scenarios are in the
[v1.16.0 behavioral review](tests/behavioral-review-1.16.0.md). The v1.15.0 timing and
accountability scenarios are in the [v1.15.0 behavioral review](tests/behavioral-review-1.15.0.md). The earlier relationship
judgement review is in [v1.14.0](tests/behavioral-review-1.14.0.md).

For v1.8.0, an independent agent's actual replies to six original synthetic requests, reviewed
by the coordinating agent, are in the [v1.8.0 behavioral spot check](tests/behavioral-review-1.8.0.md).
This is a limited check, not an automatically scored model evaluation or proof of
real relationship or sales results. Historical records remain available for
[v1.7.0](tests/behavioral-review-1.7.0.md), [v1.6.0](tests/behavioral-review-1.6.0.md) and [v1.5.0](tests/behavioral-review-1.5.0.md).

`tests/linter_cases.json` contains safe and unsafe near-boundary examples. They verify that the message linter catches pressure and unsupported claims without treating cautious wording such as “不能保证” as a promise. The scenario contracts in `tests/cases.json` are evaluation fixtures, not proof that every model response is correct.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New conversation patterns should be backed by a synthetic regression case and must pass the privacy and unsupported-claim checks.

## License

MIT. See [LICENSE](LICENSE).
