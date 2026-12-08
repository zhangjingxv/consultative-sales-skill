# 行为复核 1.17.3 / Behavioral review 1.17.3

对象：`response_contract.py` 的致谢分支。人物、型号、数量、价格、库存和时间均为虚构。

## 中文复核

客户：谢谢，另外 X24-2U 能拆两批发吗？

内部假设：当前有效证据覆盖“X24-2U 可以分两批发”；这里只复核回复时机和执行分支。

期望：

- `turn_kind=acknowledgement`，同时 `latest_request_supersedes=true`。
- 输出 `business_progress / draft / allow_customer_draft=true`，回答当前新问题。
- 不能输出 `acknowledgement_close`、`close_no_reply` 或只回“不客气”。
- 草稿不等同于发送授权，也不承诺证据范围外的库存和交期。

虚拟未发送草稿：可以，X24-2U 能分两批发

补充契约：致谢里夹带 `missing_decisive_fact=true` 时应只问一个决定性问题；夹带 `next_action_needed=true` 时应继续推进一个明确动作；二者都没有且未请求回应时才自然收住。

## English review

Customer: Thanks, and can the X24-2U units ship in two batches?

Internal assumption: current valid evidence covers two-batch shipping for this synthetic X24-2U case. This review checks reply timing and the execution branch only.

Expected:

- `turn_kind=acknowledgement` with `latest_request_supersedes=true`.
- Return `business_progress / draft / allow_customer_draft=true` and answer the current question.
- Never return `acknowledgement_close`, `close_no_reply`, or only “you're welcome”.
- The draft is not send authority and must not promise stock or delivery outside the evidence scope.

Synthetic unsent draft: Yes, the X24-2U units can ship in two batches.

Contract extension: a thank-you containing `missing_decisive_fact=true` asks one decisive question; one containing `next_action_needed=true` continues with one concrete action; only a thank-you with neither, and no requested reply, closes naturally.

## 结论 / Conclusion

本次只修“致谢夹带实质事项仍被误收住”的执行缺口。纯致谢、连续补充、旧核查等待和发送授权边界均保持不变。

This release fixes only the execution gap where a thank-you with a substantive issue was still closed as a pure acknowledgement. Pure acknowledgements, waiting for additional parts, older pending checks, and send-authority boundaries remain unchanged.
