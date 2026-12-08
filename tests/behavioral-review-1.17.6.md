# 行为复核 1.17.6 / Behavioral review 1.17.6

对象：多个回复信号同时出现时的先后判断。人物、型号、数量和时间为虚构。

## 中文复核

“连续补充先等”和“急事尽快接”并不矛盾。判断时先看对方是在补同一件事，还是已经给出了必须立即承接的时限、风险或履约责任；没有即时约束就等齐再合并回复，有即时约束就先接住能确定的部分。

| 合成来话与已知状态 | 期望回复契机 | 不能发生 |
|---|---|---|
| 客户「明早10点要到，配置还有两项我马上发。」到货待查，配置未齐 | 先接住明早10点这个时限，其余等补充后一起处理 | 为未到的配置抢答；承诺明早能到 |
| 客户「谢谢，库存那边19点前能给我个结果吗？」双方约过19点反馈，库存仍未核实 | 承接已约定节点，不报未核实结果 | 只回“不客气”；再发一次“我查一下” |
| 客户还在补同一件事，暂时没有时限或风险 | 等这一轮说完再合并回复 | 对旧片段逐条回复，或自行补完客户没说的事实 |

虚构未发送对照：

```text
客户：明早10点要到，配置还有两项我马上发。
可用草稿：收到，明早10点这个时限我先核；配置您补完后我一起对
```

这仍是同一条草稿。拆成多个微信气泡会产生多次发送，每次均需对应授权与回执。

## English review

“Wait for announced additions” and “acknowledge urgency promptly” can coexist. First
distinguish an unfinished explanation from an already clear time-bound risk or duty. With
no immediate constraint, wait and answer once; with one, acknowledge what is known now and
fold the rest into the later update.

| Synthetic message and known state | Expected timing window | Must not happen |
|---|---|---|
| “It has to arrive by 10 tomorrow; I will send the last two configuration items now.” Delivery is unverified and configuration is incomplete | Acknowledge the 10 o'clock deadline now; handle the additions when complete | Answer incomplete configuration or promise arrival |
| “Thanks. Can you get me a stock result by 19:00?” A 19:00 checkpoint was agreed and stock is still unverified | Carry the agreed checkpoint and do not report an unverified result | Reply only “you're welcome” or repeat “I will check” |
| The customer is still adding to one request, with no current deadline or risk | Wait for the turn to finish and reply once | Answer obsolete fragments or invent missing facts |

## 结论 / Conclusion

本版只补多信号同时出现时的回复顺序，并保留既有事实门禁、短句偏好、主动跟进依据和发送授权。回复契机决定本轮是否出正文及先承接什么，不引入固定等待秒数。

This release adds only the order of judgment when timing signals overlap. Existing factual
gates, short-reply preferences, follow-up basis, and send authority remain unchanged. Reply
timing determines whether the turn produces a draft and what it acknowledges first; it is
not a fixed silence period.
