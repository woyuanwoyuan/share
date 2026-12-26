# 5. 软件工程领域深潜

软件工程是质量看护创新最活跃的领域。2023—2026 年，行业从“AI 辅助写代码”走到“AI 参与评审、测试、发布与运维”，再走到“多智能体按 Spec 交付”的早期阶段。变化的核心不是模型能力，而是**看护对象从“代码”扩展为“代码—过程—工具”三层**：代码是否可信、过程是否可验证、AI 工具本身是否可靠 [软件工程简报](research/02-software-engineering.md)。

## 5.1 范式变化：变更供给超过人工评审能力

Meta 的数据是行业转折点的缩影：AI 使每个 diff 的显著代码行数同比 +105.9%、人均 diff 量 +51%，80% 以上增量来自 agentic AI，24 小时内获得评审的 diff 占比下降 [Meta RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)。当“生成”不再是瓶颈，**评审容量、测试选择、证据留存与责任分配**成为新的约束。

这解释了为什么头部公司的做法高度收敛：

- **不是“全量 AI 评审”，而是“风险分层 + 自动放行低风险 + 高风险增加证据”**（Meta RADAR、Anthropic 0/1/2 人审批、Microsoft 90% PR 覆盖但定位为“辅助”）。
- **不是“生成即完成”，而是“生成 → 过滤 → 确定性验证 → 独立验证 → 人工责任”**（Meta TestGen-LLM、蚂蚁三重防线、阿里 15-Agent 独立验证）。
- **不是“工具采购”，而是“Harness 工程”**：把规则、上下文、工具、权限、门禁、评测、审计做成智能体的运行环境。中国信通院 2026-09 将其概括为连接、编排、循环、效能、安全、评估优化六能力，基础/执行/保障/进化四层，L1—L5 成熟度 [CAICT](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)。

## 5.2 国际实践：风险校准、对抗式评审与形式化兜底

| 公司 | 核心做法 | 可引用数据/事实 | 启示 |
|---|---|---|---|
| Meta | RADAR：来源分类 → 静态启发式 → Diff Risk Score → LLM 评审 → 确定性验证；runbook 治理、阈值可配置、可暂停/回退 | 53.5 万+ diff 评审、33.1 万+ 自动落地、峰值 2.5 万/日；批准率 60.31%；回滚率约为非 RADAR 的 1/3、生产事故率约为 1/50；中位关闭时间快约 4.3 倍 [RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493) | 风险分层 + 可暂停 + 逐步扩量，是规模化评审的工程结构 |
| Google | AutoCommenter 学习并执行编码最佳实践；Jules critic 在完成前对抗式评审；TAP 推测性测试；CodeMender 安全修复 | AutoCommenter 覆盖数万开发者，“有用率”目标 80%，但 A/B 显示评审总时长无显著变化 [AutoCommenter](https://ar5iv.labs.arxiv.org/html/2405.13565)；Jules critic 首版为 one-shot、只标记不修复 [Jules](https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/)；TAP 以 Transition Prediction 优先发现新破坏 [TAP](https://ieeexplore.ieee.org/abstract/document/10988976)；CodeMender 六个月内向开源项目提交 72 个安全修复 [CodeMender](https://deepmind.google/blog/introducing-codemender-an-ai-agent-for-code-security) | AI 评审可提升质量，但不自动消除评审瓶颈；对抗式 critic 与测试调度是补充而非替代 |
| Microsoft/GitHub | AI review 助手覆盖内部 90%+ PR；GitHub Copilot code review 规模化；以“可操作反馈/沉默”作为生产信号 | 微软每月影响 60 万+ PR [Microsoft](https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/)；GitHub 累计 6,000 万次评审，71% 给出可操作反馈、29% 沉默，平均 5.1 条评论 [GitHub](https://github.blog/ai-and-ml/github-copilot/60-million-copilot-code-reviews-and-counting/) | 评审工具的目标函数是“人时最小化且回滚/事故不上升”，不是评论数量 |
| Amazon/AWS | 自动推理与形式化方法：TLA+/TLC、Cedar、Zelkova；Lean + LLM 探索 | 自动化推理组十年，生产服务每天处理数十亿次查询；Tiros 支撑 Inspector 网络可达性分析，Zelkova 支撑 IAM 策略分析 [Amazon ARG](https://www.amazon.science/blog/a-decade-of-mathematical-certainty-reflections-on-the-automated-reasoning-group) | 对安全/基础设施关键不变量，“证明”与“测试”是互补两层；不能用覆盖率替代 |
| Uber/Netflix | 平台默认检查 + 影子验证 + 生产混沌；Netflix ChAP、Data Canary | Uber Michelangelo 承载 400+ 用例、每月 2 万+ 训练任务、峰值每秒 1,500 万+ 实时预测；Netflix Data Canary 用生产流量验证元数据转换，10 分钟内发现问题并阻断 [Uber](https://www.uber.com/blog/raising-the-bar-on-ml-model-deployment-safety/)、[Netflix](https://netflixtechblog.com/the-data-canary-how-netflix-validates-catalog-metadata-18b699d58e36) | 模型与数据需要“右移”看护；离线好不代表线上好 |
| Anthropic（自报） | Claude Code 约 90% 代码由 Claude 编写；六层检查；风险分级 0/1/2 人审批；agent 批准不算人类批准；批准只对特定 commit 有效；事故转每日 eval | 2026 年 6—9 月合并 PR 翻倍以上、回退占比降 40% 以上；内部 PR 实质评审意见从 16% 升至 54% [Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/) | 高风险场景需要“人承担最终责任”；AI 评审的噪声与收敛性必须治理 |

**Google AutoCommenter 的启示**尤其重要：它证明 LLM 可以学习并执行数百条编码最佳实践，且“有用率”可以从 54% 提升到 80%；但 A/B 显示评审总时长没有显著变化。也就是说，**AI 评审的价值主要在“质量与一致性”，而不是“直接省掉评审时间”**。真正节省时间的是风险分层、测试选择、小批量提交与作者侧反馈。

## 5.3 国内实践：平台、规模与“可验证性”

| 公司/机构 | 核心做法 | 可引用数据/事实 | 启示 |
|---|---|---|---|
| 华为 | 可信软件工程：把编码军规、缺陷库、修复经验注入生成前上下文；Code Check Subagent；分层自动化测试 + 精准测试 + 灰度 | 提出“创造性中的确定性”与“过程中的可验证性”；长程任务准确率 80%+；AI 生成代码缺陷/漏洞增加、复杂遗留系统收益低于预期，瓶颈在需求理解与软件规划 [华为](https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk) | 质量要“内建”到生成过程，而不是事后检查；确定性来自工程约束，不是模型 |
| 腾讯 | CodeBuddy/WorkBuddy；WeTest QAgent；质量门禁；Harness 工程（P0—P6 阶段、TDD、根因先行、运行证据、独立 SubAgent 评分 ≥95） | 2025 年 50% 新增代码由 AI 辅助、评审 AI 参与度 94%、28% 缺陷由 AI 发现并被采纳、有效问题检出 +44%；全年修复 540 万+ Bug/漏洞 [腾讯](https://finance.sina.com.cn/tech/it/2025-10-24/doc-infuyrfq6957124.shtml)；门禁“审批可被说服、门禁不可绕过” [腾讯门禁](https://developer.aliyun.com/article/1788287) | 平台 + 门禁 + 评测的组合；质量门禁是机制，不是流程 |
| 字节/火山 | TestGPT-Server 自动测试微服务 API；AgentKit 以 Spec 驱动多 Agent 交付，含权限、沙箱、Skills/MCP、质量门禁、观测评测 | TestGPT-Server 已在字节部署 [TestGPT-Server](https://dl.acm.org/doi/10.1145/3696630.3728545)；AgentKit 以交付周期、一次通过率、人工介入率、缺陷度量自治等级 [AgentKit](https://aicon.infoq.cn/202612/beijing/presentation/7416) | 从“编码提效”走向“端到端交付”；Spec 是人机共同任务合约 |
| 蚂蚁 | 预发接口自测两个 skill + 三重防线；SAST 评估研究；金融大模型与 HOP 外部核验 | 8 节点执行链脚本化、约 4—8 倍压缩；“落盘即凭证、关卡硬拦截、执行后审查”；拟引入独立对抗 Agent [蚂蚁](https://juejin.cn/post/7716590387712983074) | 证据链与脚本兜底；生成与验证分离 |
| 微众 | Text2SQL/ChatBI 评测体系：上下文相关性、忠实度、召回、可执行性、性能、输出稳定性、合规底线 | 以“评测驱动智能体进化”；覆盖 RAG 准确性、幻觉、采纳率、可执行性、性能与合规 [微众](https://www.qecon.com.cn/AI-BJ2025) | 金融场景的评测要覆盖“业务能力 + 安全底线” |
| 小红书 | GUI Agent 三层分离：意图理解与规划 → 探索生成可泛化用例 → 轻量稳定执行；页面路径图谱 | 1,000+ 页面、数万条边；2026 年春节大促自动化用例覆盖率约 75%、AI 生成用例约占人工用例的 92%、可执行覆盖率约 66%、存量路径约 95%、执行稳定性约 98% [小红书](https://www.shaqiu.cn/article/58) | 业务地图/知识库 + 受限探索，比纯 ReAct 更稳 |
| 百度 | 文心快码多 Subagent：生成、代码审查、测试、安全互相校验；安全智能体覆盖需求澄清、编码、单测、合规、部署 | 安全智能体覆盖全流程；多 Subagent 互相校验 [百度](https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk) | 安全不是最后一步，而是贯穿生成与验证 |
| 阿里云/蚂蚁 | 通义灵码；Agentic Testing Service；15-Agent 研发小组 | 用友 AI 代码生成占比 37%、采纳率 30%、评审覆盖率提升 30%+；蔚来 AI 生成代码占比超 30%；15-Agent 在 19 道基准题中约 10 道追平专家、5 道接近，周期从一个月缩至一周内；仍有“改一个 Skill 导致另一用例回归”等问题 [阿里](https://cloud.tencent.com.cn/developer/article/2781669) | 多 Agent 交付要交付“证据 + trace”，而不是只交付代码 |

**国内实践的共同点**：平台化（CodeBuddy、WeTest、AgentKit、通义灵码）、门禁化（质量门禁、Harness P0—P6、独立 SubAgent）、评测化（微众 Text2SQL、蚂蚁证据链、CAICT 成熟度）。与美国大厂相比，国内更强调“平台 + 规模 + 标准评估”，美国更强调“研究 + 产品化 + 风险校准”；两者正在收敛到同一套“Spec + 门禁 + 独立验证 + 证据”的框架。

## 5.4 机制拆解：AI 评审、测试生成与溯源

### 5.4.1 AI Review：单遍与对抗式不是二选一

- **单遍评审**胜在时延与成本，但容易漏掉边界条件、逻辑错误与“看起来合理”的假设。
- **对抗式 critic**（Jules、CriticGPT、阿里 Judge/Verify、蚂蚁拟议对抗 Agent）以怀疑者姿态复核，提升召回，但增加时延与误报。
- **确定性验证**（测试、类型检查、静态分析、形式化、SLO）是最终兜底。
- **落地分层**：低风险、模式化变更走“自动评审 + 确定性验证”；中高风险走“AI 初审 + 人类/独立 critic 复核”；任何自动放行都必须可回滚、可暂停。

**评审的“沉默权”**：GitHub 29% 的评审不输出评论，以避免噪声淹没开发者；腾讯 94% 的评审 AI 参与度、28% 的缺陷采纳率说明规模化可行，但“采纳且被解决”才是关键 [GitHub](https://github.blog/ai-and-ml/github-copilot/60-million-copilot-code-reviews-and-counting/)、[腾讯](https://finance.sina.com.cn/tech/it/2025-10-24/doc-infuyrfq6957124.shtml)。

### 5.4.2 AI 测试生成：先证明，再放行

有效模式高度一致：**生成 → 多层过滤器/证据校验 → 只保留可证明有效的产出 → 回写知识**。

- Meta TestGen-LLM：75% 可构建、57% 稳定通过、25% 提升覆盖、73% 建议被接受 [TestGen-LLM](https://dl.acm.org/doi/10.1145/3663529.3663839)。
- 字节 TestGPT-Server：LLM 解析接口/代码语义 + 定向请求 + 引导式 fuzzer [TestGPT-Server](https://dl.acm.org/doi/10.1145/3696630.3728545)。
- 蚂蚁：用关键日志断言拦住“返回值正确但走了降级分支”的假通过，强调“落盘即凭证” [蚂蚁](https://juejin.cn/post/7716590387712983074)。
- 汇丰：业务约束 Harness 下，40 个代码仓的幂等性独立实现率 >90%；但通用 Agent 生成测试可能漏业务顺序与边界 [汇丰](https://www.shaqiu.cn/tracking/practice%3ashaqiu-zhiku%3aagentic-sdlc-dhfgnb-mruas93w)。

### 5.4.3 TIA、形式化与溯源

- **测试影响分析/精准测试**：Google TAP、Meta 预测性测试选择（论文称降低约一半测试基础设施成本、仍捕获 >95% 失败）、腾讯“快/慢门禁” [TAP](https://ieeexplore.ieee.org/abstract/document/10988976)、[PTS](https://dl.acm.org/doi/10.1109/ICSE-SEIP.2019.00018)。
- **形式化验证**：Amazon ARG 的 Tiros/Zelkova、Lean+LLM；Google CodeMender 的 72 个上游修复；DARPA AIxCC 的自主“找洞—修洞” [Amazon ARG](https://www.amazon.science/blog/a-decade-of-mathematical-certainty-reflections-on-the-automated-reasoning-group)、[CodeMender](https://deepmind.google/blog/introducing-codemender-an-ai-agent-for-code-security)。
- **AI 代码溯源**：三类现实做法——来源分类（人工/确定性 codemod/AI codemod/runbook）、过程留痕（AI 会话、评审、测试、trace）、复用与版权控制（公共代码匹配、许可证）。代码水印作用有限，溯源更应依赖“来源分类 + 变更证据 + 构建/制品来源”的组合。

## 5.5 Agentic SDLC：2026 年的前沿

2026 年，行业开始从“AI 辅助编码”走向“多智能体按 Spec 交付”。中国信通院《驾驭工程》把它概括为：**为智能体建立约束规则、反馈闭环与治理体系，实现从“人指挥机器”到“机器在边界内自主执行”**。其核心不是“更多 Agent”，而是“可执行、可约束、可验证、可反馈”的工程环境 [CAICT](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)。

| 要素 | 做法 | 代表实践 |
|---|---|---|
| Spec 合同 | 目标、边界、依赖、验收标准、证据要求；人机共同理解 | 字节 AgentKit、JPM ARC-V、HSBC 业务约束 Harness |
| 权限与沙箱 | 身份、最小权限、工具白名单、沙箱运行、数据/指令隔离 | AgentKit、CAICT 驾驭工程、云原生 AgentOps |
| 多 Agent 编排 | 探索、实现、验证、评估分工；执行与评估角色隔离 | 阿里 15-Agent、腾讯 Harness、CAICT 四类智能体 |
| 质量门禁 | TDD、根因先行、运行证据、独立 SubAgent 评分、Human Gate | 腾讯 P0—P6、阿里 Human Gate、字节质量门禁 |
| 观测与评测 | 全链路 trace、工具调用正确性、评测集、红队、成本/时延 | AgentKit、阿里完整 trace、CAICT L1—L5 |
| 自治等级 | 以交付周期、一次通过率、人工介入率、缺陷逐步提升自治 | 字节 AgentKit、CAICT L1—L5 |

**一个反直觉的发现**：多 Agent 的瓶颈往往不在“代码生成”，而在“交接处的证据丢失”。阿里 15-Agent 的实践表明，交付物必须包含测试报告、审查证据、阻塞信息与完整运行 trace；否则验收时无法判断“这个 diff 是实现符合 Spec，还是恰好跑通了那个测试” [阿里](https://cloud.tencent.com.cn/developer/article/2781669)。另一个问题是“改一个 Skill，当前用例过了，另一条悄悄回归”——这说明 Agent 体系本身也需要回归测试与版本管理。

## 5.6 度量：从“产出计数”到“结果与验证”

| 层次 | 指标 | 公开数据/示例 | 使用要点 |
|---|---|---|---|
| 交付结果 | 部署频率、前置时间、变更失败率、恢复时间、返工率 | DORA 2024/2025；AI 与吞吐正相关、不稳定性上升 | 按 AI 采用率分组做纵向对比，避免个体效率替代组织结果 |
| 安全结果 | 回滚率、生产事故率、缺陷逃逸率 | RADAR 回滚率 1/3、PI 1/50；Anthropic 回退占比降 40%+（自报） | 按严重度与“是否 AI 参与”归因；公开数据稀少，应自建基线 |
| 供给与采用 | AI 代码占比、AI 评审参与度 | 微软 20%—30%；Google 75%（媒体）；腾讯 50% 新增代码、评审 AI 94% | 口径差异极大；只是采用度，不等于质量 |
| 评审有效性 | 采纳率、有效问题检出、正向反馈 | GitHub 71% 可操作/29% 沉默；腾讯 28% 缺陷采纳、+44% 检出 | 关注“采纳且被解决”，而非评论数；设“沉默率”与“误报率” |
| AI 工具自身 | 基准通过率 + 生产信号 | SWE-bench Pro 公开集最高 43.6%、商业子集最高 17.8%；AIDev 中 agent PR 接受率更低 | 基准有污染与过拟合风险；需“离线 eval + 线上影子/灰度 + 抽检” |
| 测试健康 | 覆盖率、flaky、变异得分 | TestGen-LLM 25% 增覆盖；WQR 自动化覆盖约 1/3；小红书执行稳定性约 98% | 覆盖率不是目标，用“有效断言 + 稳定性 + 变异杀伤”替代单一覆盖率 |

**一个必须警惕的数字**：Veracode 2025 报告称，45% 的 AI 生成代码样本含安全缺陷（厂商研究，样本与方法需审视）[Veracode](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals)。它提醒我们：生成侧的安全问题不能指望“通用评审”解决，必须用专门的安全门禁与红队。

## 5.7 本章判断

1. **AI 评审的价值在“质量与一致性”，不在“直接省时间”。** Google AutoCommenter 的 A/B 结果说明，评审总时长未必下降；真正省时间的是风险分层、测试选择、小批量提交与作者侧反馈。
2. **“AI 代码占比”是采用度指标，不是质量指标。** 必须与返工率、生产事故率、缺陷逃逸率、评审等待时间配对观察，否则会奖励“多产代码”而非“多交付价值”。
3. **AI 测试的成败在过滤器，不在生成量。** “可构建、稳定通过、提升覆盖/变异杀伤”应成为最低门槛；否则只是把噪声塞进测试套件。
4. **Agentic SDLC 的核心是 Harness，不是 Agent。** Spec、权限、沙箱、门禁、独立验证、观测、评测、预算与熔断，才是让多 Agent 交付可信的关键。
5. **国内外的差距在“证据与治理”，不在“模型”。** 谁能把 AI 产出纳入可审计的证据链、谁能让独立验证真正独立、谁能让门禁不可绕过，谁就能把 AI 的生产力转化为可交付的质量。
