# 行为复核 1.16.1 / Behavioral review 1.16.1

对象：`response_contract.py` 的 `value.fit` 与 `allow_pitch` 门禁。人物、需求、型号、数量和时间均为虚构。

## 中文复核

| 合成输入与背景 | 期望内部判断 | 期望对外动作 | 判断依据 |
|---|---|---|---|
| 客户已确认需要三台双电源机架服务器，取证卡显示候选项满足算力和电源要求 | `business_progress / draft`，`allow_pitch=true` | 只解释与该需求直接相关的价值，并给出一个验证或推进入口 | 需求与适配都有证据，才能讲价值 |
| 同一需求成立，但候选项满足主要条件、一个扩展限制仍未确认 | `business_progress / draft`，`allow_pitch=true` | 先讲已确认的适配点和取舍，再说明仍需核实的一项 | 部分适配也允许有价值的说明，但不能越过未知 |
| 需求成立，但还没有检索到产品适配证据 | `business_progress / draft`，`allow_pitch=false` | 先核实适配，不编造收益或推荐结论 | 需求不等于产品适配 |
| 需求成立，取证卡明确显示产品不适配 | `business_progress / draft`，`allow_pitch=false` | 如实说明不匹配，最多给一个替代方向 | 关系好、需求真，也不能硬推不适配产品 |
| 客户主动分享生活，且此前已确认有项目需求 | `relationship_connection / draft`，`allow_pitch=false` | 自然接住分享；需要时另行处理已知业务待办 | 当前是关系回合，不把已有需求变成当场推销的许可 |

### 合成微信来回

客户：三台双电源、每台先按现有算力估，别超太多。

我方：按这三个条件，候选配置能满足现有算力和双电源要求；我先补一张同口径对照，把扩展位还剩多少也标清，你看够不够用。

内部判断：需求与适配均有证据，允许讲相关价值；没有据此承诺价格、库存或交期。

## English review

| Synthetic input and context | Expected internal decision | Expected outward action | Basis |
|---|---|---|---|
| A customer confirms three dual-PSU rack servers, and the evidence card shows the candidate meets compute and power requirements | `business_progress / draft`, `allow_pitch=true` | Explain only value directly tied to the confirmed need and offer one validation or next step | Need and fit must both be evidenced before presenting value |
| The need is confirmed, but one expansion limit remains unresolved | `business_progress / draft`, `allow_pitch=true` | Explain confirmed fit and trade-offs, then name the single remaining check | Partial fit supports a useful value explanation without hiding uncertainty |
| The need is confirmed, but product-fit evidence has not been retrieved | `business_progress / draft`, `allow_pitch=false` | Verify fit rather than inventing benefits or a recommendation | A real need does not prove product fit |
| The need is confirmed, and the evidence card shows a mismatch | `business_progress / draft`, `allow_pitch=false` | State the mismatch honestly and offer at most one alternative direction | Rapport and real demand cannot justify pushing an unsuitable product |
| A customer shares personal news while a project need is already known | `relationship_connection / draft`, `allow_pitch=false` | Respond to the personal message and handle known business obligations separately | The current relationship turn is not permission for an immediate pitch |

### Synthetic WeChat exchange

Customer: Three of them, dual PSU, sized around the workload we already discussed. Do not overshoot too much.

Us: For those three requirements, the candidate meets the current compute and dual-PSU needs. I will add a like-for-like comparison and mark how much expansion room remains so you can judge whether it is enough.

Internal decision: Need and fit are evidenced, so relevant value may be explained. This still promises no price, stock, or lead time.

## 结论 / Conclusion

此次修复让判断层既能“该等就等”，也能在需求与适配都成立时“该讲就讲”。文档级回归同时锁定微信五类短回复和回复时机：新问题及时接、连续补充先等、已承接的核查不重复“我查一下”、纯致谢可收住；同一条草稿可换行，多气泡仍按多次发送处理。结构测试和合成复核通过，不代表真实客户关系、成交或商业结果已经得到证明。

The fix lets the decision layer wait when evidence is insufficient and present value when need and fit are both evidenced. A document-level regression now also guards the five Chinese short-reply scenarios and reply-timing boundaries: a multiline draft remains one message, while multiple bubbles remain multiple independently authorized sends. Passing structural and synthetic reviews does not prove real relationship improvement, conversion, or commercial outcomes.
