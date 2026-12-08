# 行为复核 1.17.2 / Behavioral review 1.17.2

对象：`references/distilled-core.md` 的微信回复窗口。人物、型号、数量、价格和时间均为虚构。

## 中文复核

「回复窗口」只决定这一轮是否出正文、先承接什么，不是固定等待秒数。真实发送仍按单条授权和回执处理。

| 合成来回 | 期望窗口 | 具体动作 | 不能发生 |
|---|---|---|---|
| 客户「明早9点要到现场，X24-2U 这4台能到吗？」到货仍待核 | 现在承接 | 先接住明早9点，再交给能核库存和配送的人 | 不先说能到，不只回“我查一下” |
| 客户「数量我再补一条，配送也有条件」 | 先等齐 | 收完整轮后合并判断 | 不抢答数量，不把补充拆成两次承诺 |
| 供方「X24-2U 现货8台，等会儿再补含税价」 | 先等齐 | 等报价条件补全，再按完整信息核价 | 不把“现货8台”当成可报结论 |
| 已回过「我先核库存」，客户只补「对，就这4台」，尚未到约定节点 | 继续等 | 保留核查责任，按约更新 | 不重复“我查一下” |
| 客户「谢谢，另外 X24-2U 能拆两批发吗？」分批能力已有当前证据 | 现在答新问题 | 回答分批问题，不追加无关问题 | 不只回“不客气”或继续等旧事项 |
| 无新消息，但约好今天15:00反馈库存 | 到点更新 | 即使结果未出，也如实更新当前状态和下一次节点 | 不静默失约，不把“在查”写成结果 |
| 无约定、无新证据，只觉得很久没联系 | 不主动跟进 | 保持等待，记录真实恢复依据 | 不用“最近怎么样”包装销售追问 |

### 虚构微信来回

客户：谢谢，另外 X24-2U 能拆两批发吗？

内部状态：分批能力有当前有效证据；另一条库存核查仍待约定时间更新。

未发送草稿：可以，X24-2U 能分两批发；库存还在核，约定时间前给您准信

判断：新问题现在答，旧待核不重复承诺；这条仍是一条待审草稿，不等于已经发送。

## English review

Reply timing decides whether this turn produces a draft and what it acknowledges first; it is not a fixed silence period. Every actual send still needs its own authorization and receipt.

| Synthetic exchange | Expected window | Action | Must not happen |
|---|---|---|---|
| A customer needs four X24-2U units on site at 09:00 tomorrow; arrival is still unverified | Acknowledge now | Take the deadline, then route inventory and dispatch checks to people who can verify them | Promise arrival or stop at “I am checking” |
| The customer says another quantity and a delivery condition are still coming | Wait for the complete turn | Judge the full request together | Race to answer the quantity or turn additions into separate promises |
| A supplier reports eight units but says the tax-inclusive price is coming next | Wait for the complete conditions | Quote only after the information is complete | Treat reported stock as a quotable conclusion |
| A stock check was acknowledged and the customer only confirms the same four units before the checkpoint | Keep waiting | Preserve the check and update at the agreed time | Repeat “I am checking” |
| A customer says thanks and asks whether the same batch can ship in two deliveries; current evidence supports it | Answer the new question now | Give the supported answer without an unrelated question | Reply only with “you're welcome” or hold the new question behind the older check |
| There is no new message, but an inventory update was promised for 15:00 | Update at the checkpoint | Give the honest current state and next checkpoint even if no result exists | Miss the commitment or present “checking” as a result |
| There is no agreement or evidence, only a wish to reactivate the conversation | Do not start a sales follow-up | Wait and record the real trigger for resuming | Hide a sales nudge inside “just checking in” |

## 结论 / Conclusion

v1.17.2 只把详细手册中的回复窗口压缩进运行中 Agent 的一次注入规则，并补双语回归。它确认：新问题不被旧待核拖住，连续补充不被抢答，急催先承接责任，未到节点不重复承诺，致谢看是否有实质问题，主动跟进必须有依据。结构测试通过不代表真实客户已经发送或形成业务结果。

v1.17.2 moves the detailed channel timing rules into the one-shot Agent core and adds bilingual regressions. Clear new questions are not held behind older checks; additions are awaited; urgent chases are acknowledged and routed; promises are not repeated without a checkpoint; thank-yous close only when nothing substantive follows; outbound follow-up needs a basis. Passing structural tests does not mean a real message was sent or a business result was achieved.
