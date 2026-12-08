# 客户关系与销售助手 Skill

[中文](README.md) | [English](README.en.md)

**v1.17.5：一个 Skill 包，同时支持中文和英文。** 顶部链接切换 GitHub 说明文档；不会保存语言偏好，也不会改变 Skill 的实际输出语言。

v1.17.5 只修回复契机的契约一致性：纯致谢或当前销售推进已自然收住时，`next_agent_action` 返回 `wait`，不再把不可执行的收住状态标成“起草”；英文契约的 `next_step_count` 改为与实际整数输出一致的 `0 | 1`，中英文都把 `need` 和 `trust` 画成两个独立字段。新增纯致谢请求起草仍被收住的回归，不改变已有微信时机规则、事实门禁、消息长度偏好、多气泡边界或发送授权。

v1.17.4 补齐回复契机的拒绝范围执行：客户拒绝新的销售推荐但仍问当前订单、交付或售后时，停掉新推进，只承接已有责任；没有当前问题或已核实的服务义务时自然收住。关系交流、社交交流和只致谢的草稿轮次不再被调用方请求的报价、库存等查询能力覆盖；对方仍在连续补充时继续优先等待。新增状态回归和一组双语虚构复核，不改变事实门禁、消息长度偏好、多气泡边界或发送授权。

v1.17.3 修复回复契机的执行缺口：客户说“谢谢，另外……”时，如果同一句里有清楚的新请求、决定下一步所需的事实缺口或明确下一动作，不再按纯致谢收住，而是继续走当前业务分支；只有没有实质新事项或服务义务时才自然收住。新增三类状态回归和一组双语虚构复核，不增加调用字段，不改变事实门禁、消息长度偏好、多气泡边界或发送授权。

v1.17.2 把微信回复契机补进供运行中 Agent 一次注入的压缩核心：清晰新问题尽快回，连续补充先等齐，急催库存或交期先接住并交给能核实的人，已答且无新进展不重复“我查一下”，纯致谢可收住，主动跟进只由到期约定、相关新依据或服务义务触发。同步补双语虚构复核；不改变事实门禁、消息长度偏好或发送授权。

v1.17.1 补齐微信回复契机的可执行对照：把“现在回、先等对方说完、按约更新、收住”逐项放进虚构来回表，并增加“旧库存核查仍待更新、客户同时提出一个当前有证据的新问题”案例。当前能答的问题现在答，旧待核责任继续保留；不引入固定等待秒数、事实承诺或发送授权。

v1.17.0 把方向继续收紧到 **ICT 商机**：新增[ICT 项目推进手册](skills/consultative-sales-communication/references/ict-project-playbook.md)和[Agent 能力契约](skills/consultative-sales-communication/references/agent-capabilities.md)。客户原话、采购路径、六类角色、场景、数量、硬约束、交期、服务范围和待核事项先被冻结，再由 `response_contract.py` 选出 `draft / wait / review` 与九个白名单能力中的一个。Skill 不自行查价、库存、兼容性、交期或合同，也不发送消息；真实系统查询需要当前授权和明确 `scope`，结果必须回流为带来源、观察日期、有效期和适用范围的证据。未来日期、过期、越范围、冲突或缺少结构化证据都会阻断价值表达。历史资料仍只提炼原创方法，不收录原文件、真实客户或私有资料。

v1.16.1 修复一个会让 Solvra 过度沉默的判断缺口：当业务回合中需求已有证据、产品价值已有证据，且 `value.fit` 为 `fit` 或 `partial` 时，输出 `allow_pitch=true`，允许解释相关价值和取舍；需求未知、价值未知、适配不符、关系交流或社交交流仍保持 `allow_pitch=false`。该信号不授权采购承诺、价格、库存、施压或真实发送。同时新增微信五类短回复与回复时机的文档级回归测试，防止后续改动丢失“听懂对方—接住这一句—选一个合适的下一步”以及单条分段、多气泡授权的边界。

v1.16.0 补上两个真实缺口：回答关系交流、客户拒绝或新业务问题时，仍保留旧的待核责任人与反馈时间；责任人缺失、反馈时间缺失或状态冲突时转人工复核，不让当前一句抹掉旧承诺。同时把了解客户改成可验证闭环——客户锚点、新增或修正理解、待验证假设、一个低负担验证动作、更新并复用；客户纠正后旧假设失效，点赞、热络和朋友圈不算信任分或成交概率。关系备注字段齐全也不自动等于允许复用，须由调用方通过时效、用途和可见范围门禁。新增中英行为等价复核与跨轮责任测试。

v1.15.0 把“先判断时机，再决定内容”落成可执行契约：`draft / wait / review`、连续补充等待、纯致谢收束、关系交流不自动推销，以及库存／物流／商务／技术待核事项的责任角色和反馈时间。新催问先承接，已告知且无新进展时等待；对方问进度、约定反馈点已到或后来消息改变请求时可如实更新，但不重复旧承诺。待核缺责任人或时间时强制人工复核。新增虚构行为复核与状态机测试；事实门禁、发送授权和单一包双语方式不变。

v1.14.0 新增[关系判断](skills/consultative-sales-communication/references/relationship-judgment.md)：用具体注意、专业吸引、分寸、互惠、兑现、边界和渐进七项可观察能力，先判断这一轮该连接、推进、澄清、等待还是收住；把价值、需求、信任分开，并允许没有购买动作或自然结束。关系记忆只使用对方主动提供、用途相关且仍在时效内的信息；Solvra 等调用方只拿内部分支结果，事实门禁和发送授权保持不变。

v1.13.1 补齐微信回复的时序边界：同一事项被后续消息改了数量、时间或条件时，只按最新状态回复，不逐条抢答已经过时的消息；几个独立新问题同时出现时，先处理最影响下一步的一项，并说清其余事项何时更新。

v1.13.0 新增[关系优先与引导式销售](skills/consultative-sales-communication/references/relationship-first-selling.md)：不做只会答问的客服，先记住和兑现，再自然带出判断；引导是让客户的信息更全、选项更清楚、更容易说不，而不是制造焦虑、虚构稀缺或用交情施压。蒸馏版核心同步补了这一节。

v1.12 新增[蒸馏版核心](skills/consultative-sales-communication/references/distilled-core.md)：把全部参考压成一份可整段注入运行中 Agent 的操作提示词——金字塔三层判断链、11 条硬边界、输出合同、场景速查与反例；同时补一条硬边界，回答具体参数时只引用检索到的取证卡，说明平台、代次与版本，卡没覆盖的部件直接说未确认。

v1.11 补的是**同一单里的记忆**：客户先报的型号、台数、容量要记住，下一句改口（“刚说错了，是 G7”）要以后说的为准并重算；台数、每台容量、整单增量三种口径分清楚；同一料号在不同配置器知识库版本下的结论分开说，不挑一个当唯一答案；客户关掉的话题不自己复活。相关规则进入 [同一单里的记忆与改口](skills/consultative-sales-communication/references/same-deal-memory.md)。

v1.10 起补齐渠道生意的四种现实：**中间商的双边身份**（求购方与出货方都是对手方，价格、数量、身份只对产生它的那一方说）、**商务条款口径**（含税/未税、专票、运费、账期、交期、有效期，六项不闭合不报准数）、**消息噪声**（语音转文字的错字与数字、分条发送与改口、已读不回不等于意向）、**第一次接触**（先有依据再开口、三句话结构、被当成广告时按字面收手）。相关规则同时进入发送前检查。

微信短回复覆盖催交期、补数量、供方报货、熟客闲聊和致谢。手册也说明什么时候接话、什么时候等对方说完、什么时候按约反馈，并提供带“回复契机”列的虚构对照和单条分段草稿。[微信短回复手册](skills/consultative-sales-communication/references/channel-playbooks.md)

面向 B2B 与项目型销售，帮助你成为理解客户、值得长期信赖的合作伙伴，让合适的产品匹配真实需求。

| 核心目标 | 要弄清、做到什么 |
|---|---|
| 产品价值 | 我们的产品能解决什么问题，在什么条件下适用，有什么限制 |
| 真实需求 | 客户是否确实有这方面要求，具体目标、约束和优先级是什么 |
| 信任：了解与兑现 | 理解其工作处境、真实顾虑、沟通偏好和主动分享的兴趣，并持续兑现答应的事 |

三项独立判断：信任不能用熟悉程度或购买概率代替，关系也不能代替产品适配。了解客户不只是找朋友圈话题或做画像打分，不强行从聊天中套取需求。没有当前需求也可以正常来往；产品不匹配时如实说明；需求、适配和购买条件确认后，仍明确推进采购申请、订单确认等下一步。

默认直接协助处理真实沟通，给出自然、简短、可使用的表达。社交话题可以止于关心、祝贺或共同兴趣，不必每次转成产品推销；只有你明确要求练习时才进入训练。

## 能做什么

- 根据实际可用的客户材料理解其工作处境、顾虑与偏好，选择合适的回应并跟进已作承诺。
- 判断客户的实际动作，不把礼貌、热情或沉默当成购买意向。
- 每轮选一个目标，起草消息、电话、拜访、异议与跟进表达；自然交流可以不提问、不索取动作。
- 综合客户说明，区分需求、约束、未知，以及使用、评审、下单、付款和服务角色。
- 对齐方案范围、核对成本假设，讲清差异是否值得；条件具备时提出具体采购动作。
- 对价格、库存、兼容性、交付、权限等保留事实核验门禁。
- 尊重拒绝，避免假紧迫、连续施压和无依据承诺。
- 用实际客户反馈修正后续动作，分别记录关系变化与成交进展。

内含 M01–M26 共 26 条原创方法，每条都有触发条件、动作、停止线与反例。它们是沟通判断工具，不是成交率、心理学规律或技术可行性的证明。

本版深化聊天方式：分清分享、提问、感受与边界；回应具体内容、贡献真实信息；被纠正后更新判断。取消每轮必须复述、追问或给建议的机械要求。这里的迭代是改进 Skill 指令、案例与验证，不是模型权重微调，也不表示资料已全部吃透。

## 主要参考模块

| 模块 | 用途 |
|---|---|
| [聊天底层](skills/consultative-sales-communication/references/conversation-foundations.md) | 听懂本轮需要、具体接话、双向表达、适度肯定、通俗解释及误解修复 |
| [客户背景与话题](skills/consultative-sales-communication/references/customer-context.md) | 理解客户处境、顾虑与偏好，从可见事实自然回应，保留来源和日期，不从社交内容猜测购买意愿 |
| [了解与信任](skills/consultative-sales-communication/references/ethics-and-trust.md) | 听懂并允许纠正，按偏好合作、兑现承诺与修复失约，不把熟悉程度当信任 |
| [项目与成交推进](skills/consultative-sales-communication/references/deal-progress.md) | 理清 ICT 交易链、当前阻塞和关闭条件，条件确认后提出下单等具体动作 |
| [ICT 项目推进手册](skills/consultative-sales-communication/references/ict-project-playbook.md) | 冻结新询价、配置、核价、库存交期与多人渠道中的事实、阻塞和下一步 |
| [Agent 能力契约](skills/consultative-sales-communication/references/agent-capabilities.md) | 将项目事实变成受授权的查询、草稿、等待或人工复核，并分离事实、执行与发送 |
| [价值比较](skills/consultative-sales-communication/references/value-comparison.md) | 对齐比较口径，使用可核对的成本公式与明确假设，区分工时等值和实际现金收益 |

上述模块均提供包内英文对应资料。沿用按需读取、事实核验、拒绝范围与服务责任判断，以及中英文混合文案检查。

朋友圈话题仅支持你提供的文字、截图，或你明确授权且当前工具实际可读取的材料。当前版本没有朋友圈自动读取、监控或抓取功能，也不会声称看过未读到的内容。

## 安装与更新

克隆本仓库后，在仓库目录运行：

```bash
python3 scripts/install.py
```

只安装 `consultative-sales-communication` 一个包，中英文内容都在其中。日常使用不需要远程 API 或密钥。

更新已有安装，旧版本会备份到技能发现目录之外：

```bash
python3 scripts/install.py --force
```

从 v1.4.0 的两个独立包迁移到一个包：

```bash
python3 scripts/install.py --force --migrate-legacy-en
```

安装器先安装统一包，再将旧独立英文包移入备份目录，不删除旧内容。默认安装位置为 `~/.codex/skills/consultative-sales-communication`，备份位置为 `~/.codex/skill-backups`。

指定其他技能目录：

```bash
python3 scripts/install.py --skills-dir /path/to/skills
```

## 使用与输出语言

无论中文还是英文，都使用同一个技能名：

```text
使用 $consultative-sales-communication。客户说“已经有长期供应商”，给我一版中文回复。
```

```text
Use $consultative-sales-communication. The customer said “we already have a long-term supplier.” Draft a concise English reply.
```

明确指定的输出语言优先；否则跟随用户请求语言，无法判断时默认中文。不需要重新安装。英文任务只按需读取包内英文指南和参考资料。

接入 Solvra 等运行中 Agent 时，建议顺序为：`判断时机 → 冻结 ICT 商机事实 → 请求一个受控能力 → 回流证据 → 重新过事实门禁 → 生成或拒绝草稿 → 独立申请发送授权与等待回执`。查询成功不等于事实已接受，草稿存在也不等于可以发送；`send_authority` 始终为 `unchanged`。

默认输出：

```text
判断：现在发／等一下／结束本轮
可直接发送：……
依据：客户信号……；本轮目标……
未知：……（没有则省略）
```

用户要求“直接给我怎么回”时，只给判断和必要的可发送文本；等待且无需回应时省略话术。默认只起草，不自动发送；外部发送需要当前授权。

常用请求：

```text
自然联系：客户发了完成半马的动态，平时聊过跑步，帮我自然祝贺一下，不带产品。
业务推进：配置和服务范围都确认了，客户还没下单，帮我提出一个明确的采购下一步。
修改草稿：保留我的语气，只改这条消息里最关键的问题。
```

文案检查在安装后的 Skill 目录内运行，也支持通过标准输入读取：

```bash
python3 scripts/message_lint.py --file /path/to/customer-message.txt
```

结果中的 `ok` 仅表示未命中已实现的检查规则；`matches` 给出命中片段和位置，`scope` 标明启发式检查范围。脚本不会联网核实价格、库存、兼容性或授权；实际文案仍需结合上下文判断。

## 包结构

```text
skills/consultative-sales-communication/
  SKILL.md                  唯一技能入口
  references/               中文参考资料
  languages/en/guide.md      包内英文指南
  languages/en/references/   英文参考资料
  scripts/                  文案风险检查与回复契约工具
README.md                   中文说明
README.en.md                English documentation
```

## 隐私与边界

仓库只含原创方法、合成案例和校验工具，不含原始学习资料或私有客户聊天。
不贡献原文件、摘录、来源清单、内部成本、毛利、供应商信息或凭据。沟通建议不能替代配置、核价、合同、采购和交付核验；未知必须保持未知。

朋友圈可见不等于内容公开。真实客户截图、聊天和客户记录保留在用户指定的私有范围，不进入公共 Skill；不遍历好友，不用社交话题绕过拒绝联系的边界。

## 验证与贡献

```bash
python3 scripts/audit_public_tree.py
python3 scripts/validate_skill.py
python3 scripts/audit_case_vocabulary.py
python3 -m unittest discover -s tests -v
python3 skills/consultative-sales-communication/scripts/response_contract.py < tests/response-contract-example.json
```

校验覆盖包结构、链接、双语规则与判定口径、安装迁移、文案风险检查和 `draft / wait / review` 行为契约。测试通过不证明所有模型回答正确或真实销售效果。

纯致谢收住与字段契约复核见 [v1.17.5](tests/behavioral-review-1.17.5.md)；本轮拒绝范围、当前履约与查询边界复核见 [v1.17.4](tests/behavioral-review-1.17.4.md)；致谢夹带新问题的执行契约复核见 [v1.17.3](tests/behavioral-review-1.17.3.md)；回复时机压缩核心见 [v1.17.2](tests/behavioral-review-1.17.2.md)；微信短回复完整对照见 [v1.17.1](tests/behavioral-review-1.17.1.md)；ICT 与 Agent 能力见 [v1.17.0](tests/behavioral-review-1.17.0.md)，`value.fit / allow_pitch` 见 [v1.16.1](tests/behavioral-review-1.16.1.md)，跨轮责任与理解闭环见 [v1.16.0](tests/behavioral-review-1.16.0.md)。时机与责任门复核见 [v1.15.0](tests/behavioral-review-1.15.0.md)，关系判断历史复核见 [v1.14.0](tests/behavioral-review-1.14.0.md)，其他历史行为抽查见 [v1.8.0](tests/behavioral-review-1.8.0.md)、[v1.7.0](tests/behavioral-review-1.7.0.md)、[v1.6.0](tests/behavioral-review-1.6.0.md) 和 [v1.5.0](tests/behavioral-review-1.5.0.md)。

贡献约定见 [CONTRIBUTING.md](CONTRIBUTING.md)。许可证为 [MIT](LICENSE)。
