# C 对 B 架构与需求材料的交叉评审

| 项目 | 内容 |
|---|---|
| Reviewer | LI Runyao / 60671980，C |
| Review date | 2026-11-21，Asia/Shanghai |
| Review target | B 的 PR #5 已合并文档，及个人转录 |
| Snapshot | b88ac95021c65022bf6536108ea055c98292113e |

评审范围包括已合并的蓝图、两份 ADR、B 的个人转录及相关实现代码。

## 主要评审意见

| 编号 | 核对依据 | 观察与建议 |
|---|---|---|
| C-R01 | [蓝图 FR-02](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/architecture-blueprint.md#L53)；[路由](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/src/tradingagents/graph/conditional_logic.py#L26) | 蓝图说路由只读取 count；实际先读取 converged 决定提前结束，再检查 count 上限。建议补全该读取契约，避免未来只按 count 实现而遗漏收敛。 |
| C-R02 | [ADR 001 相关性](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L25)；[本次复算来源](C-REVIEW-SOURCE-INDEX.json) | Context 将 r(input,total)=0.9995 归入 11-18 十样本；对同 mean=163633.2 的现存十条 Before 复算为 0.9980636644，并非 0.9995。建议核对该数值的批次归属与计算来源。复算索引提供十条记录的 input/total 和来源 SHA。 |
| C-R03 | [ADR 001 Addendum](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L114)；[历史复算记录](C-REVIEW-SOURCE-INDEX.json) | 将 11-18 旧批次的文章数量归因于该日新闻不可得，混淆了原已完成测量和之后优化版的复测失败。现存十个旧 Before 均 data_fetch.complete=true、ticker/news 非空、market_rows=252。建议分别叙述当时已完成的测量和后续复测的取数失败，明确各结论对应的运行批次。 |
| C-R04 | [ADR 001 Evidence](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L97)；[ADR 002 Evidence](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/002-context-layers-compaction-and-reinjection.md#L144)；[已入库统计](../evidence/cost01-2026-11-19/review/summary_revised.json) | 11-19 的 160315.8→147754.2、124466.1/147754.2 已随 PR #8 入库，不应继续全部标为 local/not in repo。建议将 11-19 结果链接到仓库证据目录，并单独注明旧相关性的来源。 |
| C-R05 | [ADR 001 alternatives](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/docs/architecture/adr/001-bound-cost-at-tool-calls.md#L83)；[分析师子图](https://github.com/Lukelalalalll/cs5351-group-project/blob/b88ac95021c65022bf6536108ea055c98292113e/src/tradingagents/graph/setup.py#L53) | max_tool_rounds 限制分析师工具轮次，降低它会提前要求分析师出报告；不是直接截断研究辩论。建议修正 would truncate the debate，保持分析师工具循环与研究辩论循环的概念边界。 |

## 经核对可以保留的设计

- ADR 001 和 ADR 002 均标为 Proposed，与工具调用预算、压缩器的设计状态一致。
- 蓝图将 InvestDebateState.debate_rounds 写为 list，与 state.py 一致；运行摘要中的同名计数为整数，二者不得混用。
- 收敛签名实际为规范化的 (stance, claim) 集合，不是只看 Bullish/Bearish 是否相同；建议蓝图展开 signature 的具体含义。
- ADR 002 采用可注入的估计函数、分工具类型摘要，以及保留 ToolMessage 本体、tool_call_id 和位置；这些是可离线核查的设计约束。
- COST-01 的 11-19 对照与所评版本中登记的 11-18 active baseline 分别列示。

## 评审结论

建议按 C-R01 至 C-R05 更新文档中的状态读取、数据来源和循环边界说明。
对应 B 转录的交叉批注见 [C-CROSS-ANNOTATIONS-B.md](C-CROSS-ANNOTATIONS-B.md)，
被评版本和复算依据见 [C-REVIEW-SOURCE-INDEX.json](C-REVIEW-SOURCE-INDEX.json)。
