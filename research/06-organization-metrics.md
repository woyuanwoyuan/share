# 质量看护的组织、度量与落地路线

**调研日期**：2026-12-25　**范围**：质量看护的组织角色与治理、度量体系、成熟度评估、落地路线与组织文化。**方法**：公开标准、监管文件、行业报告、官方博客与论文检索（web_search / web_fetch）。**标注约定**：未注明“判断”者为已公开事实并附链接；“判断”为作者观点；“据转述/搜索摘要”已标注。

## 一、摘要（关键发现）

1. **AI 已普及，但信任与稳定性未同步**。DORA 2025（近 5,000 人）显示 90% 使用 AI、80%+ 自评提效，但 30% 对 AI 生成代码信任很少或没有；AI 采用与吞吐、产品表现正相关，也与不稳定性上升相关；DORA 2024 估算每 +25% AI 采用对应交付吞吐约 -1.5%、稳定性约 -7.2%。[DORA 2025](https://dora.dev/research/2025/dora-report/) [DORA 2026 解读](https://dora.dev/insights/balancing-ai-tensions/) [DORA 2024](https://services.google.com/fh/files/misc/2024_final_dora_report.pdf)
2. **组织瓶颈大于工具瓶颈**。WQR 2025-26（2,000 名高管、23 国）：约 90% 组织在 QE 中探索 GenAI，仅 15% 实现企业级规模化；43% 仍在实验，11% 放弃（2024 年为 4%）；自动化仅覆盖约三分之一用例；95% 用 AI 生成测试数据。[WQR](https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf) [Sogeti](https://www.sogeti.com/featured-articles/the-future-of-quality-engineering-trust-velocity-and-ai-readiness/)
3. **治理需“三线协同 + 人在环 + 责任到人”**。IIA 2026 三线模型明确第一线拥有并管理风险；EU AI Act 第 14 条要求高风险 AI 可被自然人有效监督；SR 26-2（2026-04-17）取代 SR 11-7，强调风险导向 MRM；麦肯锡发现 CEO 亲自监督 AI 治理与更高自报底线影响相关。[IIA](https://www.theiia.org/globalassets/site/resources/statements-of-position/tlm_assurance_advice_support_effective_gov_en.pdf) [EU AI Act](https://artificialintelligenceact.eu/article/14/) [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm) [McKinsey](https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai-how-organizations-are-rewiring-to-capture-value)
4. **度量转向“结果 + 护栏”**。DORA 五项（部署频率、前置时间、失败部署恢复时间、变更失败率、部署返工率）、SPACE 五维、质量成本、缺陷逃逸率、变异得分、flaky 率、SLO/错误预算构成底座；AI 增加评测集通过率、幻觉率、红队通过率、提示注入拦截率、模型漂移；供应链看 SBOM/签名覆盖率与按风险分层的漏洞修复时长。[DORA](https://dora.dev/guides/dora-metrics/) [SPACE](https://dl.acm.org/doi/10.1145/3467845) [ASQ](https://asq.org/quality-resources/cost-of-quality) [ISTQB](https://tbok.istqb.org/search?q=defect+report) [CISA](https://www.cisa.gov/news-events/directives/bod-26-04-implementation-guidance-prioritizing-security-updates-based-risk)
5. **中国形成“成熟度分级 + 驾驭工程”双线**。信通院 CEMM（YD/T 6485-2025，2025-11-01 实施）按三个能力域分五级；2026-09《驾驭工程》报告给出 L1-L5（工具接入—运行底座—治理闭环—协同自治—规模生产）与六能力，并称截至 2026-05，67.3% 软件相关企业在生产应用 AI、31.2% 在核心研发嵌入智能体。[YD/T 6485](https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html) [CEMM](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407) [CAICT](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)
6. **落地要接受 J 曲线**：DORA 2026 ROI 报告把早期生产力下降称为“转型学费”，以（价值−投资）/投资衡量 ROI，主要成因是学习成本、验证成本与下游流程调整；建议按评估—试点—规模化—治理推进。[DORA ROI](https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf) [InfoQ](https://www.infoq.cn/article/IgGuKFh9qmKmFEIZeR4t)
7. **最大文化风险是度量反模式**：覆盖率/用例数至上、把 AI 代码占比或采纳率当生产力、以活动量代替结果，都会诱发 Goodhart 效应；应与返工、缺陷逃逸、验证时间和团队体验同看。[DORA](https://dora.dev/guides/dora-metrics/) [METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)

## 二、组织：从 QA 到 QE，再到“质量看护”网络

**QA 与 QE 不是同义词**。QA 偏重过程、标准与独立证明；QE 把质量工程化到需求、代码、环境、发布、运行全链路，以平台、数据、自动化和评测放大人的判断。WQR 2025-26 将 QE 描述为从“控制职能”走向“战略赋能者”，并指出多数组织仍采用集中式 QE，未来是嵌入敏捷团队的混合模式、补齐 AI 技能。[Sogeti QE](https://www.sogeti.com/featured-articles/quality-engineering-in-agile-from-control-to-strategic-enablement/)

**参考组织与治理架构**（图 1；判断，结合 IIA 三线模型、NIST AI RMF 与 SR 26-2 设计）：

```
董事会 / 高管层（风险偏好、AI 治理委员会）
 ├─ 第一线：产品 / 研发 / 业务团队（质量与风险 owner；各门禁 owner；质量与 AI champion）
 ├─ 第二线：QE 平台团队 | SRE | 平台工程 | 安全与供应链 | 模型风险（MRM）| 合规与隐私
 ├─ 第三线：内部审计（独立确认与咨询）
 └─ AI 质量 CoE（跨职能虚拟组织：标准、评测集、红队、工具、培训、度量）
```

- **第一线拥有风险**：IIA 2026 强调管理层（第一线）拥有并管理风险、负责流程与控制的设 计运行；AI 用例 owner 对业务结果与风险负责，而非把质量“外包”给测试团队。[IIA](https://www.theiia.org/globalassets/site/resources/statements-of-position/tlm_assurance_advice_support_effective_gov_en.pdf)
- **第二线提供“能力 + 挑战”**：QE 平台团队建设质量数据底座、测试基础设施、评测与护栏、门禁引擎，而非“用例工厂”；SRE 负责 SLO/错误预算、事件与韧性验证；平台工程提供高质量内部平台与“黄金路径”；安全负责红队、提示注入与供应链；MRM 做独立验证与持续监控；合规把 EU AI Act、NIST、ISO/IEC 42001 转成可审计证据。[DORA AI 能力模型](https://dora.dev/ai/capabilities-model/questions/) [NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) [ISO/IEC 42001](https://www.iso.org/standard/81230.html)
- **第三线独立确认**：内部审计不承担风险应对决策，通过确认与咨询支撑董事会监督。[IIA](https://www.theiia.org/globalassets/site/resources/statements-of-position/tlm_assurance_advice_support_effective_gov_en.pdf)
- **AI 治理委员会 / CoE**：由 CEO/CTO/CRO/首席数据官/CFO/CISO 等组成，拥有 AI 风险偏好、政策、高风险用例审批、事件升级与“熔断”权；CoE 应是标准、评测、工具与人才的能力引擎，而不只是评审委员会（判断）。麦肯锡 2025 证据支持 CEO 亲自监督治理与更好底线表现相关。[McKinsey](https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai-how-organizations-are-rewiring-to-capture-value)

**表 1　关键活动的参考 RACI**（R 执行、A 最终负责、C 咨询、I 知会；判断，按组织裁剪）

| 活动 | 业务/产品 owner | QE/质量平台 | SRE/平台工程 | 安全 | 模型风险 | 合规 | 治理委员会/内审 |
|---|---|---|---|---|---|---|---|
| 质量策略与门禁标准 | A | R | C | C | C | C | I |
| 需求/设计评审与验收标准 | A/R | C | C | C | — | C | I |
| 高风险 AI 用例上线 | A | C | C | C | R | C | A（审批）/I |
| 代码、测试、发布门禁执行 | A | R | R | C | — | I | I |
| LLM/Agent 评测与红队 | A | R | C | R | C | C | I |
| 生产事件与复盘 | A | C | R | C | C | I | I |
| 模型/Agent 持续监控与重训 | A | C | C | C | R | C | I |
| 度量、审计与年度评估 | A | R | C | C | C | C | A（内审） |

**AI 时代的角色变化**（事实 + 判断）：

- **测试人员 → 评测/质量工程师**：工作对象从用例扩展到 golden set、LLM-as-judge、RAG 忠实度、红队、漂移与 Agent 轨迹评测。花旗曾公开招聘“Generative AI Quality Engineer”，职责涵盖 Agentic AI 流程测试、RAG 管道验证、AI 安全与性能可靠性（公开招聘信息，岗位已下线）。[Citi 招聘](https://jobs.citi.com/job/pune/generative-ai-quality-engineer-assistant-vice-president/287/102161051536)
- **评审者的认知负荷上升**：DORA 2026 发现 AI 提速的“上游”常转化为评审与验证负担，建议把 AI 反馈前移到作者侧、缩小批量、以测试自动化替代部分人工评审。[DORA 2026 解读](https://dora.dev/insights/balancing-ai-tensions/) 谷歌 AutoCommenter 覆盖数万开发者，“有用率”从约 54% 提升到 80% 的目标，但 A/B 显示评审总时长没有显著变化；这说明 AI 评审可提升质量，却不会自动消除评审瓶颈。[AutoCommenter](https://ar5iv.labs.arxiv.org/html/2405.13565) 微软的内部 AI 评审助手已覆盖 90% 以上 PR、每月影响 60 万+ PR，仍定位为“辅助评审”。[Microsoft](https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/)
- **SRE 与平台工程**：从“告警响应”转向“Agent 运维护栏”，强调最小权限、可逆、审批与审计；信通院“驾驭工程”报告建议对探索、实现、验证、评估四类智能体分工，执行与评估角色隔离、评估智能体使用独立规则库，并对连续失败与无效重复自动熔断并通知人工。[CAICT](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)
- **模型风险与合规**：MRM 从“上线前审批”转为“独立验证 + 持续监控 + 年度复评”；SR 26-2 强调按机构模型风险画像裁剪，监管关注点覆盖模型全生命周期。[SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm)
- **质量 champion / AI champion**：嵌入业务团队，负责培训、案例、门禁反馈与工具落地；DORA 将“明确且已共识的 AI 立场”（培训、brown bag、政策清晰度）列为七项 AI 能力之一。[DORA AI 能力模型](https://dora.dev/ai/capabilities-model/questions/) WQR 也强调 AI 技能提升与“人仍是信任、伦理与质量的基石”。[Sogeti Humans in AI](https://labs.sogeti.com/humans-in-ai-the-unseen-backbone-of-quality-engineering/)
- **人在环与四眼原则**：EU AI Act 第 14 条要求高风险 AI 设计为可由自然人在使用期间有效监督；银行内控的“四眼原则”强调职责分离、交叉复核与双签；模型风险则由独立验证承担“第二双眼睛”。[EU AI Act](https://artificialintelligenceact.eu/article/14/) [UAE 央行内控规则](https://rulebook.centralbank.ae/en/rulebook/article-2-internal-control-framework-0) 判断：高风险变更和自主 Agent 动作应默认“人在环（可拒绝/接管）”，并按自主等级逐步放开。
- **责任到人**：每个门禁、每个 AI 用例、每个评测集都应有具名 owner；DORA 警告“孤岛式所有权”会造成开发、运维、发布互相指责，强调五项指标跨团队共担。[DORA 指标](https://dora.dev/guides/dora-metrics/)

## 三、度量：从“活动量”转向“结果 + 护栏”

**设计原则**：DORA 强调避免“把指标当目标”“一个指标包打天下”“跨异构应用横比”“孤立所有权”和“为竞争而度量”；SPACE 框架主张从满意度与福祉、绩效、活动、沟通协作、效率与流畅度五个维度理解研发效能，反对单指标。[DORA 指标](https://dora.dev/guides/dora-metrics/) [SPACE](https://dl.acm.org/doi/10.1145/3467845) DX 的 AI 度量框架建议按“使用—影响—成本”三阶段推进，先看使用，再看影响，最后算 ROI。[DX](https://getdx.com/blog/ai-measurement-framework-guide/) 判断：质量看护应采用“结果指标 + 护栏指标 + 领先指标”三层，并刻意保留相互制约的指标对（如 AI 代码占比 × 返工率、自动化覆盖率 × 变异得分）。

**表 2　交付、质量与运行指标字典（精选）**

| 类别 | 指标 | 口径/定义 | 用途与注意 | 依据 |
|---|---|---|---|---|
| 交付 | 部署频率 | 单位时间部署到生产的次数 | 吞吐；按应用/服务统计，不跨异构系统横比 | [DORA](https://dora.dev/guides/dora-metrics/) |
| 交付 | 变更前置时间 | 从提交到生产运行的时间 | 吞吐；关注等待与评审环节 | [DORA](https://dora.dev/guides/dora-metrics/) |
| 交付 | 失败部署恢复时间 | 失败部署到恢复服务的时长 | 取代 MTTR；测“恢复”而非纯故障时长 | [DORA](https://dora.dev/guides/dora-metrics/) |
| 交付 | 变更失败率 | 需立即干预（回滚/热修）的部署占比 | 稳定性；防“只求快” | [DORA](https://dora.dev/guides/dora-metrics/) |
| 交付 | 部署返工率 | 因生产事故而发生的计划外部署占比 | 2024 年新增第五指标；AI 提量后尤其关键 | [DORA 2024](https://dora.dev/research/2024/dora-report/) |
| 运行 | SLO/错误预算 | SLO 为可靠性目标；错误预算=1−SLO | 发布冻结、自动暂停/回滚；与业务黄金指标绑定 | [Google SRE](https://sre.google/sre-book/embracing-risk/) |
| 运行 | MTTD/MTTR/事故复发率 | 检测时长/恢复时长/重复根因事故占比 | 需与失败部署恢复时间区分；复发率检验复盘是否真改 | 常用定义（判断） |
| 质量 | 缺陷逃逸率（EDR） | 上线后发现的缺陷/缺陷总数，设时间窗（如 90 天） | 与质量成本并报；高 EDR 提示左移、覆盖或环境问题 | [ISTQB TBOK](https://tbok.istqb.org/search?q=defect+report) |
| 质量 | 质量成本（CoQ） | 预防+鉴定+内部失败+外部失败成本 | 把质量转成财务语言；外部失败通常最贵 | [ASQ](https://asq.org/quality-resources/cost-of-quality) |
| 测试 | 测试覆盖率 | 被执行的代码行/分支占比 | Google 参考：60% 可接受、75% 良好、90% 优秀；必要不充分 | [Google Testing](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html) |
| 测试 | 变异得分 | 被杀死变异体/总变异体 | 检验测试“断言有效性”；成本高，适合核心模块 | [Stryker](https://stryker-mutator.io/docs/General/faq/) |
| 测试 | flaky 率 | flaky 用例占比或 flaky 运行占比 | 谷歌曾观察到约 1.5% 运行 flaky、约 16% 用例出现过 flaky；先治理再谈门禁 | [Google Testing](https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html) |
| 测试 | 自动化覆盖率 | 自动化用例/总用例 | WQR 显示平均仅覆盖约三分之一用例；不以数量论 | [WQR](https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf) |

**表 3　AI 质量与供应链指标字典（精选）**

| 类别 | 指标 | 口径/定义 | 用途与注意 | 依据 |
|---|---|---|---|---|
| AI | AI 代码占比 | AI 生成并被采纳的代码/新增代码 | 谷歌称 2024-10 已“超过四分之一的新代码由 AI 生成、经工程师评审接受”；只是采用度，不等于质量 | [Google](https://blog.google/company-news/inside-google/message-ceo/alphabet-earnings-q3-2024/) |
| AI | AI 评审/建议采纳率 | 被采纳或标记有用的 AI 建议/总建议 | JPM ARC-V 持续监控 Agent 表现与采纳率；需结合缺陷、返工与评审时长 | [JPM ARC-V](https://dl.acm.org/doi/abs/10.1145/3803437.3805221) |
| AI | 幻觉率 | 含无依据/错误陈述的样本占比 | 依赖任务与数据集（如摘要场景的 HHEM）；不能跨任务简单比较 | [Vectara](https://github.com/vectara/hallucination-leaderboard) [NIST AI 600-1](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) |
| AI | 评测集通过率 | 通过用例/评测集用例 | 冻结 golden set + 线上抽检 + 人工复核；LLM-as-judge 需校准 | [LLM-as-judge](https://arxiv.org/abs/2306.05685) |
| AI | 红队通过率 | 未发现高危问题的红队用例占比 | NIST 生成式 AI 档案给出红队方法；先定义攻击面与严重度分级 | [NIST AI 600-1](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) |
| AI | 提示注入拦截率 | 被拦截/识别的攻击样本/总攻击样本 | OWASP LLM01:2025 列为 LLM 应用首位风险；需含绕过集、持续更新 | [OWASP LLM Top 10](https://owasp.org/www-project-top-10-for-large-language-model-applications/assets/PDF/OWASP-Top-10-for-LLMs-v2025.pdf) |
| AI | 模型漂移 | 数据漂移、预测漂移与性能衰减 | 设阈值告警、抽样复核与再训练/回滚机制 | [Google Cloud](https://docs.cloud.google.com/gemini-enterprise-agent-platform/machine-learning/model-monitoring/overview?hl=en) |
| AI | 采用×稳定性联合观察 | AI 采用率与变更失败率/返工率/事故复发率同看 | DORA 2025：AI 采用与吞吐、产品表现正相关，也与不稳定性上升相关 | [DORA 2025](https://dora.dev/research/2025/dora-report/) |
| 供应链 | SBOM 覆盖率 | 有 SBOM 的制品/总制品；覆盖传递依赖 | CISA 2025 最小要素强调全组件覆盖与“已知未知”；SBOM 是清单不是安全证明 | [CISA SBOM](https://www.cisa.gov/sites/default/files/2025-08/2025_CISA_SBOM_Minimum_Elements.pdf) |
| 供应链 | 签名/来源证明覆盖率 | 有签名或 provenance 的制品/总制品 | SLSA v1.2 分 Build/Source 双轨；证明来源与完整性，不证明“无漏洞” | [SLSA v1.2](https://slsa.dev/spec/v1.2/) |
| 供应链 | 高危/KEV 修复时长 | 按暴露面、KEV、可利用自动化、技术影响分层计时 | CISA BOD 26-04（2026-06-10）取代 BOD 22-01/19-02；最紧急情形示例为 3 天 | [CISA BOD 26-04](https://www.cisa.gov/news-events/directives/bod-26-04-implementation-guidance-prioritizing-security-updates-based-risk) |
| 供应链 | 漏洞/事件报告时效 | 发现后 24 小时早期预警、72 小时通报、14 天最终报告 | 欧盟 CRA 第 14 条自 2026-09-11 适用；纳入事件响应 SLA | [CRA 第 14 条](https://cra.nbu.gov.sk/en/article-14-comes-into-force-what-can-manufacturers-expect-from-11-september-2026/) |

**解读要点**（判断）：(1) 用“AI 代码占比”“建议采纳率”反映采用与工具效率，但必须与返工率、缺陷逃逸率、评审等待时间配对，否则会奖励“多产代码”而非“多交付价值”。(2) 度量要能“反证”：腾讯实践提出门禁规则要能被反证（如故意删断言、断开依赖，看门是否真的拦住），并区分每次提交的快门禁与合入前的慢门禁、线上门禁回流。[腾讯实践整理](https://developer.aliyun.com/article/1788287) (3) 用问卷/体验数据补足系统指标，避免把“感知提效”当成事实：METR 的随机对照试验中，开发者预期提速 24%、事后仍自评提速 20%，实际却慢了 19%；2026-02 的后续更新指出新实验因参与者偏差而信号不可靠。[METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) [METR 更新](https://metr.org/blog/2026-02-24-uplift-update/)

## 四、成熟度与评估

**混沌工程成熟度（CEMM）**：通信行业标准 YD/T 6485-2025《混沌工程能力成熟度模型》于 2025-07-02 发布、2025-11-01 实施，评估组织在“工程熟练度、应用成效度、组织建设度”三个维度的能力，分初始、基础、全面、优秀、卓越五级；配套《混沌工程平台能力要求》把平台分为基础级、增强级、先进级。参评单位包括华泰证券、蚂蚁、建信金科、浦发、农业银行、招商银行等，说明金融业已把韧性验证纳入组织级评估。[YD/T 6485](https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html) [CEMM 五级](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407) [平台分级](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407)

**AI 时代的成熟度**：信通院 2026 年报告把“驾驭工程”定义为给智能体构建运行环境、约束规则与反馈闭环的系统工程方法，提出连接、编排、循环、效能、安全、评估优化六能力与四层技术框架，并给出 L1 工具接入、L2 运行底座、L3 治理闭环、L4 协同自治、L5 规模生产五级；进入 L3 前需完成权限分级与审计事件定义，L1 强调能力可登记、可调用、可关停与人工确认，L2 强调长任务状态稳定。[CAICT 报告](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm) [CAICT 解读](http://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247502001&idx=2&sn=00e02881f78f63189cb584a5c20c51e7) WQR 2025-26 显示行业分布仍呈“试点困境”：11% 放弃、43% 实验、15% 规模化；DORA 则以七项 AI 能力（清晰 AI 立场、健康数据生态、AI 可访问内部数据、强版本控制、小批量、以用户为中心、高质量内部平台）作为“放大 AI 收益”的评估维度。[WQR](https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf) [DORA AI 能力](https://dora.dev/ai/capabilities-model/questions/)

**表 4　AI 质量成熟度对照（作者综合，非正式标准）**

| 等级 | 特征 | 关键证据 | 对标 |
|---|---|---|---|
| L1 工具化 | 个人试用 AI，无统一政策与评测集 | 工具清单、使用日志 | CAICT L1；WQR“实验/放弃” |
| L2 流程化 | AI 使用政策、版本控制、门禁 owner、评测集 v1 | 政策、RACI、golden set、门禁规则 | CAICT L2；CEMM 基础 |
| L3 平台化 | 质量数据平台、自动门禁、SLO/错误预算、SBOM/签名 | 平台 SLO、门禁拦截率、供应链覆盖率 | CAICT L3；CEMM 全面 |
| L4 量化治理 | 风险分级、独立验证、红队、漂移监控、审计证据链 | MRM 报告、红队报告、审计发现闭环 | CAICT L4；CEMM 优秀 |
| L5 受控自治 | 反馈飞轮、Agent 在护栏内自主执行、持续评测与成本治理 | 自治等级、熔断/回滚记录、ROI 报告 | CAICT L5；CEMM 卓越 |

**评估方法**（判断）：以 DORA Quick Check/五项指标与 SPACE 调查做基线；以 CEMM、信通院驾驭工程模型做能力自评；以 CoQ、EDR、flaky、变异得分做质量体检；以 eval/红队/漂移做 AI 专项评估；最后用外部审计与监管映射校验证据链。注意自评偏差：METR 的“感知 vs 实测”差距说明不能只靠问卷，应尽量用系统遥测与对照试验。[METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/)

## 五、落地：评估 → 路线图 → 试点 → 规模化 → 治理

**五步法**：① 评估基线（交付、质量、AI 采用、供应链、治理缺口）；② 制定 90 天/12 个月路线图与预算；③ 选 1-2 个试点（一个低风险、一个高价值/高风险沙箱）；④ 平台化与规模化（自助、培训、champion、门禁自动化）；⑤ 治理常态化（AI 治理委员会、MRM、内审、监管映射、季度复盘）。

**表 5　90 天 / 12 个月路线图（建议）**

| 阶段 | 重点动作 | 交付物/验收 |
|---|---|---|
| 0-30 天 | 用 DORA Quick Check、EDR/CoQ、flaky、评审时长建基线；盘点 AI 用例并按风险分级；审计门禁、SBOM/签名；指定各门禁 owner | 基线报告、AI 用例与风险台账、门禁 owner 名单、AI 使用政策 v1 |
| 31-60 天 | 选试点；定义 golden set、红队范围、护栏与人工接管；对照 DORA 七项 AI 能力做差距分析；建立指标字典 | 试点章程、评测集 v1、RACI 与指标字典 |
| 61-90 天 | 试点上线（人在环）；观测 DORA 五项、返工、缺陷逃逸、验证时间、评审等待；做“反证”测试验证门禁有效 | 试点复盘、门禁规则 v1、护栏与升级流程 |
| 4-6 月 | 建质量数据平台 MVP、作者侧 AI 评审、测试生成/影响分析、SBOM 与签名流水线；培训与 champion 网络 | 平台 MVP、自动化门禁、培训覆盖、首批 champion |
| 7-9 月 | 扩大到更多团队；AI 模型/Agent 纳入 MRM 与独立验证；SLO/错误预算门禁；按风险分层的漏洞 SLA | MRM 报告、SLO 策略、供应链 SLA、审计轨迹 |
| 10-12 月 | 治理委员会季度节奏；年度内审；ROI 复盘；路线图 v2 | ROI 报告、审计证据包、目标成熟度评级 |

**常见误区**（判断）：只买工具不改流程；以覆盖率/用例数/自动化率为目标；把 AI 代码占比、建议采纳率当作生产力；门禁只“审查”不可执行、无 owner、无例外到期；评测集由供应商提供且从不更新；不做基线就宣称提效；低估验证税与评审瓶颈；把 J 曲线误判为失败而过早撤资；用“AI 采用率”作为考核指标。

**ROI / TCO**：DORA 2026 ROI 报告把价值路径描述为“七项 AI 能力 → DORA 交付指标 → 开发者体验/用户体验 → 成本节约与收入增长”，ROI 采用（价值−投资）/投资；报告以 500 人工程组织、人均全负荷成本 17.6 万美元为例说明测算方法，并把早期下滑称为“转型学费”。[DORA ROI](https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf) [InfoQ](https://www.infoq.cn/article/IgGuKFh9qmKmFEIZeR4t) TCO 应计入工具许可、平台建设、评测/红队、MRM 与合规、培训、验证与评审时间、事故与返工成本（判断）。WQR 中 11% 的组织放弃 AI 项目，提示“试点困境”本身即是成本。[WQR](https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf)

**工具与平台生态**：AI 代码评审（谷歌 AutoCommenter、微软 AI review、Meta RADAR）、测试生成与影响分析、评测/护栏/红队、AIOps 与 RCA、质量数据平台（DORA/DX、Copilot 使用指标）、供应链（SBOM/SLSA/Sigstore）、模型监控。工具是载体，门禁、数据、责任与反馈闭环才是本体（判断）。[AutoCommenter](https://ar5iv.labs.arxiv.org/html/2405.13565) [Microsoft](https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/) [RADAR](https://dl.acm.org/doi/pdf/10.1145/3832783.3834493) [Copilot 指标](https://docs.github.com/en/enterprise-cloud@latest/copilot/reference/copilot-usage-metrics/copilot-usage-metrics)

## 六、组织与文化：质量内建、责任与验证成本

**质量内建与责任**：质量不是测试阶段的“关卡”，而是第一线在状态转换（提交→合入→发布→上线）上的证据与决策。腾讯实践强调“审批是人在判断、可被绕过；门禁是系统判断、不可绕过”，且门禁规则要能反证、快门禁/慢门禁分层、线上问题回流用例库与判据。[腾讯实践整理](https://developer.aliyun.com/article/1788287) 制度上以 IIA 三线模型与 SR 26-2 的独立验证安放责任；文化上以无责复盘、跨团队共担 DORA 指标替代部门间指责（判断）。

**度量反模式**：WQR 指出当前 QE 度量常“测活动而非结果”；DORA 明确把覆盖率、部署频率等单一指标设为目标会诱发博弈；谷歌也强调覆盖率是“必要但不充分”。[Sogeti QE](https://www.sogeti.com/featured-articles/quality-engineering-in-agile-from-control-to-strategic-enablement/) [DORA](https://dora.dev/guides/dora-metrics/) [Google Testing](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html) 判断：AI 时代新增的反模式是把“AI 生成代码比例”“采纳率”做成 KPI，这会同时奖励产量与迎合评审，却掩盖返工、验证税与技能退化。

**AI 采用与验证成本的平衡**：DORA 2026 把“验证税”视为 AI 的主要直接障碍，且发现 AI 采用与交付不稳定性上升相关；METR 的 19% 变慢与 2026 年更新说明“个体感知”与“系统结果”可能背离；WQR 强调人仍是信任与伦理的基石。[DORA 2026](https://dora.dev/insights/balancing-ai-tensions/) [METR](https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/) [METR 更新](https://metr.org/blog/2026-02-24-uplift-update/) [Sogeti Humans in AI](https://labs.sogeti.com/humans-in-ai-the-unseen-backbone-of-quality-engineering/) 建议：把验证能力（评审、测试自动化、评测、红队）与 AI 采用同步投资；用“作者侧 AI 反馈 + 小批量提交”降低评审瓶颈；保留深度技能训练与人工接管；以试点/对照队列评估真实 ROI，而非只看工具使用率。[DORA 2026](https://dora.dev/insights/balancing-ai-tensions/) [DORA ROI](https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf)

**给三类角色的三句话**（判断）：CTO——把质量当作系统工程投资，平台与验证能力优先于工具采购；质量负责人——为每个门禁/评测集指定 owner，用结果 + 护栏指标取代活动量；风险与合规负责人——用三线模型、独立验证与证据链把 AI 风险变成可审计、可持续运营的常态。

## 参考文献（按主题）

**标准与监管**
1. IIA. *Three Lines Model: Assurance and Advice in Support of Effective Governance*（2026 立场声明）. https://www.theiia.org/globalassets/site/resources/statements-of-position/tlm_assurance_advice_support_effective_gov_en.pdf
2. European Union. *AI Act*, Article 14: Human Oversight. https://artificialintelligenceact.eu/article/14/ ；官方文本：https://eur-lex.europa.eu/eli/reg/2024/1689/oj
3. Federal Reserve et al. *SR 26-2: Revised Guidance on Model Risk Management*（2026-04-17，取代 SR 11-7 与 SR 21-8）. https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
4. OCC. *Bulletin 2026-13: Model Risk Management: Revised Guidance*. https://www.occ.ustreas.gov/news-issuances/bulletins/2026/bulletin-2026-13.html
5. NIST. *AI Risk Management Framework (AI 100-1)*. https://www.nist.gov/itl/ai-risk-management-framework ；*Generative AI Profile (AI 600-1)*. https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence
6. ISO/IEC 42001:2023. *AI management system*. https://www.iso.org/standard/81230.html
7. CISA. *2025 Minimum Elements for a Software Bill of Materials*. https://www.cisa.gov/sites/default/files/2025-08/2025_CISA_SBOM_Minimum_Elements.pdf
8. CISA. *BOD 26-04: Prioritizing Security Updates Based on Risk*（2026-06-10，取代 BOD 22-01/19-02）. https://www.cisa.gov/news-events/directives/bod-26-04-implementation-guidance-prioritizing-security-updates-based-risk
9. 欧盟 CRA 第 14 条报告义务（24h/72h/14 天，2026-09-11 起）. https://cra.nbu.gov.sk/en/article-14-comes-into-force-what-can-manufacturers-expect-from-11-september-2026/
10. 工业和信息化部. YD/T 6485-2025《混沌工程能力成熟度模型》（2025-07-02 发布，2025-11-01 实施）. https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html
11. 中国信通院.《驾驭工程：赋能智能原生软件工程研究报告（2026年）》. https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm
12. SLSA. *SLSA Specification v1.2*. https://slsa.dev/spec/v1.2/
13. OWASP. *Top 10 for LLM Applications 2025*. https://owasp.org/www-project-top-10-for-large-language-model-applications/assets/PDF/OWASP-Top-10-for-LLMs-v2025.pdf

**报告与研究**
14. DORA. *State of AI-assisted Software Development 2025*. https://dora.dev/research/2025/dora-report/
15. DORA. *2024 Accelerate State of DevOps Report*. https://services.google.com/fh/files/misc/2024_final_dora_report.pdf
16. DORA. *DORA's software delivery performance metrics*. https://dora.dev/guides/dora-metrics/
17. DORA. *DORA AI Capabilities Model*（含七项能力问卷）. https://dora.dev/ai/capabilities-model/questions/
18. DORA. *Balancing AI tensions: Moving from AI adoption to effective SDLC use*（2026-03-10）. https://dora.dev/insights/balancing-ai-tensions/
19. DORA. *ROI of AI-assisted Software Development*（2026）. https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf
20. InfoQ 中文.《谷歌 DORA 团队发布新报告：扎实的工程基础决定了 AI 投资回报》. https://www.infoq.cn/article/IgGuKFh9qmKmFEIZeR4t
21. OpenText/Capgemini/Sogeti. *World Quality Report 2025-26（17th Edition）*. https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf
22. Sogeti. *The future of quality engineering: trust, velocity, and AI readiness*（2025-12-22）. https://www.sogeti.com/featured-articles/the-future-of-quality-engineering-trust-velocity-and-ai-readiness/
23. Sogeti. *Quality Engineering in agile: From control to strategic enablement*（2026-01-13）. https://www.sogeti.com/featured-articles/quality-engineering-in-agile-from-control-to-strategic-enablement/
24. Sogeti. *Test data management: From compliance burden to strategic enabler*（2026-01-21）. https://www.sogeti.com/featured-articles/test-data-management-from-compliance-burden-to-strategic-enabler/
25. Sogeti Labs. *Humans in AI: the unseen backbone of quality engineering*（2026-05-26）. https://labs.sogeti.com/humans-in-ai-the-unseen-backbone-of-quality-engineering/
26. McKinsey. *The state of AI: How organizations are rewiring to capture value*（2025-03）. https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai-how-organizations-are-rewiring-to-capture-value
27. Forsgren et al. *The SPACE of Developer Productivity*. Communications of the ACM, 2021. https://dl.acm.org/doi/10.1145/3467845
28. ASQ. *Cost of Quality (COQ)*. https://asq.org/quality-resources/cost-of-quality
29. ISTQB. *TBOK: Escaped defect rate*. https://tbok.istqb.org/search?q=defect+report
30. Stryker Mutator. *FAQ: mutation score*. https://stryker-mutator.io/docs/General/faq/
31. METR. *Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity*（2025-07-10）. https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/ ；更新：https://metr.org/blog/2026-02-24-uplift-update/
32. DX. *AI measurement framework: Complete guide for engineering leaders*. https://getdx.com/blog/ai-measurement-framework-guide/

**官方博客、案例与工具**
33. Google. *Q3 earnings call: CEO's remarks*（2024-10-29，“more than a quarter of all new code... generated by AI”）。https://blog.google/company-news/inside-google/message-ceo/alphabet-earnings-q3-2024/
34. Google Testing Blog. *Code Coverage Best Practices*（2020-08）. https://testing.googleblog.com/2020/08/code-coverage-best-practices.html
35. Google Testing Blog. *Flaky Tests at Google and How We Mitigate Them*（2016-05）. https://testing.googleblog.com/2016/05/flaky-tests-at-google-and-how-we.html
36. Google SRE. *Embracing Risk*. https://sre.google/sre-book/embracing-risk/
37. Google Cloud. *Model Monitoring overview*. https://docs.cloud.google.com/gemini-enterprise-agent-platform/machine-learning/model-monitoring/overview?hl=en
38. Microsoft. *Enhancing code quality at scale with AI-powered code reviews*. https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/
39. Meta. *RADAR: AI-assisted code review at scale*（ACM FSE 2026？）. https://dl.acm.org/doi/pdf/10.1145/3832783.3834493
40. Google. *AI-Assisted Code Review with AutoCommenter*. https://ar5iv.labs.arxiv.org/html/2405.13565
41. JPMorgan Chase. *ARC-V: Multi-agent requirements and code verification*（论文）. https://dl.acm.org/doi/abs/10.1145/3803437.3805221
42. GitHub Docs. *Data available in Copilot usage metrics*. https://docs.github.com/en/enterprise-cloud@latest/copilot/reference/copilot-usage-metrics/copilot-usage-metrics
43. 中国信通院云大所.《智能原生软件工程 驾驭工程能力成熟度模型》首批评估与报告解读（2026-10）. http://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247502001&idx=2&sn=00e02881f78f63189cb584a5c20c51e7
44. 中国信通院. 混沌工程成熟度（CEMM）五级与平台能力三级评估说明. http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407
45. 腾讯质量门禁实践整理（阿里云开发者社区）. https://developer.aliyun.com/article/1788287
46. Citi. *Generative AI Quality Engineer* 招聘信息（岗位已下线）. https://jobs.citi.com/job/pune/generative-ai-quality-engineer-assistant-vice-president/287/102161051536

> **来源说明**：DORA 2025/2024、WQR 2025-26、CEMM、SR 26-2、CISA BOD 26-04、SLSA v1.2、IIA 2026、EU AI Act 第 14 条、NIST、ISO/IEC 42001、METR 等以官方或原始发布为准；WQR 部分比例（如 43% 实验、11% 放弃）来自 Sogeti/OpenText 公开摘要；腾讯门禁实践为公开整理稿；Citi 招聘信息为公开招聘页且已下线；CAICT 报告的 67.3%/31.2% 等数据以报告原文为准。本文的 RACI、AI 质量成熟度五级、90 天/12 个月路线图为作者综合建议，不是监管或标准要求。
