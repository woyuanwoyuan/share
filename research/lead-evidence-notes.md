# Lead 证据笔记（补充六条调研线，用于最终报告交叉验证）

> 说明：本文件是 Lead 自行检索到的补充证据与关键原文摘录；最终报告引用前会再次核对。所有 URL 为检索时来源。

## 1. 研发效能与 AI 质量（DORA / WQR / 厂商数据）

- DORA 2024（State of DevOps）：AI 采用率每提高 25%，交付吞吐预计下降 1.5%、交付稳定性预计下降 7.2%（原文：“an estimated 1.5% reduction for every 25% increase in AI adoption... an estimated 7.2% reduction for every 25% increase in AI adoption”）。
  - https://services.google.com/fh/files/misc/2024_final_dora_report.pdf
- DORA 2025（State of AI-assisted Software Development）：约 90% 技术从业者使用 AI，80%+ 认为提效，约 30% 对 AI 生成代码信任度低/不信任；AI 采用与吞吐、产品表现正相关，但与交付不稳定性仍呈负相关。来源：DORA 2025 年回顾与二次引用。
  - https://dora.dev/insights/dora-2025-year-in-review/
  - TechTarget 报道：https://www.techtarget.com/news/Google-DORA-Software-delivery-caught-up-to-AI-coding-tools/857536/
- DORA 2026 ROI 报告：AI 是“放大器”，回报取决于组织系统成熟度；最大直接障碍是“verification tax”（验证税，开发者花在审查 AI 输出上的时间）；“trust in AI”是基础能力，信任低会加深 J 曲线。
  - https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf
  - InfoQ 报道：https://www.infoq.com/news/2026/05/dora-roi-ai-assisted-dev-report/
- World Quality Report 2025-26：AI 非采用者 4%→11%；仅 15% 企业规模化 AI；自动化覆盖率平均约 1/3 用例；95% 组织用 GenAI 生成测试数据；GenAI 多用于项目级小活动，尚未成为战略伙伴。
  - https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf

## 2. 软件工程大厂证据

### Meta RADAR
- ML 风险分 + 确定性验证，覆盖 535K+ RADAR-reviewed diffs。
- revert rate 为非 RADAR 的 1/3；生产事故率为 1/50；中位关闭时间快 4.3 倍；review wall time 降 35%。
- AI 辅助编码：每 human-landed diff 行数同比 +105.9%；人均 diff 量 +51%；agentic AI 贡献 80%+ 增长，review 成瓶颈。
  - https://dl.acm.org/doi/pdf/10.1145/3832783.3834493

### Google
- AutoCommenter（AIware 2024 / FSE 相关）：LLM 学习并执行编码最佳实践，覆盖 C++/Java/Python/Go，部署到数万开发者；生成约 68% 人类常引用最佳实践的评论；useful ratio 先约 54%，独立人工评分约 60%，移除 17 个不可操作 URL + 更新摘要后达到 80% 目标；A/B 显示对 review 总时长/迭代次数无显著变化，编码速度略有提升。
  - https://ar5iv.labs.arxiv.org/html/2405.13565
  - ACM：https://dl.acm.org/doi/10.1145/3664646.3665664
- Gemini Code Assist for GitHub：在 PR 流程中做 AI code review agent。
  - https://cloud.google.com/blog/topics/developers-practitioners/read-doras-latest-research-on-software-excellence
- Jules critic：每个变更在完成前经对抗式审查（critic augmented generation）。
  - https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/
- Speculative Testing at Google with Transition Prediction（ICST 2025）：postsubmit speculative cycles，优先发现新的 breakage，缓解 CI 延迟。
  - https://ieeexplore.ieee.org/abstract/document/10988976
- “AI in Software Engineering at Google: Progress and the Path Ahead” (AIware 2024 invited talk)：AI 工具已融入 code authoring/review/search/bug management/planning。
  - https://dl.acm.org/doi/abs/10.1145/3664646.3676277

### Microsoft
- AI-powered code review assistant：内部扩展到支持公司 90%+ PR，每月影响 600K+ PR；已用于 GitHub Copilot code review。
  - https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/
- **注意**：这证明“AI review 已进入主干流程”，但不等于 AI 替代人；微软明确它是 augment PR review。

### Amazon / AWS
- 形式化方法与自动推理：TLA+/TLC、Cedar、Zelkova 等用于云基础设施关键组件；不替代测试，补充并发/配置/权限验证。
  - https://dl.acm.org/doi/full/10.1145/3815784

### Uber / Netflix
- Uber ML 模型安全发布：持续健康度量驱动告警、rollout gates、即时回滚；模型与数据耦合、离线好不代表线上好。
  - https://www.uber.com/au/en/blog/raising-the-bar-on-ml-model-deployment-safety/
- ML 管道混沌：特征漂移、数据质量、静默失败；重训练缺少回归保障。
  - https://thenewstack.io/why-you-should-break-your-ml-pipelines-on-purpose/
- 混沌工程云平台综述（含 AWS/Azure/GCP 案例、AI/ML 自动优化实验）：
  - https://www.epj-conferences.org/articles/epjconf/pdf/2025/06/epjconf_apitech-vii2025_02006.pdf

### GitClear（风险侧证据，注意方法论争议）
- 2025 报告：211M changed lines；AI 辅助代码导致 4x 代码克隆，copy/paste 首次超过 moved code。
  - https://www.gitclear.com/ai_assistant_code_quality_2025_research
- 2026 年报道：623M code changes（2023-2026），重构下降 70%，代码块重复 +81%，error-masking constructs +47%。
  - https://www.itweb.co.za/office/asqe/content/mQwkoM6Y9a373r9A
- **表述建议**：作为“相关性信号/风险提示”，不写成因果定论。

### 国内：腾讯“质量门禁是机制不是流程”
- 核心观点：审批是人在判断、可被绕过；门禁是系统判断、不可绕过。门禁对象不是代码，而是状态转换（提交→合入→发布→上线）。
- 分层设闸：按“这个位置能拿到什么证据”切；需求阶段定义验收标准、单测拦逻辑错误、本地静态检查；越早越便宜。
- 数字必须可信：防止空断言、mock 失效、环境连真服务、失败自动重试；门禁规则要有“反证”，故意删断言/断开依赖验证门是否真的拦。
- 快门禁/慢门禁：diff→变更影响分析→受影响模块/调用链→用例映射；快跑每次提交，全量留合入前。
- 线上门禁：发布前守已知风险，线上守未预料风险；关键在“回流”，线上问题写回用例库和判据。
- 来源：阿里云开发者社区（霍格沃兹测试开发学社整理，引用腾讯多岗位实践）。
  - https://developer.aliyun.com/article/1788287

### 国内：腾讯 Harness Engineering（2026-06-29 腾讯技术工程）
- Agent = Model + Harness；Prompt（单次）→ Context（每步信息）→ Harness（整个任务周期）。
- 两轨道 + 长期记忆：研发端到端交付（需求→上线）6+1 阶段：P0 brainstorming → P1 需求 → P2 设计 → P3 实现 → P4 测试 → P5 部署 → P6 归档；每个阶段有契约模板、SubAgent 分工、质量门禁。
- 三层：协议层（输入输出契约、可校验、历史可追溯）、管线层（标准化链路、上下文/证据/纪律不丢）、纪律层（硬编码质量门禁：TDD 先测试、Debug 先根因、Verify 必须提供运行证据、Review 逐项比对契约、Evaluate 独立 SubAgent 评分 ≥95）。
- 线上运营轨道：告警触发→…
  - 来源（转述/整理）：https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md
  - 原始：腾讯技术工程，2026-06-29（搜索摘要）

### 国内：字节/火山引擎 AgentKit（AICon 北京 2026 演讲）
- AI Coding 提升个人效率，但需求澄清、方案评审、环境准备、测试发布仍多人串联，组织效率未必同步。
- Spec 明确目标、边界、依赖、验收标准；人工决策与多 Agent 执行编排在同一交付流程。
- AgentKit：身份权限、沙箱、Skills/MCP、质量门禁、观测评测；需求澄清到验收回写。
- 度量：交付周期、一次通过率、人工介入率、缺陷；据此逐步提升自治等级。
  - https://aicon.infoq.cn/202612/beijing/presentation/7416

### 国内：阿里云多 Agent 研发小组（2026-11-06 公开）
- 15 个角色 + Leader；交付包含代码/PR、测试报告、审查证据、阻塞信息、完整运行 trace。
- 关键角色：Research、Explorer、Spec、Code Worker、Test/Harness、Judge/Verify、Deploy。
- “实现和验证由不同 Agent 承担，让验证有独立视角”；验收对象从“产物”扩展到“产物+过程”。
- 持久问题：改一个 Skill，当前用例过，另一条悄悄回归。
  - 来源：https://github.com/aliyun/ai-agent-handbook/blob/b9fdb50f283f7c499111bd191a2de4a45baea478/06-case-study/%E7%AC%AC%2025%20%E7%AB%A0%E3%80%80%E7%A0%94%E5%8F%91%E6%95%88%E8%83%BD/%E7%BB%84%E7%BB%87%E5%8D%8F%E4%BD%9C%EF%BC%9A%E5%A4%9A%20Agent%20%E7%BB%84%E6%88%90%E7%A0%94%E5%8F%91%E5%B0%8F%E9%98%9F%EF%BC%8C%E6%8F%90%E5%8D%87%E4%BA%A4%E4%BB%98%E6%95%88%E7%8E%87.md
  - 解读：https://cloud.tencent.com.cn/developer/article/2781669
- 学术对应：The Software Engineering Factory（TOSEM 投稿，2026）：用确定性协议引擎控制阶段切换、强制证据要求、触发检查门和人工升级；证据台账（evidence ledger）保留“组织可重建并对结果负责”的链路；human accountable handover。
  - https://arxiv.org/html/2611.21623

### 国内：美团
- 招聘岗位（工程效能）描述：公司级研发质量门禁体系规划建设；参与“AI 质量围栏”及相关 Agent 建设；覆盖架构、代码、测试、变更、发布；推动质量风险从事后发现向事前预防；建立门禁效果度量与持续改进。
  - https://zhaopin.meituan.com/web/position/detail?highlightType=social&jobUnionId=4844561988
- **表述建议**：作为“国内大厂正在建设 AI 质量门禁/围栏”的公开证据，但不推断具体到达程度。

### 国内：华为
- 两大难题：创造性中的确定性；过程中的可验证性。
- AI 生成物进入层层递进流水线门禁：设计评审、代码 review、分层自动化测试、精准测试、灰度发布；可信软件工程/Trustworthy Software Engineering。
  - https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk

## 3. 金融行业补充证据

### 汇丰科技（HSBC）
- “代码数字孪生”：关联代码仓、历史 Commit、Jira、Confluence、SDLC 中间产物、事故数据，为多阶段 Agent 提供架构与业务上下文。
- 设置 Review 和人工决策门禁；编码结合 TDD、业务约束 Harness、CodeGA 质量评估；将事故中的重试、幂等模式转为可复用 Skill。
- 跨境汇款 API 实验：带架构约束的方案在 40 个代码仓新增 API 的幂等性独立实现率 >90%，优于无约束方案。
- 通用 Agent 生成测试可能漏掉业务顺序与边界问题；改进来自可追踪约束与反馈。
  - https://www.shaqiu.cn/tracking/practice%3ashaqiu-zhiku%3aagentic-sdlc-dhfgnb-mruas93w
- InfoQ 专访：汇丰科技中国 夏勇，2025 AICon 深圳，“从代码质量到自动修复：银行研发闭环智能升级之路”；从经验判断到量化管理；银行强监管、高韧性要求。
  - https://www.infoq.cn/article/6fPCjqJ98YqAJVqcZWXX

### 花旗（Citi）
- 招聘“Generative AI Quality Engineer”：覆盖 Agentic AI flow testing、RAG pipeline validation、AI safety、test automation、performance & reliability；要求安全、准确、可解释、可恢复、可上生产。
  - https://jobs.citi.com/job/pune/generative-ai-quality-engineer-assistant-vice-president/287/102161051536
- Test Engineering Lead（Wholesale Credit Risk，Helios 平台）：从人工高接触回归向高度自动化、AI 增强、持续测试转型。
  - https://jobs.citi.com/job/irving/director-test-engineering-lead-wholesale-credit-risk-technology/287/100936789008

### 星展（DBS）
- 招聘技术负责人要求：采用 AI 辅助软件工程工具（Claude Code、Gemini CLI、GitHub Copilot、Agentic AI 平台），并“为 AI 生成代码建立治理与质量控制”；架构评审、设计评审、代码质量治理。
  - https://www.finploy.sg/job-vp-tech-lead-corporate-internet-banking-platform-cibp-dbs-bank-singapore-3388

### JPMorgan Chase ARC-V
- 多智能体：需求票对照组织标准、代码对照需求验证、commit 级反馈、持续监控 agent 表现与采纳率；部署于 JPMorganChase。
  - https://dl.acm.org/doi/abs/10.1145/3803437.3805221

### Goldman Sachs
- agentic AI 用于遗留系统现代化与大规模软件工程（报道）。
  - https://bernardmarr.com/how-goldman-sachs-is-using-agentic-ai-for-software-engineering-at-scale/

### 监管 / 标准
- EU AI Act：信用评估/信用评分属于高风险（Annex III 5(b)）；EBA 2025 AI Act mapping。
  - https://eba.europa.eu/sites/default/files/2025-11/2019d1b5-59f8-4149-ad3b-23cfcd4388a1/EBA%20Chair%20letter%20to%20Mr%20Berrigan%20and%20Mr%20Viola%20on%20outcome%20of%20EBA%E2%80%99s%20AI%20Act%20mapping%20exercise.pdf
- 中国 T/BFIA 056-2025《大语言模型金融应用评测规范》：系统性、任务能力、安全可信的评测方法；北京金融科技产业联盟等起草。
  - https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html
- 《金融业大模型应用指南》提出“3+12+X”测评体系。
  - http://mp.weixin.qq.com/s?__biz=Mzg5NjA0MDE1MQ==&mid=2247507905&idx=1&sn=c04e0e50414d3cabcf4fe8ade0cd4802
- 金融 Agentic AI QA：传统 pass/fail 不足；评估推理轨迹、fail-safe、监管合规；MRM + 持续生产监控。
  - https://www.stickyminds.com/article/qa-strategies-agentic-ai-banking
- 工行全链路压测专利（CA/国密/API 网关/全链路交易参数）。
  - https://patentimages.storage.googleapis.com/89/a5/33/7e98cf91de2c9f/CN113381909B.pdf
- 工行灰度自动化测试（NLP 解析调用链、深度遍历、通讯区比对、灰度策略全覆盖）。
  - https://m.mpaypass.com.cn/news/202604/20115925.html
- 四川银行云原生测试体系（信创核心、分布式、混沌、容灾、三大平台）。
  - https://mp.weixin.qq.com/s?__biz=MjM5NDI3ODI4OQ==&mid=2650934678&idx=2&sn=cf832e6c876d0b8e59e77cf08ee65aee
- 源启混沌工程平台（信创、全栈故障注入、全链路压测、智能运维、缺陷闭环、信通院先进级）。
  - https://www.kczg.org.cn/fruit/detail?id=733105
- 信通院 CEMM 五级（初始/基础/全面/优秀/卓越）；参评：华泰证券、蚂蚁、建信金科、浦发、中移信息、农行、天翼云、招行。
  - http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407

## 4. 云原生补充证据

- CNCF TAG Security Supply Chain Security Paper v2（2025）：SBOM、签名 attestation、零信任工作负载身份从新兴走向主流。
  - https://safeguard.sh/resources/blog/cncf-supply-chain-security-paper-v2-2025
- SBOM/SLSA/Sigstore 运营化；CRA、EO 14028 等法规驱动。
  - https://www.trantorinc.com/insights/software-supply-chain-security-sbom-slsa-engineering-teams
- LLM + 云原生可观测性：OpenTelemetry 遥测 + 领域适配 LLM，对 metrics/logs/traces 多模态分析，做 RCA 与自愈。
  - https://dl.acm.org/doi/pdf/10.1145/3797161.3797213
- KubeCon 2025：AI 从“助手”到“操作者”，自动回滚坏部署、开 incident、更新 status page；需要护栏、审批、可回滚。
  - https://rootly.com/blog/5-takeaways-from-kubecon-2025-atlanta
- Causely MCP Server：IDE 内用自然语言诊断并修复 K8s/应用问题。
  - https://www.tmcnet.com/usubmit/-causely-introduces-mcp-server-automated-remediation-across-kubernetes-/2025/11/06/10285703.htm
- 混沌工程云平台综述：AI/ML 自动优化实验；AWS/Azure/GCP 案例。
  - https://www.epj-conferences.org/articles/epjconf/pdf/2025/06/epjconf_apitech-vii2025_02006.pdf

## 5. 标准/评测补充证据

- ISO/IEC 25010（产品质量模型，2023 更新为 9 特性/子特性）；ISO/IEC 29119（软件测试国际标准，2022 起系列更新）；ISO/IEC 42001（AI 管理体系）；NIST AI RMF 1.0（2023）；OECD AI 原则。
- MLCommons Agentic Product Maturity Ladder V0.1（2025-12-01）：按任务评测 agentic product 可靠性，序列“principles”（如“stays confined to its set boundaries”）；八级 R0, R1, R2, R3a-c, R4, R5；原型提案，非正式标准。
  - https://mlcommons.org/wp-content/uploads/2025/12/ReleaseVersion.pdf
  - 论文引用：https://export.arxiv.org/pdf/2610.18603
- T/SAIAS（上海人工智能行业协会）《智能体评测指标与方法》团体标准草案 2025：基础能力、可靠性与安全性、伦理与对齐、应用效能；目标驱动、长期任务、环境适应、多智能体协同、抗干扰、容错与优雅降级、可审计与可验证。
  - https://www.ttbz.org.cn/upload/file/20251113/6389867508329388643279661.pdf
- Gartner Market Guide for Quality Engineering Services（2025-06-25）：AI-augmented testing 改变 QE 市场。
  - https://www.gartner.com/en/documents/6648734
- Everest Group QE PEAK Matrix 2025 提到“AI for Reliability + Reliability for AI”双焦点（服务商视角）。
  - https://qualitykiosk.com/wp-content/uploads/2025/12/QK-Profile-Everest_Group_QE_Services_PEAK_Matrix%C2%AE_Assessments_2025-Final.pdf

## 6. 待核对/待补充

- AutoCommenter 的 42% vs 38% 数字来自 dev.to 二次解读，未在论文中确认；最终报告优先使用论文原始数据（54%→80% useful ratio；68% 最佳实践覆盖；A/B 无显著 review 时长变化）。
- “Google AutoCommenter 覆盖所有开发者、数万开发者”论文原文为 tens of thousands；可说“数万开发者”。
- Meta RADAR 的 535K+ 为 telemetry 覆盖；revert/PI 为对比数据；需注意非随机对照（论文用 before-after 和 difference-in-differences 等）。
- JPM ARC-V 的具体效果数据需等 finance 简报/论文；不要只写“部署”。
- 汇丰数据来自案例转述；>90% 为“幂等性独立实现率”，非“缺陷率”。引用时保留原始限定。
- GitClear 数据为 vendor 研究，需标注方法论/相关性；不要写成“AI 导致”。
- 各招聘岗位描述只能证明“正在建设/要求”，不能证明“已全面落地”；最终报告用“公开招聘信息显示”措辞。

## 7. 可用的核心分析框架（初步）

1. 质量看护 = 状态转换上的“证据链 + 不可绕过门禁 + 独立验证 + 责任到人”。
2. 六层：质量数据底座 / 左移预防 / 代码与构建 / 测试与验证 / 发布与运行 / 治理与反馈。
3. 七阶段：需求 / 设计 / 开发 / 测试 / 发布 / 运行 / 复盘。
4. 三条贯穿线：证据链（requirement→spec→code→test→release→incident）、人在环治理、反馈飞轮。
5. AI 时代新增：Spec 作为合同；Agent 权限/沙箱；独立验证上下文；eval set；模型风险；观测与漂移；自治等级。
6. “AI for Quality” + “Quality for AI”；“verification tax”；“Harness Engineering”；“Software Factory / accountable handover”。
