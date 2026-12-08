# 行为复核 1.17.4 / Behavioral review 1.17.4

对象：回复契机、拒绝范围与受控查询分支。人物、型号、数量、时间、订单号和状态均为虚构。

## 中文复核

“回复契机”只决定这一轮是否出正文、先承接什么，不是固定等待秒数。真实发送仍按单条授权和回执处理。

| 合成来回与已知状态 | 期望契约结果 | 动作边界 |
|---|---|---|
| 客户「数量我还在对，配送也有条件，我分两条发。」`more_parts_expected=true` | `wait_for_more_parts / wait`，不出草稿 | 等这一轮补完再合并判断，不抢答数量 |
| 客户「明早10点前能到吗？现场等着装。」X24-2U、4台和进场时间已确认，到货仍待核 | `send_now / clarify_one_blocker / draft`，能力为 `request_logistics_check` | 先接住明早10点；查询需要当前授权，未核实前不承诺能到 |
| 客户「资料收到了，谢谢啊。」没有新问题、待办或到期履约 | `close_no_reply / acknowledgement_close / wait`，不出草稿 | 可回一句，也可自然结束；不追加销售问题 |
| 客户「谢谢，另外 X24-2U 能拆成两批发吗？」分批能力已有当前有效证据 | `send_now / business_progress / draft` | 回答当前新问题，不只回“不客气” |
| 客户「先别推别的了。上周那台到底什么时候到？」合成订单为 X24-2U；物流责任人和 17:00 反馈点均已核实 | `send_now / business_progress / draft`，继续当前配送责任 | 停掉新推荐；只承接已有交付问题，查询需要当前授权 |
| 关系交流中调用方请求“查报价”；或社交交流中请求“查库存” | 分别为 `relationship_connection / draft` 和 `social_only / draft`；能力降为 `draft_customer_message` | 当前轮只自然回应，不因调用方参数把关系或闲聊擅自转成销售查询 |

虚构未发送草稿：

```text
新推荐先不说了，上周那台 X24-2U 我继续核配送，17:00 前给您准信
```

这条前提是型号、责任人和 17:00 反馈点均已核实；任一项只是猜测时，不得照抄时间或写成可用承诺。该正文是一条草稿，不是发送授权；拆成多个微信气泡会产生多次发送，每次都需要单独授权和回执。

## English review

Reply timing decides whether this turn produces a draft and what it acknowledges first; it is not a fixed silence period. Every actual send still needs its own authorization and receipt. All names, model numbers, quantities, times, order IDs, and states below are synthetic.

| Synthetic exchange and known state | Expected contract result | Action boundary |
|---|---|---|
| “I am still checking the quantity, and there is a delivery condition; I will send it in two messages.” `more_parts_expected=true` | `wait_for_more_parts / wait`, with no draft | Wait for the complete turn and judge it together; do not race to answer the quantity |
| “Can it arrive before 10:00 tomorrow? The site crew is waiting.” X24-2U, quantity four, and the site time are known; arrival is unverified | `send_now / clarify_one_blocker / draft`, with `request_logistics_check` | Acknowledge the 10:00 constraint; the query needs current authorization, and no arrival promise is allowed before verification |
| “I got the documents, thanks.” There is no new question, task, or due obligation | `close_no_reply / acknowledgement_close / wait`, with no draft | You may reply once or close naturally; do not append a sales question |
| “Thanks, and can the X24-2U units ship in two batches?” Current valid evidence covers two-batch shipping | `send_now / business_progress / draft` | Answer the new question instead of only saying “you're welcome” |
| “Stop pitching anything else. When is the unit from last week arriving?” The synthetic item is X24-2U; the logistics owner and 17:00 checkpoint are verified | `send_now / business_progress / draft`, continuing the existing delivery obligation | Stop the new pitch and address only the current delivery issue; the query needs current authorization |
| A relationship turn requests a quote query, or a social turn requests a stock query | `relationship_connection / draft` or `social_only / draft`; capability falls back to `draft_customer_message` | Answer only the current human exchange; caller parameters must not turn relationship or small talk into a sales query |

Synthetic unsent draft:

```text
I will leave the new recommendation aside. I am continuing to check dispatch for the X24-2U unit from last week and will give you a firm update by 17:00.
```

This draft requires the item, owner, and 17:00 checkpoint to be verified. If any one is unknown, do not copy the time or present the line as a usable promise. It is one draft, not send authority. Multiple WeChat bubbles are multiple sends, each requiring separate authorization and a receipt.

## 结论 / Conclusion

本版不重复已有短回复规则，只补“拒绝新推荐但仍需履行当前交付/服务”的执行对照，并收紧关系、社交和致谢分支的查询边界。纯致谢收住、连续补充等待、清晰新问题尽快答、到期反馈和逐气泡授权均保持不变。

This release does not duplicate the existing short-reply rules. It adds the missing execution case where a customer rejects a new pitch while an existing delivery or service obligation remains, and tightens query routing in relationship, social, and acknowledgement modes. Pure thank-yous, announced additions, prompt answers to clear questions, due checkpoints, and per-bubble authority remain unchanged.
