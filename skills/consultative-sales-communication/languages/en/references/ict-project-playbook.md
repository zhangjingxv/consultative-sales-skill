# ICT Project Playbook

This playbook turns customer statements into project state that can be judged, verified, and handed to an Agent as a bounded next action. It governs communication and judgment only. It does not replace a configurator, pricing engine, ERP, inventory or logistics service, contract system, or message sender.

Load only the scenario that matches the current turn. Every scenario keeps four layers visible:

1. **Customer requirement:** what the customer actually said, including exact model, quantity, time, and conditions.
2. **Project roles:** who uses, evaluates, orders, pays, accepts, and decides; unknown roles remain unknown.
3. **Verified facts:** what current evidence supports, with source, observation date, validity, and scope.
4. **Pending work:** what is missing, who owns it, and when the customer will receive an update.

## New inquiry

The goal is not to look knowledgeable immediately. It is to determine whether the inquiry can support a verifiable next step.

**Freeze first**

- the workload and required outcome;
- hard constraints such as brand, exact model, part number, suffix, or compatibility boundary;
- quantity, deployment scale, or performance basis;
- required arrival or go-live time;
- the customer's current option, budget stage, and buying path;
- whether the contact is an end user, integrator, reseller, or asking for someone else.

**Common blockers**

- only a similar model is given, while the exact suffix or part number is unknown;
- total units are known but per-unit configuration is not;
- references, budget guidance, and binding requirements are mixed together;
- the contact lacks authority but is treated as the buyer or decision maker;
- the customer asks for a “best price” before tax, service, freight, or validity is aligned.

**Appropriate next step**

Ask only for the fact that can most change the option. If the workload is clear but the compatibility boundary is not, verify the exact model and existing environment instead of sending a full requirements questionnaire. When enough facts exist, issue a bounded configuration check and first acknowledge what the customer has said.

**Do not infer**

- wanting a model is not confirmation that it fits;
- a contact is not automatically the buyer or decision maker;
- similar models, old projects, or marketing copy do not prove compatibility;
- do not give a price, discount, or delivery commitment before verification.

## Configuration and selection

Configuration translates a customer requirement into evidence. It is not a race to add the most features.

**Freeze first**

- required outcomes and acceptable trade-offs;
- platform, generation, interface, slot, capacity, power, and connection constraints;
- per-unit configuration, total quantity, and the relationship between unit and order totals;
- service scope: who supplies, installs, integrates, and warrants;
- the exact configurator, knowledge-base, or official source version behind the result.

**Common blockers**

- a customer correction is ignored and old models, quantities, or capacities remain in use;
- configurator acceptance is misreported as price, stock, orderability, OS support, or delivery confirmation;
- the quote covers the main unit but omits cables, modules, licenses, installation, or support;
- a technical result conflicts with a hard requirement but is hidden as “close enough.”

**Appropriate next step**

Create a reviewable configuration scope, then request technical verification. When evidence is incomplete, separate “met,” “not met,” “not currently included,” and “still unconfirmed.” A correction replaces the old version and every derived figure is recalculated.

**Do not infer**

- a similar model is not a compatible model;
- configurator acceptance does not prove availability or delivery;
- default support is not a promise of on-site implementation;
- missing components are not silently supplied from experience.

## Pricing and quotation

Value presentation must rest on a real need and current product evidence. Price is a commercial result, not decoration for a sales message.

**Freeze first**

- exact configuration, quantity, tax basis, currency, and unit of measure;
- freight, installation, service, license, payment terms, and quote validity;
- whether the counterparty is the end user, integrator, or channel;
- source, generation time, and scope of the current price;
- whether the customer asks for a current price, a budget reference, or only one component.

**Common blockers**

- a historical, promotion, or verbal price is treated as current;
- tax-inclusive and tax-exclusive amounts, hardware and service, or per-unit and order totals are mixed;
- prices are compared without aligning configuration and commercial scope;
- a low price is offered before the requirement is understood;
- internal cost, margin, rebate, supplier identity, or private approval leaks into customer-visible text.

**Appropriate next step**

Confirm the fact that most affects pricing, then request a quote check. Before that check returns, explain only the verified configuration value and the remaining commercial unknowns. When the result returns, record its source, time, validity, and scope before drafting a quote.

**Do not infer**

- historical price is not current price;
- budget guidance is not a formal quote;
- a discount does not prove approval;
- nothing is sold, locked, or reserved until the authorized parties confirm it.

## Inventory and delivery

Inventory and lead time are time-sensitive facts, not relationship promises. A friendly relationship never turns “I will keep an eye on it” into a traceable result.

**Freeze first**

- exact configuration and quantity;
- current supply path and whether split delivery is allowed;
- destination, shipping mode, required arrival, and the customer's site deadline;
- inventory-check time, validity, and whether stock is actually reserved;
- whether this is a first question, a repeated chase, or a later message that changes quantity or timing.

**Common blockers**

- a supplier says “available” without model, quantity, price, or sellable status;
- an unverified upstream statement becomes a delivery promise;
- a later quantity or timing change is ignored and the old request is checked again;
- the seller repeats “I am checking” after already answering with no new development;
- no owner or feedback time leaves the customer unsure what to expect.

**Appropriate next step**

On the first delivery chase, acknowledge the deadline and request inventory or logistics verification. While a previously announced check has no new result, wait instead of repeating a promise. At the agreed checkpoint, after a direct status question, or when a later message supersedes the request, report the current truth or check the latest version.

**Do not infer**

- “available” does not mean reserved for this order;
- an upstream promise does not confirm transport;
- an average lead time is not a customer commitment;
- a successful query does not grant send or purchase authority.

## Multiple stakeholders and channels

ICT projects often separate the user, technical evaluator, integrator, reseller, procurement owner, payer, acceptor, and final decision maker. Confirm roles from project facts, not title, company name, or warmth.

**Freeze first**

- who buys from us and who ultimately uses the product;
- who requests, evaluates, orders, pays, and accepts;
- which condition still blocks procurement and what evidence closes it;
- which information may be disclosed only to the party that produced it;
- who owns supply, installation, integration, and warranty.

**Common blockers**

- end-user technical approval is misreported as a direct order or payment;
- a channel discloses upstream terms downstream or downstream information upstream;
- “the manager approved” lacks scope, authority, or a verifiable result;
- different stakeholders give incompatible states without version or source;
- the seller treats everyone equally and never finds the person who changes the next step.

**Appropriate next step**

Ask one question that clarifies the chain, such as whether the current company orders the equipment or the end user purchases directly. After identifying the current blocker and closure condition, request exactly one matching action: technical check, quote check, document completion, purchase request, or human review.

**Do not infer**

- user, buyer, and payer are not automatically the same;
- technical approval does not prove final authority;
- a manufacturer warranty does not include on-site implementation;
- one party's private information cannot be forwarded to another without authorization.

## Final meaning of value, need, and trust

- **Value:** whether the product actually solves a confirmed customer problem and within which limits; not a feature list.
- **Need:** a requirement the customer explicitly stated and that remains current; corrections supersede old versions, and silence stays unknown.
- **Trust:** accurate understanding, respect for boundaries, and repeated follow-through; not time spent chatting or knowledge of private information.

Judge them separately. A relationship without a need allows ordinary contact. A need with poor fit calls for honesty. Fit with unresolved evidence or concerns calls for verification. Only confirmed conditions and customer willingness justify a concrete purchasing step.

When the turn needs a query or execution, use [Agent capabilities](agent-capabilities.md). This playbook defines project facts; the capability contract turns those facts into a bounded next action.
