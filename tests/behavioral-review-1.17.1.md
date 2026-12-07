# 行为复核 1.17.1 / Behavioral review 1.17.1

对象：`references/channel-playbooks.md` 的微信「回复契机」与虚构来回对照。人物、型号、数量和时间均为虚构。

## 中文复核

「回复契机」只决定本轮是否出正文，不是固定等待秒数；真实发送仍需对应的单条授权与回执。

| 合成来话与背景 | 期望回复契机 | 期望动作 | 不能发生 |
|---|---|---|---|
| 客户说现场明早 10 点要装，到货待查 | 现在承接 | 先接住时限，启动调拨与运输核实 | 不承诺“没问题”或具体到达时间 |
| 客户沿用已确认配置询价，数量缺失 | 现在问 | 只问数量 | 不重复追问已经确认的配置 |
| 供方报 X24-2U 现货 8 台，核价只缺含税单价 | 现在问 | 只问最影响本次核价的报价缺口 | 不顺手索取整套无关资料 |
| 熟客分享爬山后的感受 | 现在接住 | 回应生活细节，不转销售 | 不硬接项目或方案 |
| 熟客只说资料收到、谢谢，双方无待办 | 可回一句或收住 | 自然结束，不追加业务问题 | 不在致谢后抢推方案 |
| 客户预告同一事项还要分条补充 | 先等 | 让对方说完后合并判断 | 不逐条抢答，不固定等秒数机械处理 |
| 已承接库存核查，反馈点未到且没有新进展 | 等待 | 按约在节点更新真实状态 | 不重复发“我查一下” |
| 同一事项从 4 台改成 6 台 | 现在按最新消息处理 | 沿用其他条件，只按 6 台继续核查 | 不回答已经过时的 4 台 |
| 客户致谢后提出全新问题 | 现在回答新问题 | 接住可答部分 | 不只回“不客气” |
| 客户问「库存查到没？另外这批能不能配双电源？」；库存仍待核，双电源已有当前有效证据 | 现在回答双电源，库存按约更新 | 答当前能答的问题，同时保留旧待核责任 | 不重复旧“我查库存”，也不让独立新问题继续等 |

### 合成微信来回

客户：库存查到没？另外这批能不能配双电源？

内部状态：旧库存核查仍在，反馈点未到；X24-2U 双电源已有当前有效证据。

建议草稿：X24-2U 可以配双电源；库存还在核，约定时间前给您准信

对应动作：现在回复独立且已有证据的新问题；旧库存结果留到约定节点更新。这一条草稿仍不等于已发送。

## English review

Reply timing decides whether this turn should produce text; it is not a fixed waiting period. An actual send still needs its own authorization and receipt.

| Synthetic message and context | Expected reply timing | Expected action | Must not happen |
|---|---|---|---|
| A customer needs an on-site installation at 10:00 tomorrow, and arrival is unverified | Reply now | Acknowledge the deadline and start dispatch and transport checks | Promise a successful arrival or a specific time |
| The confirmed build is reused for a quote, but quantity is missing | Reply now | Ask only for quantity | Re-ask confirmed build details |
| A supplier reports eight X24-2U units, and tax-inclusive price is the only quoting gap | Reply now | Ask only for the price fact that matters most | Request an unrelated document bundle |
| A regular customer shares a hiking story | Reply now | Respond to the personal detail without pitching | Force a project question into the exchange |
| A regular customer only acknowledges receipt and no task remains | Reply briefly or close | End naturally | Add a sales question after thanks |
| A customer announces more parts for the same matter | Wait | Let the batch finish, then decide from the complete request | Answer fragments one by one or invent a fixed wait time |
| A stock check is already acknowledged, its checkpoint has not arrived, and there is no new result | Wait | Update honestly at the agreed checkpoint | Repeat “I am checking” |
| The same request changes from four units to six | Reply from the latest state | Keep other conditions and continue the check for six | Answer the obsolete four-unit message |
| A customer thanks us and then asks a new question | Reply to the new question now | Answer the actionable part | Stop only at “you're welcome” |
| A customer asks whether stock was found and whether the build supports dual PSUs; stock remains pending and current dual-PSU evidence exists | Answer the dual-PSU question now; update stock at the checkpoint | Answer the independently answerable question while preserving the older pending responsibility | Repeat the old check message or make the new question wait |

### Synthetic WeChat exchange

Customer: Did you find the stock? Also, can this batch support dual PSUs?

Internal state: The stock check remains pending before its checkpoint. Current valid evidence says the X24-2U build supports dual PSUs.

Suggested draft: X24-2U 可以配双电源；库存还在核，约定时间前给您准信

Action: Reply now to the independent, evidence-backed question and keep the stock result for the agreed checkpoint. The draft does not mean the message has been sent.

## 结论 / Conclusion

v1.17.1 只补齐已有规则的可执行对照，不改变事实门禁、消息长度偏好或发送边界。组合案例确认：旧待核事项不能吞掉当前新问题，当前回复也不能抹掉旧责任；回复时机的判断不等于固定秒数，实际发送仍须单条授权和回执。

v1.17.1 adds executable examples to existing rules without changing factual gates, message-length preferences, or send boundaries. The combined case shows that an older pending check must not swallow an independent current question, and the current reply must not erase the older responsibility. Reply timing is not a fixed waiting period; an actual send still requires per-message authorization and a receipt.
