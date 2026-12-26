# 附录 A 术语表

| 术语 | 定义 |
|---|---|
| 质量看护（Quality Guardianship） | 贯穿需求—设计—开发—测试—发布—运行—复盘的全链路质量治理体系，包含预防、门禁、观测、应急、复盘与反馈 |
| 质量门禁（Quality Gate） | 在状态转换处设置的、不可绕过（或难以绕过）的自动化/人工判据集合；门禁对象是状态转换，不是代码 |
| 证据链（Evidence Chain） | 从需求 ID 到设计、代码、测试、发布、运行、事故的可追溯记录与机器可读证据 |
| 质量左移/右移 | 左移：把缺陷预防与验证前移到需求/设计/代码；右移：在生产中通过灰度、可观测、混沌与反馈验证 |
| AI for Quality | 用 LLM/Agent/ML 增强评审、测试生成、故障定位、根因分析、自愈 |
| Quality for AI | 保证 AI 生成物（代码、测试、模型、Agent、运维动作）可信、安全、可审计 |
| 验证税（Verification Tax） | 开发者花在审查、验证 AI 输出上的额外时间成本；DORA 2026 指出的 AI 投资主要直接障碍 |
| 驾驭工程（Harness Engineering） | 为智能体建立运行环境、约束规则、工具权限、反馈闭环与治理体系的系统工程方法 |
| 模型风险管理（MRM） | 模型清单与分级、独立验证、持续监控与退出的治理框架 |
| 评测集（Eval Set / Golden Set） | 按场景与风险分层、版本化、可复现的输入—期望输出集合；LLM/Agent 时代的“测试用例” |
| LLM-as-judge | 用 LLM 对 LLM 输出进行评分/比较的评测方法；存在位置、冗长、自我增强等偏差 |
| RAG 忠实度 | 答案是否由检索上下文支持；常用 RAGAS 等无参考评测 |
| 幻觉（Hallucination） | 模型生成无依据或错误陈述；需按任务/数据集定义与度量 |
| 提示注入（Prompt Injection） | 通过输入、检索内容或工具返回操纵模型行为的攻击；OWASP LLM01 |
| 红队（Red Teaming） | 以对抗视角系统测试模型/Agent/系统的安全与鲁棒性 |
| Agentic SDLC | 由多智能体参与需求、设计、实现、测试、评审、发布、运维的软件交付模式 |
| 自治等级（Autonomy Level） | 从“工具辅助”到“受控自治”的分级；决定门禁强度、人工介入方式与责任分配 |
| SBOM | 软件物料清单；列出组件、依赖、许可证与版本 |
| SLSA | 软件供应链级别；提供构建/源码来源与证明的框架 |
| Sigstore | 开源签名与透明日志工具链（cosign/Fulcio/Rekor） |
| 策略即代码（Policy as Code） | 用代码/配置表达安全、合规、架构与发布策略，并在 CI/准入/运行期自动执行 |
| 渐进交付（Progressive Delivery） | 通过金丝雀、蓝绿、Feature Flag、流量切换等逐步放量并自动暂停/回滚 |
| SLO / 错误预算 | 服务等级目标；错误预算 = 1 − SLO；用于发布冻结、自动暂停/回滚 |
| 混沌工程（Chaos Engineering） | 以受控实验注入故障，验证系统稳态与韧性 |
| 可观测性（Observability） | 通过 metrics/logs/traces/profiles 理解系统内部状态的能力 |
| AIOps | 用 AI/ML 做告警降噪、异常检测、根因分析、自愈 |
| 模型漂移（Model Drift） | 数据分布、模型行为或性能随时间变化；需持续监控与再验证 |
| 双跑（Parallel Run） | 新老系统/模型并行运行并比对结果，跑平后再切流 |
| 幂等（Idempotency） | 同一请求重复执行结果一致；金融交易与 Agent 工具调用的关键属性 |
| 四眼原则 | 职责分离、交叉复核、双签；高风险变更与模型验证的常用控制 |
| 三线模型 | 第一线拥有并管理风险；第二线提供专业支持与挑战；第三线独立确认 |

# 附录 B 质量门禁清单（可按行业裁剪）

> 使用说明：本清单是“最小集”，不是强制标准。组织应按风险分级、监管要求与系统重要性增删；每条门禁应有 owner、证据、例外与到期。

**需求**

- □ 需求有唯一 ID、业务目标、验收标准（含边界/异常）
- □ 非功能需求可测（性能、可用性、安全、合规、可运维）
- □ 需求风险分级（业务/合规/数据/AI 影响）已完成
- □ 高风险需求有业务/合规/风险签核
- □ 需求到设计/代码/测试/发布/运行的追溯链接已建立
- □ 变更单有影响分析与回归范围

**设计**

- □ 架构/设计评审完成，ADR 记录决策与权衡
- □ 威胁模型覆盖数据流、信任边界与高风险项处置
- □ NFR 有预算与验证方法（延迟分位、SLO、RTO/RPO）
- □ 可测试性/可观测性/可运维性方案明确
- □ 接口契约、数据模型、权限模型已评审
- □ 安全/合规/隐私评审完成

**开发**

- □ PR 小批量、有描述、关联需求/工单
- □ AI 生成代码有来源/会话/模型标注
- □ AI 评审 + 人工评审完成；高风险有独立评审
- □ CI 通过；SAST/SCA/密钥/许可证扫描通过
- □ 单测/契约测试覆盖变更；覆盖/变异达标
- □ 构建产物有 SBOM、签名、provenance
- □ 无高危漏洞/密钥泄露；例外有 owner 与到期
- □ 合并队列通过；分支保护生效

**测试**

- □ 测试计划基于风险；高风险路径有独立验证
- □ 关键路径覆盖与变异得分达标；无“空断言/假通过”
- □ TIA 有全量/主干兜底；flaky 已隔离并限期修复
- □ 契约测试通过；测试数据隔离、脱敏、可复现
- □ 性能/全链路压测通过；SLO/预算达标
- □ 混沌/容灾实验通过；RTO/RPO 实测
- □ 安全测试（SAST/DAST/IAST/红队）通过；无 P0/P1
- □ UAT 签核；业务/合规验收完成

**发布**

- □ 发布门禁：测试、SAST/SCA、SBOM、签名/来源、SLO 预检通过
- □ 高风险变更有人工签核（双人/合规/业务）；AI 不代签
- □ 灰度/金丝雀方案、监控指标、停止条件、回滚预案就绪
- □ 数据库迁移/配置变更可回滚；双跑/对账方案就绪
- □ Feature Flag 有 owner、到期、审计
- □ 变更单/审批/发布记录完整
- □ 投产窗/值守/应急预案就绪

**运行**

- □ 可观测性覆盖 metrics/logs/traces；SLO/告警已配置
- □ 错误预算策略生效；自动暂停/回滚可用
- □ AI/Agent 动作有权限、审批、dry-run、审计、停止条件
- □ 模型/数据/提示/工具版本可追溯；漂移监控已配置
- □ 人工复核/接管流程明确；升级路径有效
- □ 事件分级、响应、报告流程就绪

**复盘**

- □ 复盘完成（无责、根因、contributing factors）
- □ 行动项有 owner、期限、验收
- □ 新增回归测试/eval/规则/门禁
- □ 复发率、行动项关闭率已度量
- □ 经验已回写知识库/培训

# 附录 C 指标字典（精选）

| 指标 | 定义/公式 | 采集 | 用途 | 注意 |
|---|---|---|---|---|
| 部署频率 | 单位时间部署到生产的次数 | CI/CD/发布系统 | 交付吞吐 | 按应用统计，不跨异构系统横比 |
| 变更前置时间 | 从提交到生产运行的时间 | 版本控制/CI/CD | 交付吞吐 | 关注等待与评审环节 |
| 变更失败率 | 需立即干预（回滚/热修）的部署占比 | 发布/事故系统 | 交付稳定性 | 防止“只求快” |
| 失败部署恢复时间 | 失败部署到恢复服务的时长 | 事故/发布系统 | 恢复能力 | 取代 MTTR 的 DORA 口径 |
| 部署返工率 | 因生产事故而发生的计划外部署占比 | 发布/事故系统 | AI 提量后的关键指标 | 2024 年新增第五指标 |
| 缺陷逃逸率（EDR） | 上线后发现缺陷/缺陷总数（设时间窗） | 缺陷/事故系统 | 左移与测试有效性 | 按严重度与来源归因 |
| 质量成本（CoQ） | 预防 + 鉴定 + 内部失败 + 外部失败成本 | 财务/质量系统 | 把质量转成财务语言 | 外部失败通常最贵 |
| 测试覆盖率 | 被执行的代码行/分支占比 | 覆盖率工具 | 测试充分性的必要不充分条件 | 不能单独作为目标 |
| 变异得分 | 被杀死变异体/总变异体 | 变异测试工具 | 检验断言有效性 | 成本高，适合核心模块 |
| flaky 率 | flaky 用例占比或 flaky 运行占比 | 测试平台 | 测试健康 | 先治理再谈门禁 |
| SLO 达成率 | 满足 SLO 的时间/请求占比 | 监控/可观测 | 可靠性 | 与业务黄金指标绑定 |
| 错误预算 | 1 − SLO | 监控/SLO 平台 | 发布冻结/自动暂停 | 预算策略要可执行 |
| MTTD / MTTR | 检测时长 / 恢复时长 | 事故/监控 | 运行响应 | 与“失败部署恢复时间”区分 |
| 事故复发率 | 重复根因事故占比 | 事故/复盘 | 复盘有效性 | 复发率检验是否真改 |
| AI 代码占比 | AI 生成并被采纳的代码/新增代码 | IDE/评审/仓库 | 采用度 | 不是质量指标；与返工率配对 |
| AI 评审采纳率 | 被采纳或标记有用的 AI 建议/总建议 | 评审平台 | 工具有效性 | 结合“是否解决”与缺陷/返工 |
| 幻觉率 | 含无依据/错误陈述的样本占比 | 评测/线上抽检 | LLM 质量 | 任务/数据集相关，不可简单横比 |
| 评测集通过率 | 通过用例/评测集用例 | 评测平台 | 发布门禁 | 冻结 golden set + 线上抽检 |
| 红队通过率 | 未发现高危问题的红队用例占比 | 红队报告 | 安全/鲁棒性 | 先定义攻击面与严重度 |
| 提示注入拦截率 | 被拦截/识别的攻击样本/总攻击样本 | 护栏/红队 | 安全 | 含绕过集、持续更新 |
| 模型漂移 | 数据/预测/性能衰减 | 模型监控 | 再训练/回滚 | 设阈值、抽样复核 |
| SBOM 覆盖率 | 有 SBOM 的制品/总制品 | 供应链平台 | 供应链透明 | 覆盖传递依赖；是清单不是证明 |
| 签名/来源证明覆盖率 | 有签名或 provenance 的制品/总制品 | 供应链平台 | 来源可信 | 签名不证明无漏洞 |
| 高危/KEV 修复时长 | 发现到修复的时间 | 漏洞管理 | 风险修复 | 按暴露面/可利用性分层 |
| Agent 任务成功率 | 成功完成任务的轨迹/总轨迹 | 评测/生产 | Agent 可靠性 | 配合 pass^k 稳定性 |
| pass^k | k 次运行均成功的概率 | Agent 评测 | 多次运行可靠性 | 比单次成功率更能反映稳定性 |
| 策略违规率 | 违反业务/安全策略的轨迹占比 | Agent 评测/审计 | 合规 | 需与人工接管率同看 |
| 人工接管率 | 需要人工介入的轨迹占比 | 生产/评测 | 自治水平 | 越高不一定越差，需看任务风险 |

# 附录 D 主要参考资料

> 完整参考文献见 `research/01-finance.md` 至 `research/06-organization-metrics.md`。以下为报告引用的核心来源（按主题分组，均为公开可访问链接）。

**标准与监管**

- ISO/IEC 25010:2023 — https://www.iso.org/standard/78176.html
- ISO/IEC 25059:2023 — https://www.iso.org/standard/80655.html
- ISO/IEC/IEEE 29119-1:2022 — https://www.iso.org/standard/81291.html
- ISO/IEC 42001:2023 — https://www.iso.org/standard/81230.html
- NIST AI RMF 1.0 — https://www.nist.gov/itl/ai-risk-management-framework
- NIST AI 600-1 — https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence
- EU AI Act — https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng
- EU DORA — https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng
- Fed SR 26-2 — https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
- OCC Bulletin 2026-13 — https://occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html
- 中国 NFRA 金发〔2026〕8 号 — https://www.nfra.gov.cn/en/view/pages/ItemDetail.html?docId=1264488
- T/BFIA 056-2025 — https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html
- YD/T 6485-2025 — https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html
- 中国信通院《驾驭工程》 — https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm
- OWASP LLM Top 10 2025 — https://genai.owasp.org/llm-top-10/

**行业报告与调查**

- DORA 2024 — https://services.google.com/fh/files/misc/2024_final_dora_report.pdf
- DORA 2025 — https://dora.dev/research/2025/dora-report/
- DORA ROI 2026 — https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf
- World Quality Report 2025-26 — https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf
- CNCF 2025 年度调查 — https://www.cncf.io/announcements/2026/01/20/kubernetes-established-as-the-de-facto-operating-system-for-ai-as-production-use-hits-82-in-2025-cncf-annual-cloud-native-survey/
- METR 研究 — https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/
- GitClear 2025 — https://www.gitclear.com/ai_assistant_code_quality_2025_research
- Veracode 2025 — https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals

**论文与工程实践**

- Meta RADAR — https://dl.acm.org/doi/10.1145/3832783.3834493
- Google AutoCommenter — https://ar5iv.labs.arxiv.org/html/2405.13565
- JPMorgan ARC-V — https://dl.acm.org/doi/abs/10.1145/3803437.3805221
- Meta TestGen-LLM — https://dl.acm.org/doi/10.1145/3663529.3663839
- ByteDance TestGPT-Server — https://dl.acm.org/doi/10.1145/3696630.3728545
- Google Jules critic — https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/
- Google Speculative Testing — https://ieeexplore.ieee.org/abstract/document/10988976
- Amazon Automated Reasoning — https://www.amazon.science/blog/a-decade-of-mathematical-certainty-reflections-on-the-automated-reasoning-group
- Microsoft AI code review — https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/
- GitHub Copilot code review — https://github.blog/ai-and-ml/github-copilot/60-million-copilot-code-reviews-and-counting/
- Anthropic code review — https://claude.dev/blog/solving-code-review-at-anthropic/
- The Software Engineering Factory — https://arxiv.org/html/2611.21623
- 腾讯质量门禁 — https://developer.aliyun.com/article/1788287
- 腾讯 Harness 工程 — https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md
- 字节 AgentKit — https://aicon.infoq.cn/202612/beijing/presentation/7416
- 阿里云 15-Agent — https://cloud.tencent.com.cn/developer/article/2781669
- 汇丰 Agentic SDLC — https://www.shaqiu.cn/tracking/practice%3ashaqiu-zhiku%3aagentic-sdlc-dhfgnb-mruas93w

**公司/机构案例**

- 华为 AI 软件工程 — https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk
- 工商银行 — https://www.mpaypass.com.cn/news/202604/08100524.html
- 建设银行 MRM — https://www.theasianbanker.com/updates-and-articles/best-ai-ml-model-management-platform-initiative-in-asia-pacific-for-integrates-and-efficient-ai-platform-2025
- 招商银行 — https://www.mpaypass.com.cn/news/202604/13104207.html
- 四川银行 — https://mp.weixin.qq.com/s?__biz=MjM5NDI3ODI4OQ==&mid=2650934678&idx=2&sn=cf832e6c876d0b8e59e77cf08ee65aee
- 微众银行 — https://www.qecon.com.cn/AI-BJ2025
- 蚂蚁 HOP — https://news.qq.com/rain/a/20250728A04D8M00
- DBS — https://www.dbs.com/annualreports/2025/cio-statement.html
- HSBC — https://www.hsbc.com/who-we-are/hsbc-and-digital/hsbc-and-ai/transforming-hsbc-with-ai
- Citi GenAI Quality Engineer — https://jobs.citi.com/job/pune/generative-ai-quality-engineer-assistant-vice-president/287/102161051536

# 附录 E 来源可信度与研究方法说明

**研究团队与方法**：本报告由 1 名 Lead 智能体统筹、6 名方向研究员并行调研，再经交叉验证与综合撰写。六条调研线分别为：金融行业、软件工程、云原生、标准治理、端到端流程、组织度量。每条线均产出独立简报（`research/01-06`），包含更完整的案例、数据与参考文献；Lead 负责事实核对、去重、对照与综合。

**证据分级**：A 级为监管/标准原文与同行评审论文；B 级为公司官方博客/年报/技术报告；C 级为权威媒体、会议演讲、招聘信息；D 级为搜索摘要/社区整理。正文中的关键事实优先使用 A/B 级来源；C 级来源会标注“据转述”；D 级仅作线索。

**主要局限**：

1. 大厂内部数据多为自报或会议披露，缺少统一口径与独立审计；不能直接跨公司横比。
2. DORA、WQR、METR 等研究多为相关性或特定样本，不能直接推出因果；企业应自建基线与对照实验。
3. 2026 年中国新标准、监管文件与行业报告发布不久，缺少独立大样本效果验证。
4. 部分 PDF/付费标准未能直接抓取，依据目录、摘要与转载解读；具体合规决策请以原文为准。
5. 本报告未覆盖证券、保险的同等深度案例，也未覆盖中小企业低成本落地方案；这些是后续可补的方向。

**使用建议**：把本报告当作“决策框架 + 案例地图”，而不是“现成答案”。落地时先做基线与风险分级，再选 1—2 个试点，跑通“需求 ID → Spec → 代码 → 测试/eval → 发布 → 运行 → 复盘 → 规则更新”的闭环，再扩规模。

**免责声明**：本报告基于公开资料，不构成合规、投资或采购建议；具体实施请结合机构实际、最新监管要求与专业意见。
