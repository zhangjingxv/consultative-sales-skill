# 行为复核 1.17.5 / Behavioral review 1.17.5

对象：纯致谢收住后的执行能力，以及双语判断契约的字段一致性。人物、型号、数量和时间均为虚构。

## 中文复核

“回复契机”仍先于文案。纯致谢没有新问题时可以自然结束；即使调用方请求起草，也不能重新打开这一轮。

| 合成来回与已知状态 | 期望契约结果 | 动作边界 |
|---|---|---|
| 熟客「资料收到了，谢谢啊。」没有新问题、待办或到期履约，调用方请求 `draft_customer_message` | `close_no_reply / acknowledgement_close / wait`；能力被覆盖为 `wait` | 可回一句也可不补；不追加业务问题，不把收住标成一份待发草稿 |
| 客户明确要求回一句「收到」，但没有新事项 | `send_now / acknowledgement_close / draft` 仍可生成一条简短确认 | 只回本轮所需确认，不重复旧核查、不追问、不转销售 |
| 客户「我先查一下库存，晚点回你」且反馈点未到 | 继续等待，不重复“我查一下” | 新问题可以另答；旧事项等约定节点或有核实新进展再更新 |

虚构未发送对照：

```text
客户：资料收到了，谢谢啊。
本轮：自然收住，不生成草稿。
```

这里不新增固定静默秒数。拆成多个微信气泡仍属于多次发送，每次都需要单独授权和回执。

## English review

Reply timing still runs before wording. A pure acknowledgement with no new issue may close,
even when the caller requests a draft.

| Synthetic exchange and known state | Expected contract result | Action boundary |
|---|---|---|
| A familiar customer says, “I got the documents, thanks,” with no new issue, task, or due obligation, while the caller requests `draft_customer_message` | `close_no_reply / acknowledgement_close / wait`; capability is overridden to `wait` | You may reply once or leave it; do not append a sales question or label the close as a ready draft |
| The customer explicitly asks for a one-word receipt, with no new issue | `send_now / acknowledgement_close / draft` may still produce one brief confirmation | Answer only that request; do not repeat an old check, ask another question, or pivot to sales |
| The customer says, “I will check stock and get back to you later,” before the agreed checkpoint | Keep waiting and do not repeat “I will check” | A new question may receive its own answer; update the old item only at the checkpoint or with verified new progress |

Synthetic unsent exchange:

```text
Customer: I got the documents, thanks.
This turn: close naturally; no draft.
```

No fixed silence period is added. Multiple WeChat bubbles are multiple sends, each requiring
separate authorization and a receipt.

## 结论 / Conclusion

本版只修执行契约的表述和行为：纯致谢收住时不再返回一个不可执行的“起草”能力，中英文字段说明与实际输出一致。连续补充、急催承接、旧核查等待、新问题及时答、主动跟进依据和逐气泡授权均沿用现有规则。

This release fixes only execution-contract wording and behavior: a pure thank-you close no
longer reports an unexecuted draft capability, and the bilingual schema matches the actual
output. Announced additions, urgent chases, announced checks, prompt answers to new
questions, follow-up basis, and per-bubble authority remain unchanged.
