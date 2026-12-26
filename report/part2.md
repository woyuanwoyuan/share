# 3. 端到端七阶段质量看护

端到端质量看护的核心，是把每个阶段当作一个“状态”，把阶段之间的转换当作“控制点”。质量不是某个阶段的产物，而是每次状态转换时“证据 + 门禁 + 责任人 + 回退路径”共同作用的结果。下表是七阶段的总览，后文逐段展开。

| 阶段 | 关键活动 | 入口/出口准则 | 质量门禁 | 证据链 | 度量与 AI 增强 |
|---|---|---|---|---|---|
| 需求 | 澄清、验收标准、风险分级、追溯、变更 | 入：业务/合规目标；出：DoR、AC 可测、需求 ID | AI 评审 + 负责人确认；高风险签核 | 工单、AC、评审、RTM、变更单 | AC 覆盖、返工、缺陷逃逸、评审时长；AI 歧义检测/AC 草案/多智能体验证 |
| 设计 | 架构评审、威胁建模、ADR、NFR、可测试性 | 入：需求基线；出：NFR 可测、威胁有处置、ADR | 架构评审、威胁建模、SLO/性能预算 | 设计文档、ADR、威胁模型、NFR 计划 | 设计返工、威胁闭环、NFR 通过、评审周期；AI 威胁/场景草案、影响分析 |
| 开发 | AI coding、AI review、trunk-based、SAST/SCA、溯源 | 入：需求/设计就绪；出：评审通过、流水线绿、来源可溯 | AI + 人评审、扫描、签名/来源、风险分级、merge queue | PR、评审、CI、扫描、SBOM、来源证明、AI 会话 | 评审时延、PR 大小、revert、AI 占比；AI 评审、修复、测试生成、变更说明 |
| 测试 | 分层自动化、契约、TIA、flaky、压测、混沌、安全、UAT | 入：可测构建；出：风险覆盖、性能/安全/韧性通过、UAT 签核 | 关键路径覆盖与变异、契约、TIA + 全量兜底、压测/混沌/安全、UAT | 测试、覆盖、契约、压测/混沌/安全、UAT 记录 | 缺陷逃逸、flaky、周期、TIA 漏检；AI 用例/数据生成、失败归因、flaky 预测 |
| 发布 | 发布列车、渐进交付、flag、门禁、错误预算、审批、回滚 | 入：测试/合规就绪、预算足；出：灰度达标或回滚 | 自动证据门禁 + 分级人工签核 + 灰度指标门禁 | 变更审批、发布、灰度分析、flag 审计、回滚记录 | 部署频率、前置时间、失败率、恢复、返工、回滚；AI 风险评分、异常检测、暂停建议 |
| 运行 | 可观测、SLO、AIOps、事件管理、模型监控 | 入：生产部署；出：SLO 达成、事故闭环 | SLO/错误预算告警、自动回滚、事件分级、复盘 | 遥测、告警、事件、复盘、审计日志、eval 分数 | SLO、MTTD/MTTR、事故影响、复发；AI 告警降噪、根因候选、受限自愈 |
| 复盘 | 事故/逃逸→根因→eval/规则/测试→门禁 | 入：事故/回退/逃逸；出：根因、行动项、eval 与门禁更新 | 复盘评审、行动项跟踪、eval 回归 | 复盘报告、eval 集、规则测试变更、门禁配置 | 行动项关闭、复发、eval 通过、门禁更新；AI eval 自动生成、根因挖掘 |

## 3.1 需求：把“可验证”写进入口

**目标**：把业务意图转成“必要、无歧义、完整、可测试、可追溯、风险可分级”的需求基线。ISO/IEC/IEEE 29148 对需求质量的要求，可以概括为“必要、无歧义、完整、单一、可行、可追溯、可验证”；ISO/IEC 25010 的九项质量特性则是非功能需求的共同语言。

**关键活动**：场景澄清、验收标准（Given-When-Then 或等价的可执行规范）、非功能需求（性能/安全/可靠性/可运维性/合规）、需求风险分级、需求追踪矩阵（RTM）、变更影响分析、需求评审与签核。

**门禁与证据**：DoR（Definition of Ready）；每条验收标准可测（含边界与异常）；需求 ID 与设计/代码/测试/发布/运行证据双向关联；高风险需求有业务/合规/风险签核；变更单有影响分析与回归范围。证据包括需求工单、AC、评审记录、RTM、风险评估、签核记录。

**AI 增强**：AI 可以在工单流程里产出“AC 草案 + 歧义/完整性清单 + 测试场景 + 风险标签”，由需求负责人确认。JPMorgan Chase 的 ARC-V 用多智能体做需求工单对标组织标准、代码对需求验证，投产后“价值陈述”与“验收标准”质量分分别提升 8.5 分和 4 分，79% 本会逃逸到生产的缺陷在测试前被发现 [ARC-V](https://dl.acm.org/doi/abs/10.1145/3803437.3805221)。字节/火山 AgentKit 用 Spec 明确目标、边界、依赖与验收标准，把人工决策与多 Agent 执行编排到同一流程 [AgentKit](https://aicon.infoq.cn/202612/beijing/presentation/7416)。华为则把“需求理解与软件规划”视为 AI  Coding 的真正瓶颈，而不是代码生成 [华为](https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk)。

**风险与边界**：需求是公开量化数据最少的环节；AI 无法自动补齐缺失的业务上下文与组织约束。汇丰的案例表明，通用 Agent 生成的测试可能漏掉业务顺序与边界问题，改进来自“可追踪的业务约束 + 反馈”，而不是单纯的生成速度 [汇丰案例](https://www.shaqiu.cn/tracking/practice%3ashaqiu-zhiku%3aagentic-sdlc-dhfgnb-mruas93w)。因此，需求侧 AI 应定位为“评审助手与草案生成器”，而不是“需求决策者”。

## 3.2 设计：把质量属性变成可验证约束

**目标**：在编码前把架构、安全、可靠性、性能、可测试性、可运维性变成“可验证的约束”。设计阶段的一个遗漏，往往在测试或生产阶段以十倍成本暴露。

**关键活动**：设计文档（目标、方案、替代方案、权衡）、架构决策记录（ADR）、威胁建模（STRIDE 等）、数据流与信任边界、非功能需求预算（延迟分位、可用性 SLO、恢复目标、安全基线）、可测试性与可观测性设计、接口契约与数据模型。

**门禁与证据**：关键 NFR 有可测验收；威胁模型覆盖数据流与信任边界，高风险项有处置；架构决策有 ADR；可测试性与可观测性方案明确；安全/合规评审完成。证据包括设计文档、ADR、威胁模型、NFR 测试计划、评审记录。

**AI 增强**：AI 可起草威胁/测试场景、做影响分析、生成 ADR 初稿、检查架构一致性；但架构选择与风险接受必须由人负责。与需求、代码、测试相比，公开的大规模“AI 设计评审”量化证据较少，组织应谨慎设定期望。

**代表实践**：Google 以 design doc 承载设计评审，强调目标、替代方案与权衡；Microsoft SDL 使用 STRIDE 做威胁建模；ADR 记录决策背景、后果与取代关系；HSBC 的“业务约束 Harness”把架构、流程顺序与事故经验显性化，作为 Agent 生成与验证的上下文 [汇丰案例](https://www.shaqiu.cn/tracking/practice%3ashaqiu-zhiku%3aagentic-sdlc-dhfgnb-mruas93w)。

## 3.3 开发：AI coding 下的评审、门禁与溯源

**目标**：在变更量激增的情况下，保持代码的可信、可维护、可追溯。Meta 的数据显示，AI 使每个 diff 的显著代码行数同比 +105.9%、人均 diff 量 +51%，80% 以上增量来自 agentic AI；评审容量成为新的瓶颈 [Meta RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)。因此，开发阶段的关键不是“禁止 AI 写代码”，而是“用风险分层与确定性验证接住 AI 的产量”。

**关键活动**：小批量提交、trunk-based、AI coding、AI review（单遍 + 对抗式 critic）、人工评审、静态分析（SAST/SCA/密钥/许可证）、格式化与 lint、提交规范、AI 代码来源标注、构建来源（provenance）、merge queue。

**门禁与证据**：PR 评审批准；CI 测试通过；SAST/SCA/密钥/许可证扫描通过；覆盖与变异达到门槛；AI 代码有来源/会话记录；高风险变更增加独立评审；merge queue 防止“各自通过、合并即坏”。证据包括 diff、评审意见与批准、CI 结果、扫描报告、SBOM、来源证明、AI 会话/trace。

**AI 增强的代表实践**：

- **Meta RADAR**：来源分类 → 静态启发式 → Diff Risk Score → LLM 评审 → 确定性验证；覆盖 53.5 万+ diff、自动落地 33.1 万+；被评审 diff 的回滚率约为非 RADAR 的 1/3、生产事故率约为 1/50，中位关闭时间快约 4.3 倍 [RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)。
- **Google AutoCommenter**：LLM 学习并执行编码最佳实践，部署到数万开发者；评论“有用率”从约 54% 提升到 80% 的目标，但 A/B 显示评审总时长没有显著变化 [AutoCommenter](https://ar5iv.labs.arxiv.org/html/2405.13565)。这说明 AI 评审能提升质量，却不会自动消除评审瓶颈。
- **Microsoft AI review**：内部覆盖 90% 以上 PR、每月影响 60 万+ PR，定位是“增强 PR 评审”，不是替代人 [Microsoft](https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/)。
- **GitHub Copilot code review**：累计 6,000 万次评审，71% 给出可操作反馈、29% 保持沉默；以“问题是否在合入前解决”而不是评论数量作为生产信号 [GitHub](https://github.blog/ai-and-ml/github-copilot/60-million-copilot-code-reviews-and-counting/)。
- **Anthropic（自报）**：Claude Code 约 90% 代码由 Claude 编写；采用“六层检查 + 风险分级人工审批（0/1/2 人）+ agent 批准永不算人类批准 + 批准只对特定 commit 有效 + 事故转每日 eval”的机制；2026 年 6—9 月合并 PR 翻倍以上、回退占比降 40% 以上 [Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)。该数据为厂商自报，未独立审计。
- **国内**：腾讯 2025 年 50% 新增代码由 AI 辅助、评审环节 AI 参与度 94%、28% 缺陷由 AI 发现并被采纳、有效问题检出 +44% [腾讯](https://finance.sina.com.cn/tech/it/2025-10-24/doc-infuyrfq6957124.shtml)；华为把编码军规、缺陷库、修复经验注入生成前上下文，由 Code Check Subagent 校验并触发回归 [华为](https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk)；腾讯 Harness 工程以 P0—P6 阶段契约、TDD、根因先行、运行证据、独立 SubAgent 评分 ≥95 作为门禁 [腾讯 Harness](https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md)。

**风险与边界**：AI 评审会带来噪声、误报与“自动化偏差”；评审者可能因为“AI 已看过”而放松警惕。GitClear 对 2.11 亿行代码的分析提示，AI 辅助下重复代码块出现频率上升、复制粘贴超过移动代码 [GitClear](https://www.gitclear.com/ai_assistant_code_quality_2025_research)。因此，开发阶段必须保留“独立验证 + 确定性检查 + 人工最终责任”，并用回滚率、生产事故率、缺陷逃逸率来检验 AI 评审的真实效果。

## 3.4 测试：从“跑全量”到“风险覆盖 + 证据”

**目标**：用尽可能低的成本获得尽可能高的风险覆盖，并留下可复现的证据。测试数量、覆盖率、自动化率都只是中间量，不是最终目标。

**关键活动**：测试金字塔（单测/集成/契约/E2E）、契约测试、测试影响分析（TIA）/精准测试、flaky 治理、测试数据与环境、服务虚拟化、性能/全链路压测、混沌工程、安全测试（SAST/DAST/IAST/红队）、UAT。

**门禁与证据**：高风险路径有自动化 + 独立验证 + UAT；关键路径覆盖与变异得分达标；契约测试通过；TIA 有全量/主干兜底；性能预算、混沌实验、安全测试通过；UAT 签核。证据包括测试计划与结果、覆盖率、变异得分、契约报告、压测/混沌/安全报告、UAT 记录。

**AI 增强的代表实践**：

- **Meta TestGen-LLM**：只保留“可构建、稳定通过、提升覆盖”的测试；75% 生成测试可构建、57% 稳定通过、25% 提升覆盖，73% 的建议被接受 [TestGen-LLM](https://dl.acm.org/doi/10.1145/3663529.3663839)。关键不是生成量，而是过滤器。
- **字节 TestGPT-Server**：用 LLM 解析接口与代码语义，结合定向请求生成与引导式随机 fuzzer 自动测试微服务 API [TestGPT-Server](https://dl.acm.org/doi/10.1145/3696630.3728545)。
- **腾讯 WeTest QAgent**：AI 自动化测试、用例管理、专家智能体、垂类精调模型与智能压测 [WeTest](https://cloud.tencent.com.cn/developer/article/2582805)。
- **蚂蚁预发接口自测**：两个 skill + “落盘即凭证、关卡硬拦截、执行后审查”三重防线；把 8 节点执行链脚本化，实现约 4—8 倍压缩 [蚂蚁](https://juejin.cn/post/7716590387712983074)。
- **华为**：分层自动化测试 + 精准测试，确保核心变更影响面完整覆盖 [华为](https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk)。
- **汇丰**：业务约束 Harness 下，跨境汇款 API 在 40 个代码仓的幂等性独立实现率 >90%；但通用 Agent 生成的测试可能漏掉业务顺序与边界 [汇丰案例](https://www.shaqiu.cn/tracking/practice%3ashaqiu-zhiku%3aagentic-sdlc-dhfgnb-mruas93w)。

**关键原则**：测试门禁应基于“风险覆盖 + 证据”，而不是用例数。AI 生成测试必须经过构建、稳定通过、覆盖/变异、断言有效性等过滤；测试数据必须防泄漏；flaky 必须隔离、限时修复并度量；对“假通过”（空断言、mock 失效、环境连真服务、失败自动重试）要有反证机制。腾讯的实践总结得很直接：**数字不可信时，门禁就变成仪表盘；门禁规则要能被反证** [腾讯门禁](https://developer.aliyun.com/article/1788287)。

## 3.5 发布：可逆交付、分级审批与错误预算

**目标**：在可控的爆炸半径内，把变更从“通过测试”变成“通过真实流量验证”。发布不是“把包推上去”，而是一次带停止条件的实验。

**关键活动**：发布列车/持续交付、渐进式交付（金丝雀/蓝绿/流量切换）、Feature Flag、SLO/错误预算、变更审批、回滚预案、数据库迁移安全、双跑/影子、投产演练。

**门禁与证据**：自动证据门禁（测试、SAST/SCA、SBOM、签名/来源、SLO 预检、错误预算）+ 风险分级人工签核（高风险双人/合规/业务）+ 灰度指标动态门禁（自动暂停/回滚）。证据包括变更单、审批、CI 结果、灰度分析、flag 审计、错误预算与回滚记录。

**代表实践**：Google SRE 以 SLO/错误预算平衡速度与可靠性，错误预算耗尽则收紧发布；Flagger/Argo Rollouts 根据指标自动推进、暂停或回滚 [Google SRE](https://sre.google/workbook/error-budget-policy/)、[Argo Rollouts](https://argoproj.github.io/argo-rollouts/features/analysis/)；DORA 2019 研究指出，外部变更审批委员会对交付绩效有负面影响，且没有证据表明其降低变更失败率，建议把审批前移到同行评审与自动化 [DORA change approval](https://dora.dev/capabilities/streamlining-change-approval/)。

**金融场景的加强**：中国金融监管总局 2026 年 8 号文要求高风险应用经风险管理委员会批准，关键环节保留人工监督与干预，明确紧急停用与模型退出条件 [NFRA 8 号](https://www.nfra.gov.cn/en/view/pages/ItemDetail.html?docId=1264488)。银行核心系统迁移普遍采用“双轨并行 + 逐笔对账 + 可回滚切流”；工行把灰度做成“体系化管控、数字化度量、智能化决策”，并以自动化灰度测试补足“灰度期无流量、覆盖不足” [工行灰度](https://m.mpaypass.com.cn/news/202604/20115925.html)。

**度量**：部署频率、变更前置时间、变更失败率、失败部署恢复时间、部署返工率（DORA 五项）；回滚率、灰度异常检出率、错误预算消耗。

## 3.6 运行：生产是质量的最终裁判

**目标**：发现“测试没预料到的问题”，快速止损，并从运行数据中学习。发布前的门禁守的是“已知风险有没有被验过”，运行阶段守的是“没预料到的有没有发生”。

**关键活动**：可观测性（metrics/logs/traces/profiles）、SLO/SLI、告警、AIOps 异常检测、根因分析、事件管理、on-call、runbook、自动修复、混沌演练、容灾演练、模型监控（漂移/幻觉/毒性/延迟/成本）、线上评测与人工反馈。

**门禁与证据**：SLO/错误预算告警、自动回滚触发、事件分级、复盘完成、模型漂移阈值、Agent 动作的审批/审计。证据包括遥测、告警、事件时间线、根因、修复日志、审批记录、审计轨迹、线上 eval 分数。

**AI 增强与护栏**：KubeCon 2025 的趋势是 AI 从“助手”变成“操作者”——自动回滚坏部署、开 incident、更新状态页；Salesforce 在 1,400 个集群用多 Agent 做诊断与回滚（据会议转述）[KubeCon 2025](https://rootly.com/blog/5-takeaways-from-kubecon-2025-atlanta)。但 AI 运维助手本身是攻击面：Tenable 披露 Gemini Cloud Assist 存在“日志到提示注入”漏洞（已修复）[Tenable](https://www.tenable.com/blog/the-trifecta-how-three-new-gemini-vulnerabilities-in-cloud-assist-search-model-and-browsing)；MCP 工具也存在提示注入与“工具定义被静默改写”的风险 [Microsoft ZT](https://learn.microsoft.com/en-us/security/zero-trust/catalog-ai-attack-techniques/rug-pull-attack)。因此，AI 运维必须默认只读、按工具分级授权、写操作人工审批、dry-run、爆炸半径限制、自动停止条件、全量审计。

**度量**：SLO 达成率、MTTD/MTTR、告警精确率/召回率、事故复发率、自动修复成功率、误报率、AI 助手越权/注入拦截率。

## 3.7 复盘：把事故变成体系资产

**目标**：不仅“修好这一次”，还要“让下一次不再发生”，并让体系在每一次事故后变强。复盘是反馈飞轮的入口，不是一次会议。

**关键活动**：无责复盘、根因与 contributing factors、行动项（owner/期限/验收）、事故→回归用例/eval/规则/门禁、质量度量回顾、成熟度评估、培训与知识库更新。

**门禁与证据**：复盘完成；行动项闭环；新增回归测试/eval；门禁规则更新；复发率纳入考核。证据包括复盘报告、行动项台账、新增测试/eval、规则变更、门禁配置、复发数据。

**AI 增强**：AI 可起草复盘、检索相似事故、从事故生成测试/eval、挖掘模式；但根因确认、责任认定、风险接受必须由人负责。Anthropic 将历史事故与回退转成 eval 集，每日运行并按 prompt/工具/模型变更重评分 [Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)；腾讯强调线上问题要回流到用例库与判据 [腾讯门禁](https://developer.aliyun.com/article/1788287)；信通院《驾驭工程》以“运行—评估—优化—再运行”闭环与全链路审计为治理能力 [CAICT](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)。

## 3.8 端到端追溯与证据链

**追溯模型**：以需求 ID 为根，贯穿“需求 → 设计/ADR → 提交 → 测试/eval → 发布/灰度 → 运行/事故 → 复盘/规则”。每一段产出机器可读证据，形成“证据账本”（evidence ledger）。这不仅是审计要求，也是影响分析、责任认定与反馈飞轮的基础。

**标准映射**：需求与测试可映射 ISO/IEC/IEEE 29148、ISO/IEC/IEEE 29119；安全开发可映射 NIST SSDF、NIST SP 800-204D；构建来源可映射 SLSA、in-toto、Sigstore；AI/ML 组件可映射 CycloneDX ML-BOM；AI 日志与技术文档可映射 EU AI Act 第 12 条与 Annex IV；金融 ICT 变更/测试/事件可映射 EU DORA；模型治理可映射 SR 26-2；金融大模型评测可映射 T/BFIA 056-2025、FLMM、3+12+X；智能体执行与审计可映射信通院《驾驭工程》L1—L5。

**现实缺口**：目前还没有单一标准贯通“人批准任务 → Agent 行动 → 代码变更 → 测试通过 → 部署”的全链路。SLSA Source 覆盖源码与评审，in-toto 可承载测试/扫描证言，模型与 Agent 行为记录仍需自建证据账本；学术界的“软件工程工厂”提出用确定性协议引擎控制阶段切换、强制证据要求、触发检查门与人工升级，并保留可追责的 handoff [SE Factory](https://arxiv.org/html/2611.21623)。

**DevSecOps 的落点**：把安全活动嵌入流水线与平台——策略即代码、签名与来源校验、SBOM、密钥/依赖扫描、SAST/DAST、OWASP SAMM/ASVS/DSOMM、CI/CD Top 10。安全不是发布前的一次扫描，而是每一次状态转换的默认属性。

> **本章判断**：端到端质量看护的“体系性”，体现在三个“咬合”：门禁与证据咬合（每个门禁都有可复现证据）、阶段与阶段咬合（需求 ID 贯穿到运行与复盘）、AI 与确定性工具咬合（AI 提出候选，确定性工具验证，人承担责任）。缺任何一处，体系就会退化为“工具堆砌”或“审批流程”。
