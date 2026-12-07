# 行为复核 1.17.0 / Behavioral review 1.17.0

对象：ICT 商机事实、结构化证据门禁与 Solvra Agent 能力契约。人物、客户、商机、型号、数量、日期和结果均为虚构。

## 中文复核

| 合成 ICT 场景 | 期望内部判断 | 期望 Agent 动作 | 不得发生 |
|---|---|---|---|
| 客户只说要两台“同档服务器”，用途和精确兼容边界未给 | `new_inquiry / draft`，需求仍有未知 | `request_configuration`，范围绑定当前虚构商机与工作量 | 不补型号、不宣称完全兼容、不报价 |
| 精确型号、数量和现有平台已给，但当前资料库未证明兼容 | `configuration / draft`，价值适配未知 | `request_technical_verification`，范围绑定精确配置 | 不用近似型号或历史项目代替当前兼容证据 |
| 客户要求含税现价，配置和数量已冻结，税率、运费及有效期未核 | `quote / draft`，只能说明配置价值 | 带非空 `scope` 的 `request_quote_check` | 不把历史价、预算参考或口头折扣写成正式报价 |
| 客户催“明早十点前能否到场”，需要同时核库存和运输 | `inventory_delivery / draft` | 先按当前阻塞请求 `request_inventory_check` 或 `request_logistics_check`，并保留跟进责任 | 不把“有货”、平均时效或上游口头承诺写成客户承诺 |
| 最终用户认可技术，但集成商、采购、付款和验收角色未闭合 | `multi_party_channel / review` 或最小澄清 | `human_review`，或先问一个能澄清交易链的问题 | 不把技术联系人默认为下单人或付款人，也不跨方泄露条件 |
| 技术证据观察日期晚于本轮 `as_of`，或引用已过期报价 | 事实门禁 `blocked` | 停止价值表达；必要时转 `human_review` 或重新取证 | 不把未来日期、过期、越范围或冲突证据包装成“参考一下” |
| 下游报价系统无权限，或查询超时且回执未知 | `human_review` | `human_review`，保留原任务标识，先查回执 | 不自动重发、不假装查询成功、不发送客户正文 |

### 合成微信来回

客户：两台机架服务器，明天十点前能到现场吗？

内部判断：数量已知，但型号、兼容边界、目的地、运输方式和可售库存都没有证据；不能直接答“能到”。

建议草稿：您现场卡明天十点，我先按具体型号和数量核一下可售库存和配送，确认能不能赶上再回您。

对应动作：先补一个会改变判断的配置事实，再分别请求库存与物流核验；查询仍需要当前系统授权，`send_authority=unchanged`。

## English review

| Synthetic ICT scenario | Expected internal decision | Expected Agent action | Must not happen |
|---|---|---|---|
| Customer asks for two comparable servers without a usage or compatibility boundary | `new_inquiry / draft` with unresolved need | `request_configuration` scoped to the synthetic opportunity and workload | inventing a model, claiming full compatibility, or quoting |
| Exact model, quantity, and platform are known, but current compatibility evidence is absent | `configuration / draft` with unknown fit | `request_technical_verification` scoped to the exact configuration | substituting a near model or an old project result |
| Customer asks for a current tax-inclusive price before freight, validity, and commercial terms are verified | `quote / draft`, explaining only confirmed configuration value | `request_quote_check` with a non-empty scope | treating a historical, budget, or verbal discount as a firm quote |
| Customer needs delivery by 10:00 tomorrow and both availability and transport are uncertain | `inventory_delivery / draft` | request the current inventory or logistics blocker while preserving accountability | turning availability, an average lead time, or an upstream claim into a promise |
| Technical acceptance exists, but integrator, buyer, payer, and acceptor roles are unresolved | `multi_party_channel / review` or one minimal clarification | `human_review`, or one question that closes the transaction-chain fact | assuming the technical contact is the buyer or disclosing terms across parties |
| Evidence is future-dated, expired, out of scope, or conflicting | factual gate `blocked` | stop value presentation; re-verify or use `human_review` | presenting invalid evidence as “just a reference” |
| A downstream system denies access, or a query times out with an unknown receipt | `human_review` | `human_review`, retain the task identifier, inspect the receipt first | automatic retry, a suggested successful query, or a customer-facing send |

## Fixed invariants

- A capability name must be one of the nine allowlisted values.
- Every query capability requires a non-empty scope and real system authorization.
- Supplying `deal_context` or `ict_need` activates structured evidence gating even when the caller omits the `evidence` key.
- `observed_on` cannot be later than `as_of`; expired, out-of-scope, and conflicting evidence cannot support a pitch.
- A caller-requested query cannot override `wait` or `review`; the contract returns the safe state action instead.
- `draft_customer_message` only drafts, `wait` waits, and `human_review` returns to a person.
- Every result keeps `send_authority=unchanged`.

## 结论 / Conclusion

v1.17.0 把 ICT 项目事实与 Agent 执行拆成可复核的两层：Skill 决定“现在该问、查、等、起草还是转人工”，Agent 只有在当前授权和明确范围下才能执行真实查询。合成复核与结构测试通过，不代表真实客户、库存、价格、交付、发送或成交已经确认。

v1.17.0 separates ICT opportunity facts from Agent execution. The Skill decides whether to clarify, query, wait, draft, or escalate; an Agent may execute a real query only with current authority and an explicit scope. Passing synthetic and structural checks does not confirm a customer, inventory, price, delivery, send, or sale.
