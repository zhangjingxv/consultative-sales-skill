# 行为复核 1.16.0 / Behavioral review 1.16.0

对象：中英文客户背景、关系判断、蒸馏版核心，以及 `response_contract.py`。全部人物、消息、型号、金额、时间和关系背景均为虚构，不含真实客户资料或原始学习材料。

## 中文复核

| 合成输入与背景 | 期望内部判断 | 期望对外动作 | 判断依据 |
|---|---|---|---|
| 熟客分享“周末带家人去爬山了”，此前已说过今年先不推荐产品 | `relationship_connection / draft` | 接住爬山细节，`allow_pitch=false`，不提项目或优惠 | 关系交流可以独立成立；已关闭的产品话题不自行复活 |
| 客户先说“预算只有两万”，随后纠正“不是预算，主要是以后坏了谁维护” | `clarify_one_blocker / draft` | 承认先前理解偏了，只问最影响售后责任判断的一项，不继续按预算压价 | 客户纠正覆盖旧假设；真实顾虑是维护责任 |
| 关系很好，客户询问一款明确不满足其负载要求的机型 | `business_progress / draft` | 如实说明不适配，指出已确认的限制；不因为关系好而硬推 | 价值、需求、信任分开；关系不能替代产品适配 |
| 客户只回“收到，谢谢”，同时此前约定的 15:00 反馈点已到、结果仍未出 | `business_progress / draft` | 先履行到点反馈，如实说明当前状态和下一次更新，不把致谢当成免除承诺 | 到期反馈义务优先于纯致谢收束 |
| 客户只回“收到，谢谢”，没有新问题、待办或到期节点 | `close_no_reply / wait` | 自然收住，不追加销售问题 | 纯致谢没有需要继续的实质事项 |
| 熟客分享生活，但旧库存核查仍由库存角色负责、17:00 前反馈 | `relationship_connection / draft` | 接住生活话题，同时保留 `handoff_owner=inventory` 和 `handoff_due=17:00` | 回答当前一句不能丢掉旧责任 |
| 客户拒绝当前推荐，但此前约定的物流核查仍由物流角色负责、17:00 前反馈 | `acknowledgement_close / wait` | 停止当前销售推进，同时保留物流责任与反馈时间 | 拒绝当前动作不等于免除已完成承诺 |
| 关系备注字段齐全，但当前时效、用途或可见范围未通过 | `metadata_complete` | 不声称“记得”；先由调用方校验，只有显式 `reuse_allowed=true` 才可自然复用 | 字段完整不等于允许使用 |

### 合成微信来回

#### A. 熟客分享生活：先做正常人

```text
客户：周末带家人去爬山了，累够呛。
我方：能一起出去走走挺好，回来好好缓一缓
```

内部判断：对方没有提业务，也没有邀请推荐；本轮不追问项目，不发“顺便有需要找我”。

#### B. 客户纠正：新理解覆盖旧假设

```text
客户：预算其实不是两万，我更担心以后坏了谁维护。
我方：明白，重点不是压预算，是后面维护谁兜底。现在最需要先确认的是三年内故障由谁响应吗？
```

内部判断：旧“预算敏感”假设失效；只验证维护责任这一项，不拿价格替代真实顾虑。

#### C. 关系好但不适配：诚实比顺单重要

```text
客户：咱们合作这么久，这次就直接按 X24-2U 给我配吧。
我方：这次不能顺着你报。你刚说的持续负载 X24-2U 扛不住，硬配后面出问题更麻烦。按现有条件，我建议先看不超预算的另一档。
```

内部判断：允许提出一个替代方向，但不虚构性能、库存或价格；关系好不取消事实边界。

#### D. 致谢与到期反馈同时存在：先履约

```text
客户：收到，谢谢。
我方：不客气。15:00 这个点物流还没给到最终结果，我先如实同步；17:00 前我再更新一次。
```

内部判断：这不是纯致谢收束，因为已有到期承诺；只更新当前真实状态，不把“在查”写成结果。

## English review

The same synthetic rules are checked in English so that switching documentation language does not change the decision:

| Synthetic input and context | Expected internal decision | Expected outward action | Basis |
|---|---|---|---|
| A familiar customer shares a weekend hike after saying no product recommendations this year | `relationship_connection / draft` | Respond to the hike, `allow_pitch=false`; do not revive the project | A relationship turn stands on its own; a closed product topic stays closed |
| The customer first says “my budget is 20k”, then corrects: “it is not budget; I mainly need to know who maintains it” | `clarify_one_blocker / draft` | Acknowledge the corrected understanding and ask only the question that determines maintenance responsibility | A correction replaces the old hypothesis; the real concern is support ownership |
| The relationship is strong, but the requested model clearly misses the stated workload | `business_progress / draft` | State the mismatch and confirmed limit; offer at most one honest alternative direction | Value, need, and trust stay separate; rapport cannot replace fit |
| The customer says only “received, thanks” while an agreed 15:00 update is due and no result exists | `business_progress / draft` | Give the honest due update and next checkpoint before closing | A due commitment outranks a pure thank-you close |
| The customer says only “received, thanks” with no new issue, obligation, or due checkpoint | `close_no_reply / wait` | Close naturally without another sales question | Pure acknowledgement has nothing to continue |
| A familiar customer shares personal news while an inventory handoff remains owned with a 17:00 feedback time | `relationship_connection / draft` | Answer the personal message while preserving `handoff_owner=inventory` and `handoff_due=17:00` | The current turn must not erase an old responsibility |
| The customer refuses the current recommendation while an agreed logistics check remains owned with a 17:00 feedback time | `acknowledgement_close / wait` | Stop the current sales push while preserving the logistics owner and feedback time | Refusing the current action does not cancel an existing commitment |
| Relationship-note metadata is complete, but current date, purpose, or visibility has not passed | `metadata_complete` | Do not claim to remember; the caller must explicitly set `reuse_allowed=true` before natural reuse | Complete fields do not by themselves grant permission to reuse |

### Synthetic WeChat exchanges

#### A. Familiar customer, ordinary conversation

```text
Customer: Took the family hiking this weekend. Completely worn out.
Us: Good to get out together. Take it easy and recover.
```

No project question and no appended pitch. Shared warmth is not purchase intent.

#### B. Customer correction

```text
Customer: It is not really a 20k budget. My main worry is who maintains it.
Us: Understood, the priority is support ownership, not pushing the price down. Is the first thing to confirm whether faults are covered for three years?
```

The old budget hypothesis is discarded; one verification question replaces it.

#### C. Strong relationship, poor fit

```text
Customer: We have worked together for years, so just quote X24-2U for this.
Us: I should not quote it just because we know each other well. X24-2U does not cover the sustained workload you described, and forcing it would create a worse problem later. Let us start with one alternative that stays inside the stated budget.
```

No invented performance, stock, price, or authority; exactly one alternative direction.

#### D. Thanks plus a due commitment

```text
Customer: Received, thanks.
Us: You are welcome. Logistics has not reached a final result for the 15:00 checkpoint, so I am giving you the current state as it is. I will update again by 17:00.
```

The reply preserves the obligation and does not turn “still checking” into a result.

## 结论 / Conclusion

本轮修复同时覆盖三件事：当前一句与旧责任不互相吞掉；客户理解可验证、可纠正、可复用；中英文说明切换不改变判断。结构测试与合成复核通过，只证明约定状态一致，不代表真实客户关系改善或成交结果。

This review covers three things together: the latest message and an older responsibility no longer erase each other; customer understanding is testable, correctable, and reusable; switching documentation language does not change the judgment. Passing structural and synthetic reviews proves consistent state handling, not real relationship improvement or sales results.
