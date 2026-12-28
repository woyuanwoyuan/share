# 端到端需求—开发—交付质量看护流程调研

**任务**：task-5｜**日期**：2026-12-25｜**范围**：需求→设计→开发→测试→发布→运行→复盘｜**说明**：关键事实内联标注来源；【事实】为公开资料（含厂商自报、观察性研究），【判断】为本报告分析；部分细节来自官方 PDF/页面搜索摘要或转载，已标注；局限见文末。

## 1. 摘要：七条关键发现

1. **AI 把瓶颈推向验证**：DORA 2025（近 5,000 人）显示 90% 用 AI、80%+ 自评提效，但 30% 对 AI 代码信任很少或没有；采用度与吞吐、不稳定性同升（[DORA 2025](https://dora.dev/research/2025/dora-report/)、[Balancing AI tensions](https://dora.dev/insights/balancing-ai-tensions/)）。2024 年曾估采用度每 +25%，吞吐 -1.5%、稳定性 -7.2%（[DORA 2024](https://services.google.com/fh/files/misc/2024_final_dora_report.pdf)）；2026 ROI 报告称最大障碍是“验证税”（[DORA ROI 2026](https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf)）。
2. **风险分层自动化有生产证据**：Meta RADAR 评审 535K+ diff、自动落地 331K+、峰值 25K/日，批准率 60.31%；revert 率为对照的 1/3、生产事故率为 1/50，中位关闭快 4.3 倍、评审墙钟 -35%；背景：单 diff 行数 +105.9%、人均 diff +51%，80%+ 增量来自 agentic AI（观察性，[RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)）。
3. **需求侧 AI 验证已上线**：JPMorgan ARC-V（FSE 2026）以多智能体评审需求工单、验证代码-需求一致性，value statements 与 acceptance criteria 质量分分别 +8.5、+4，79% 会逃逸到生产的缺陷在测试前发现（[ARC-V](https://conf.researchr.org/details/fse-2026/fse-2026-industry-papers/20/Industrial-Deployment-of-an-AI-Multi-Agent-System-for-Requirements-Driven-Code-Verifi)）。
4. **Code review 重构为多层验证+风险分级**：Anthropic 自报：Claude Code 约 90% 代码由 AI 编写，6-9 月合并 PR 翻倍、回退占比降 40%+；六层检查、人工审批按风险 0/1/2 人、agent 不算人类批准、批准仅对特定 commit 有效、事故转每日 eval（未独立审计，[Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)）。
5. **重流程 CAB 让位于同行评审+自动化**：DORA 2019 研究显示外部变更审批委员会对交付绩效有负面影响，且无证据表明其降低变更失败率（[DORA change approval](https://dora.dev/capabilities/streamlining-change-approval/)）；腾讯实践概括为“审批可被说服、门禁不可绕过，门禁对象是状态转换”（公开整理，[腾讯门禁](https://developer.aliyun.com/article/1788287)）。
6. **测试智能化转向选择、判定与治理**：Meta TestGen-LLM 75% 生成测试可构建、57% 稳定通过、25% 提升覆盖，改进 11.5% 测试类；据 State of AI 2024 转述，73% 建议被接受（[TestGen-LLM](https://dl.acm.org/doi/10.1145/3663529.3663839)、[State of AI](https://www.stateof.ai/2024-explore/agents)）；Meta 预测性测试选择将测试基础设施成本约减半、仍捕获 >95% 失败（[PTS](https://dl.acm.org/doi/10.1109/ICSE-SEIP.2019.00018)）；Google 以 TAP 测试选择、推测执行与 flaky 预测支撑规模 CI（[TAP](https://ieeexplore.ieee.org/abstract/document/7965447)、[Speculative](https://www.computer.org/csdl/proceedings-article/icst/2025/10988976/26S4E4J14Qg)、[Presubmit Rescue](https://dl.acm.org/doi/10.1145/3643656.3643896)）。
7. **证据链标准成形、AI 全链路仍有缺口**：SLSA v1.2 Source L3/L4（签名来源、代码评审）、in-toto/Sigstore、CycloneDX ML-BOM，叠加 NIST SSDF/800-204D、EU AI Act、EU DORA、SR 26-2（2026-04 取代 SR 11-7/SR 21-8）的留痕要求；但无单一标准贯通“人批任务→agent→代码→测试→部署”，需自建证据账本（[SLSA](https://slsa.dev/spec/v1.2/)、[SSDF](https://csrc.nist.gov/pubs/sp/800/218/final)、[EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)、[SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm)、[SE Factory](https://arxiv.org/html/2611.21623)）。中国：信通院 2026-09《驾驭工程》提出 L1-L5（工具接入→运行底座→治理闭环→协同自治→规模生产）与连接/编排/循环/效能/安全/评估优化六能力，联合 30+ 单位编制标准（[驾驭工程](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)、[标准评估](http://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247500785&idx=2&sn=d88ba2c561064a5f6e1112ecbe91a6f1)）；IEEE 3398-2026 将软件工程 AI 分为 C0-C5 六级（[IEEE 3398](https://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247502787&idx=2&sn=5de62ca3d44ceae10c7dc094de6d4e2a)）。

【判断】质量看护正从“阶段审批”转向“状态转换上的证据链+不可绕过门禁+独立验证+责任到人”，并以风险分级、可逆交付和反馈飞轮控制验证成本。

## 2. 总体框架：左移+右移+反馈飞轮

【事实】DORA 2025 视 AI 为“放大器”，七个放大条件为：清晰 AI 立场、健康数据生态、AI 可访问内部数据、强版本控制、小批量、以用户为中心、高质量内部平台（[DORA AI Capabilities](https://dora.dev/ai/capabilities-model/report/)）。五项交付指标：变更前置时间、部署频率、失败部署恢复时间、变更失败率、部署返工率（[DORA metrics](https://dora.dev/guides/dora-metrics/)）。

【判断】三环为：**左移环**（需求/设计/代码阶段以可验证标准、威胁建模、静态与契约检查、测试左移早暴露缺陷）；**右移环**（灰度、feature flag、可观测性、混沌与全链路压测在生产验证，由 SLO/错误预算决定继续或回退，[Google SRE](https://sre.google/workbook/canarying-releases/)、[Flagger](https://flagger.app/)、[蚂蚁压测](https://qcon.infoq.cn/2025/shanghai/speaker/9815)）；**反馈飞轮**（事故、回退、逃逸缺陷转化为 eval、回归测试、规则与门禁，再反哺需求与评审，[Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)、[RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)、[驾驭工程](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)）。四原则：风险分级、证据默认、人类问责、可逆优先。腾讯“门禁是机制不是流程”：按该位置能拿到的证据分层设闸，并设反证（删断言/断依赖）验证门是否真拦（[腾讯门禁](https://developer.aliyun.com/article/1788287)，整理转述）。

## 3. 需求：把“可验证”写进入口

【事实】ISO/IEC/IEEE 29148:2018 要求需求必要、无歧义、完整、单一、可行、可追溯、可验证（[ISO 29148](https://www.iso.org/standard/72089.html)）；ISO 25010:2023 九项产品质量特性可作为 NFR 共同语言（[ISO 25010](https://www.iso.org/standard/78176.html)）；验收标准常以 Given-When-Then 写成可执行规范（[Cucumber](https://cucumber.io/docs/gherkin/reference/)）；Scrum Guide 2020 将 Definition of Done 列为承诺，DoR 需团队自定（[Scrum Guide](https://scrumguides.org/scrum-guide.html)、[Scrum.org](https://www.scrum.org/resources/blog/ready-or-not-demystifying-definition-ready-scrum)）。

【判断】需求门禁最小集：AC 可测（含边界/异常）、唯一 ID 与追溯链接、风险标签（业务/合规/数据/AI 影响）、变更影响分析、高风险业务与合规签核；需求追踪矩阵（RTM）按需求 ID 双向关联设计、代码、测试、发布与运行证据。变更管理以同行评审满足职责分离、以持续测试/CI/可观测性早期发现坏变更，CAB 转向战略协调与高风险业务取舍（[DORA change approval](https://dora.dev/capabilities/streamlining-change-approval/)）；金融叠加 EU DORA 的 ICT 风险管理/韧性测试（[EU DORA](https://eur-lex.europa.eu/eli/reg/2022/2554/oj)）与 SR 26-2 的模型风险治理（[SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm)）；风险分级参照 EU AI Act 风险分层（[EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)）与金融“3+12+X”分层分级（[3+12+X](https://m.mpaypass.com.cn/news/202512/01095534.html)）。

**AI 辅助需求评审**：ARC-V 以三类 agent 做需求工单对标组织标准、代码对需求验证（commit 级反馈）、agent 表现与采用度监控（[ARC-V](https://conf.researchr.org/details/fse-2026/fse-2026-industry-papers/20/Industrial-Deployment-of-an-AI-Multi-Agent-System-for-Requirements-Driven-Code-Verifi)）；上下文感知 LLM 歧义检测优于领域无关基线，但语义/语用歧义仍依赖项目术语与上下文（[Cambridge 2026](https://www.cambridge.org/core/journals/proceedings-of-the-design-society/article/contextaware-large-language-models-for-ambiguity-detection-in-requirements/E3685BED3A8F7EC801E42CA699D392A7)）；ArgRE 以形式化论辩做多智能体需求协商（[ArgRE](https://ieeexplore.ieee.org/abstract/document/11610972)）；Adversarial Review 以 reviewer+critic 结构化分歧提升评审（ICML 2026，F1 0.457→0.533，[AR](https://arxiv.org/html/2608.18167v1)）；Google Jules 在变更完成前引入 critic（[Jules](https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/)）。【判断】AI 应嵌入工单，产出“AC 草案+歧义/完整性清单+测试场景+风险标签”并由负责人确认；ARC-V 的 79% 说明需求侧回报最高，前提是把标准、业务约束与术语形式化为 agent 可读规则。

## 4. 设计：把质量属性变成可验证约束

【事实】Google 以 design doc 承载设计评审，记录目标、方案、替代方案与权衡（[SWE at Google ch10](https://abseil.io/resources/swe-book/html/ch10.html)）；架构决策以 ADR 记录背景、决策、后果与取代关系（[ADR](https://adr.github.io/)）。威胁建模应在设计早期开展并随架构更新；Microsoft SDL 使用 STRIDE（假冒、篡改、否认、信息泄露、拒绝服务、权限提升），OWASP Threat Dragon 支持 STRIDE/LINDDUN 等并产出数据流图与缓解措施（[Microsoft Learn](https://learn.microsoft.com/en-us/training/modules/design-solutions-secure-applications/4-evaluate-application-threats-threat-modeling)、[Threat Dragon](https://www.threatdragon.com/docs/home/about.html)）。可测试性依赖清晰接缝、依赖注入与 test doubles（[SWE at Google ch13](https://abseil.io/resources/swe-book/html/ch13.html)）；NFR 以 ISO 25010 为框架落到延迟分位、可用性 SLO、恢复目标、安全基线等可测指标（[ISO 25010](https://www.iso.org/standard/78176.html)、[SRE SLO](https://sre.google/sre-book/service-level-objectives/)）。

【判断】设计出口准则：关键 NFR 可测；威胁模型覆盖数据流与信任边界、高风险项有处置；架构决策有 ADR；可测试/可观测方案与安全合规评审到位。证据：设计文档、ADR、威胁模型、NFR 测试计划、评审记录。AI 可起草威胁/测试场景、影响分析与 ADR 初稿，架构选择与风险接受归人（尚无如 ARC-V 的大规模 AI 设计评审数据）。

## 5. 开发：AI coding 下的评审、门禁与溯源

【事实】Meta 报告 AI 使单 diff 明显代码行数同比 +105.9%、人均 diff 量 +51%，80%+ 增量来自 agentic AI，评审容量跟不上；RADAR 以“作者/来源分类→资格规则→静态启发式→Diff Risk Score→LLM 自动评审→确定性校验”漏斗自动批准低风险 diff，DRS 阈值由 P25 放宽至 P50 后批准率 60.31%（[RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)）。
【事实】Anthropic 采用“六层检查+回滚兜底”：PR 前运行测试/构建/截图并由新上下文子 agent 复查；PR 上 AI 评审（多 agent 找 bug、另一组投票，过滤纯风格项）；安全评审可阻断；CI 阻断；人工审批按风险 0/1/2 人、agent 不算人、批准只对特定 commit 有效、仅受信作者走轻路径；merge queue、flag、分级发布与快速回滚；研究预览期有实质评审意见的内部 PR 从 16% 升至 54%（自报，[Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)）。
【事实】Google 评审以 code health 为最高标准、强调小 CL（[eng-practices](https://google.github.io/eng-practices/)）；DORA 研究表明 trunk-based、小批量、强版本控制与高绩效相关（[DORA capabilities](https://dora.dev/capabilities/trunk-based-development/)）。AI 评审进入主干：Google AutoCommenter 将最佳实践评论有用率从约 54% 提升到 80%（[AutoCommenter](https://ar5iv.labs.arxiv.org/html/2405.13565)）；Microsoft AI review 内部覆盖 90%+ PR、每月影响 600K+ PR（[Microsoft](https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/)）。供应链门禁含 GitHub secret scanning、code scanning/CodeQL、Dependabot（[GitHub security](https://docs.github.com/en/code-security/getting-started/github-security-features)）、OWASP CI/CD Top 10（[OWASP CI/CD](https://owasp.org/projects/top-10-cicd-security-risks)）、Copilot 公开代码匹配提示/过滤（[Copilot 公开代码](https://docs.github.com/en/enterprise-cloud@latest/copilot/how-tos/copilot-in-your-ide/copilot-for-common-tasks/find-matching-code)）、SLSA Source L3/L4 与 Build provenance（[SLSA](https://slsa.dev/spec/v1.2/source-requirements)）、in-toto 证言与 Sigstore 透明日志（[in-toto](https://in-toto.io/)、[Sigstore](https://www.sigstore.dev/)）、CycloneDX ML-BOM（[CycloneDX](https://ecma-international.org/publications-and-standards/standards/ecma-424/)）。

【判断】AI 代码需五类溯源：作者/来源（含模型、runbook）、会话与提示（关联需求/issue，[human-as-author](https://ar5iv.labs.arxiv.org/html/2605.17675)）、评审批准（人签核、逐 commit、agent 不代签）、构建供应链（签名/provenance/SBOM）、运行时（版本—配置—flag—事故）。AI review 的目标函数应是“人时最小化且 revert/incident 不上升”，并治理噪声与收敛性：Anthropic 记录过 50+ 轮反复、59% 的 blame 指向首轮已存在代码，于是设 3 轮上限、仅审新 diff、去重 finding（[Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)）。国内同向：腾讯 Harness 以阶段契约+P0-P6 门禁（TDD、根因先行、Verify 提供运行证据、独立 SubAgent 评分≥95）（[腾讯 Harness](https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md)）；阿里 15-agent 让实现与验证分离、交付含测试报告/审查证据/trace（[阿里多 Agent](https://github.com/aliyun/ai-agent-handbook/blob/b9fdb50f283f7c499111bd191a2de4a45baea478/06-case-study/%E7%AC%AC%2025%20%E7%AB%A0%E3%80%80%E7%A0%94%E5%8F%91%E6%95%88%E8%83%BD/%E7%BB%84%E7%BB%87%E5%8D%8F%E4%BD%9C%EF%BC%9A%E5%A4%9A%20Agent%20%E7%BB%84%E6%88%90%E7%A0%94%E5%8F%91%E5%B0%8F%E9%98%9F%EF%BC%8C%E6%8F%90%E5%8D%87%E4%BA%A4%E4%BB%98%E6%95%88%E7%8E%87.md)）；字节 AgentKit 以 Spec、权限/沙箱、门禁与度量提升自治（[字节 AgentKit](https://aicon.infoq.cn/202612/beijing/presentation/7416)）。

## 6. 测试：从跑全量到风险覆盖+证据

【事实】测试金字塔（Cohn 提出、Fowler 扩展）主张越高层测试越少；Google 以 Small/Medium/Large 按隔离性与依赖划分测试，并反对以大量 E2E 为主（[Google Testing Blog](https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html)）。契约测试以消费者驱动契约验证服务接口（[Pact](https://docs.pact.io/)）；服务虚拟化以可控模拟替代不可用/昂贵/不稳定上游（[WireMock](https://wiremock.org/docs/solutions/service-virtualization/)）；测试数据与环境强调隔离、可复现、防泄漏（判断）。
【事实】精准测试/TIA：Google 以 TAP 测试选择与结果数据控制规模 CI 负载（[Taming Google-scale](https://ieeexplore.ieee.org/abstract/document/7965447)），2025 年以推测性提交后周期优先发现新破坏（[Speculative Testing](https://www.computer.org/csdl/proceedings-article/icst/2025/10988976/26S4E4J14Qg)）；Meta 预测性测试选择以历史结果学习选测，论文称将测试基础设施成本降低约一半、仍捕获 >95% 的测试失败（[PTS](https://dl.acm.org/doi/10.1109/ICSE-SEIP.2019.00018)）；Google 以 ML 预测失败是否由 flaky 引起并自动忽略（[Presubmit Rescue](https://dl.acm.org/doi/10.1145/3643656.3643896)），Chrome 的 flaky 测试 40% 长期未解决（[Chrome flaky](https://dl.acm.org/doi/10.1145/3643656.3643899)）。性能与韧性：蚂蚁全链路压测覆盖链路染色、前置风险校验、流量隔离、秒级熔断、溯源定位、窗口/白名单与 AI 场景压测（[蚂蚁压测](https://qcon.infoq.cn/2025/shanghai/speaker/9815)）；混沌工程以稳态假设与受控实验建立信心（[Principles of Chaos](https://principlesofchaos.org/)）；安全测试以 OWASP ASVS/SAMM、SAST/DAST、模糊测试与红队/渗透测试构成（[OWASP](https://owaspsamm.org/)）；UAT 以用户需要、业务流程与验收标准为准（[ISTQB](https://glossary.istqb.org/)）。
【事实】AI 生成测试：Meta TestGen-LLM 只保留“可构建、稳定通过、提升覆盖”的测试（[TestGen-LLM](https://dl.acm.org/doi/10.1145/3663529.3663839)）；字节 TestGPT-Server 以 LLM 接口/代码分析+引导式 fuzzer 自动测试微服务 API（[TestGPT-Server](https://dl.acm.org/doi/10.1145/3696630.3728545)）；腾讯 WeTest QAgent 覆盖 AI 自动化测试、AI 用例管理、AI 专家智能体与智能压测（[WeTest QAgent](https://cloud.tencent.com.cn/developer/article/2582805)）；华为以分层自动化测试+精准测试验收 AI 代码（[华为](https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk)）。腾讯门禁要求“数字必须可信”：防空断言、mock 失效、连真服务、自动重试（[腾讯门禁](https://developer.aliyun.com/article/1788287)）。

【判断】测试门禁应基于风险覆盖+证据而非用例数：高风险路径需自动化+独立验证+UAT；TIA 保留全量/主干兜底；flaky 隔离、限时修复并度量；AI 生成测试须经构建/通过/覆盖/变异过滤，AI 做候选与归因，验收结论由证据与责任人确认。

## 7. 发布：可逆交付、分级审批与错误预算

【事实】release train（如 SAFe ART）以共同节奏协调多团队交付，适合大型/受监管组织（[SAFe ART](https://framework.scaledagile.com/team-and-technical-agility-discipline)）；持续交付强调小批量与按需发布（[DORA 2025](https://dora.dev/research/2025/dora-report/)）。渐进式交付以金丝雀/蓝绿、流量切换与指标分析降低爆炸半径，Flagger/Argo Rollouts 可自动推进或回滚（[Flagger](https://flagger.app/)、[Argo Rollouts](https://argo-rollouts.readthedocs.io/en/stable/)）；feature flag 解耦部署与发布，须管理生命周期与债务（[Fowler](https://martinfowler.com/articles/feature-toggles.html)）。Google SRE 以 SLO/错误预算平衡速度与可靠性（错误预算=1-SLO，耗尽则收紧发布、投入可靠性），并以 canary 与发布工程保障可逆（[SRE Workbook](https://sre.google/workbook/error-budget-policy/)、[SRE Book](https://sre.google/sre-book/release-engineering/)）；merge queue 防止“各自通过、合并即坏”（[GitHub](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)）。
【事实】变更审批：DORA 2019 建议审批前移到同行评审，以持续测试/CI/可观测性替代重流程 CAB，并指出“对所有变更一视同仁”是常见误区、应按风险分级（[DORA change approval](https://dora.dev/capabilities/streamlining-change-approval/)）。Anthropic 以变更定级（0/1/2 人）、仅受信作者走轻路径、agent 不代签（[Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)）；Meta DRS 原为 code freeze 期间允许低风险 diff 落地而设计，并支持按组织配置阈值（[RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)）。金融叠加 EU DORA 的 ICT 风险管理/韧性测试/事件报告（[EU DORA](https://eur-lex.europa.eu/eli/reg/2022/2554/oj)）与 SR 26-2 的模型治理（[SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm)）。

【判断】发布门禁=自动证据门禁（测试、SAST/SCA、SBOM、签名/来源、SLO 预检、错误预算）+风险分级人工签核（高风险双人/合规/业务）+灰度指标动态门禁（自动暂停/回滚）。证据：变更单、审批、CI 结果、灰度分析、flag 审计、错误预算与回滚记录。

## 8. 运行与复盘：生产是质量最终裁判

【事实】可观测性以 traces/metrics/logs 为基础，OpenTelemetry 已是厂商中立事实标准（90+ 厂商支持）（[OpenTelemetry](https://opentelemetry.io/docs/)）；SRE 以 SLO、事件管理、无责复盘与行动项跟踪运行可靠性（[SRE Book](https://sre.google/sre-book/managing-incidents/)）。AIOps 进入可用与可评估阶段：AIOpsLab（MLSys'25）提供 AI 运维 agent 基准与评估平台（[AIOpsLab](https://microsoft.github.io/AIOpsLab/)）；HolmesGPT（CNCF Sandbox）以 ReAct 调查告警，实践者称 runbook 比模型重要（[HolmesGPT](https://www.cncf.io/blog/2026/01/07/holmesgpt-agentic-troubleshooting-built-for-the-cloud-native-era/)）；Gemini Cloud Assist 提供 AI 事件辅助（[Gemini Cloud Assist](https://cloud.google.com/blog/products/devops-sre/gemini-cloud-assist-integrated-with-personalized-service-health)）。风险同源：Tenable 披露 Gemini Cloud Assist 存在“日志到提示注入”漏洞（已修复），说明 AI 运维助手本身是攻击面（[Tenable](https://www.tenable.com/blog/the-trifecta-how-three-new-gemini-vulnerabilities-in-cloud-assist-search-model-and-browsing)）。
【事实】复盘与飞轮：Anthropic 将历史事故与回退转成 eval 集，每日运行并按 prompt/工具/模型变更重评分，事故复盘追问“哪一层本应拦住”（[Anthropic](https://claude.dev/blog/solving-code-review-at-anthropic/)）；Meta RADAR 持续监控漏斗与阈值并调参（[RADAR](https://dl.acm.org/doi/10.1145/3832783.3834493)）；腾讯门禁强调线上问题回流到用例库与判据（[腾讯门禁](https://developer.aliyun.com/article/1788287)）；信通院《驾驭工程》以“运行—评估—优化—再运行”闭环与全链路审计为治理能力：L1 工具接入（能力清单、调用日志、人工确认、高风险默认关闭），L2 运行底座（会话、上下文、重试、状态存储），再向 L3 治理闭环、L4 协同自治、L5 规模生产递进（[驾驭工程](https://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020260928603514637493.pdf)）。

【判断】运行阶段应强制两条回流：①生产信号→测试/eval/门禁（事故与逃逸缺陷必须生成回归与 eval 用例，复发率进入考核）；②AI 助手→安全评估（提示注入、权限最小化、沙箱、审计、人工兜底）。复盘行动项须有 owner、期限与验收，否则飞轮空转。

## 9. 总表：阶段—关键活动—入口/出口准则—质量门禁—证据链—度量—AI 增强点

| 阶段 | 关键活动 | 入口/出口准则 | 质量门禁 | 证据链 | 度量 | AI 增强点 |
|---|---|---|---|---|---|---|
| 需求 | 澄清/AC/风险/追溯/变更 | 入:业务合规；出:DoR、AC 可测、风险标签、需求 ID | AI 评审+负责人确认；高风险签核 | 工单/AC/评审/RTM/变更单 | AC 覆盖、返工、缺陷逃逸、评审时长 | 工单评审、歧义检测、AC/场景草案、多智能体验证 |
| 设计 | 架构评审/威胁建模/ADR/NFR/可测试性 | 入:需求基线；出:NFR 可测、威胁有处置、ADR | 架构评审、威胁建模、SLO/性能预算 | 设计文档/ADR/威胁模型/NFR 计划 | 设计返工、威胁闭环、NFR 通过、评审周期 | 威胁/场景草案、影响分析、ADR 初稿 |
| 开发 | AI coding 与评审/trunk-based/小批量/SAST-SCA-密钥-许可证/溯源 | 入:需求设计就绪；出:评审通过、流水线绿、来源可溯 | AI+人评审、扫描、签名与 provenance、风险分级、merge queue | PR/评审/CI/扫描/SBOM/来源证明/AI 会话 | 评审时延、PR 大小、revert、告警修复、AI 占比 | 评审修复、风险打分、测试生成、变更说明 |
| 测试 | 分层自动化/契约/TIA/flaky/数据环境/压测/混沌/安全/UAT | 入:可测构建；出:风险覆盖、性能安全韧性通过、UAT 签核 | 关键路径覆盖与变异、契约、TIA+全量、压测混沌安全、UAT | 测试/覆盖/契约/压测混沌安全/UAT 记录 | 逃逸率、flaky、周期、TIA 漏检、重开 | 用例与数据生成、TIA、失败归因、flaky 预测 |
| 发布 | 发布列车/渐进交付/flags/门禁/错误预算/审批/回滚 | 入:测试合规就绪、预算足；出:灰度达标或回滚 | 自动检查、SLO/预算、分级签核、合规、flag 审计 | 变更审批/发布/灰度/flag/回滚 | 部署频率、前置时间、失败率、恢复、返工、回滚 | 变更风险评分、灰度异常检测、风险摘要、暂停建议 |
| 运行 | 可观测/SLO/AIOps/事件管理 | 入:生产部署；出:SLO 达成、事故闭环 | SLO/预算告警、自动回滚、事件分级、复盘 | 遥测/告警/事件/复盘/审计日志 | SLO、MTTD/MTTR、事故影响、复发 | 告警降噪、根因候选、修复建议（防注入） |
| 复盘 | 事故/逃逸→根因→eval/规则/测试→门禁 | 入:事故/回退/逃逸；出:根因、行动项、eval 与门禁更新 | 复盘评审、行动项跟踪、eval 回归 | 复盘报告/eval 集/规则测试变更/门禁配置 | 行动项关闭、复发、eval 通过、门禁更新 | eval 自动生成与每日回归、根因挖掘 |

## 10. 端到端追溯、DevSecOps 与落地建议

**追溯与证据链**：以需求 ID 贯穿“需求→设计/ADR→提交→测试/eval→发布→运行→事故/复盘”，每段产出机器可读证据。标准映射：需求与测试→ISO 29148、ISO 29119（[ISO 29148](https://www.iso.org/standard/72089.html)、[ISO 29119](https://www.iso.org/standard/81291.html)）；安全开发→NIST SSDF、800-204D（[SSDF](https://csrc.nist.gov/pubs/sp/800/218/final)、[800-204D](https://csrc.nist.gov/pubs/sp/800/204/d/final)）；构建来源→SLSA、in-toto、Sigstore（[SLSA](https://slsa.dev/spec/v1.2/)、[in-toto](https://in-toto.io/)）；AI/ML 组件→CycloneDX ML-BOM（[CycloneDX](https://ecma-international.org/publications-and-standards/standards/ecma-424/)）；AI 日志与技术文档→EU AI Act Art 12/Annex IV（[EU AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj)）；金融 ICT 变更/测试/事件→EU DORA（[EU DORA](https://eur-lex.europa.eu/eli/reg/2022/2554/oj)）；模型治理→SR 26-2（[SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm)）；金融大模型评测→T/BFIA 056-2025 与 3+12+X（[T/BFIA 056-2025](https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html)、[3+12+X](https://m.mpaypass.com.cn/news/202512/01095534.html)）；智能体执行与审计→信通院 L1-L5（[驾驭工程](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)）。**缺口**：尚无单一标准贯通“人批任务→agent→代码→测试→部署”；SLSA Source 覆盖源码与评审，in-toto 可承载测试/扫描证言，模型与 agent 行为记录仍需自建证据账本（[SE Factory](https://arxiv.org/html/2611.21623)）。

**DevSecOps/质量工程**：把安全活动嵌入流水线与平台（OWASP DSOMM/SAMM/ASVS、CI/CD Top 10、NIST 800-204D、SLSA），以策略即代码、签名与来源校验、SBOM、密钥/依赖扫描作硬门禁（[OWASP](https://owaspsamm.org/)、[OWASP CI/CD](https://owasp.org/projects/top-10-cicd-security-risks)、[800-204D](https://csrc.nist.gov/pubs/sp/800/204/d/final)、[SLSA](https://slsa.dev/spec/v1.2/)）；国内以信通院 AI+软件/AIDevOps、T/CCSA 388.13—2026 与《驾驭工程》模型推进评估（[CAICT AI+软件](http://mp.weixin.qq.com/s?__biz=Mzk0MDUzOTcxNg==&mid=2247499184&idx=2&sn=6a1cc71c3c6f75c5849493e2453a9ab3)、[T/CCSA 388.13](https://www.ttbz.org.cn/standardDetail/659d2c9138034b4aa0093d24645d9c72.html)、[驾驭工程](https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm)）；组织上设质量门禁 owner、平台团队与 AI champion（详见 task-6），以 DORA 七项 AI 能力为底座（[DORA AI Capabilities](https://dora.dev/ai/capabilities-model/report/)）。

**落地建议（判断）**：**0-90 天**——建 DORA 五项+逃逸/flaky/评审时延基线；定风险分级与 DoR/DoD；选 1-2 个团队试点 AI 评审（保留回退）；建“需求 ID—commit—测试—发布—事故”证据账本；近 12 个月事故转 eval。**3-12 个月**——扩至 TIA、契约测试、flaky、压测与混沌常态化；错误预算驱动门禁与自动回滚；AI 测试与 review 以 revert/incident/人时为护栏；按 L1→L2→L3 推进 agent，再评估 L4；AIOps 先辅助后自治并评估提示注入。**治理要点**——同行评审满足职责分离、CAB 转向战略与高风险业务审批；高风险双人/合规签字、agent 不代签、批准按 commit 生效；模型变更走 SR 26-2；AI 系统按 T/BFIA 056-2025 等独立评测并留痕。

**证据说明与局限**：①Meta/Anthropic 为观察或自报；②DORA 为相关性研究；③2026 年中国新标准/报告发布不久，缺大样本验证；④部分细节来自官方 PDF/页面搜索摘要或转载（如 CAICT 报告、华为实践），未逐页核对；⑤行业深潜、标准清单、组织度量见 task-1/4/6。

## 参考文献

**标准与监管**
1. ISO/IEC/IEEE 29148:2018，Requirements engineering — https://www.iso.org/standard/72089.html
2. ISO/IEC 25010:2023，Product quality model — https://www.iso.org/standard/78176.html
3. ISO/IEC/IEEE 29119-1:2022，Software testing — https://www.iso.org/standard/81291.html
4. ISO/IEC 42001:2023，AI management system — https://www.iso.org/standard/81230.html；NIST AI RMF — https://www.nist.gov/itl/ai-risk-management-framework
5. EU AI Act（Regulation (EU) 2024/1689）— https://eur-lex.europa.eu/eli/reg/2024/1689/oj
6. EU DORA（Regulation (EU) 2022/2554）— https://eur-lex.europa.eu/eli/reg/2022/2554/oj
7. Federal Reserve SR 26-2（2026-04-17，取代 SR 11-7/SR 21-8）— https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
8. NIST SP 800-218 SSDF — https://csrc.nist.gov/pubs/sp/800/218/final
9. NIST SP 800-204D（DevSecOps CI/CD 供应链安全）— https://csrc.nist.gov/pubs/sp/800/204/d/final
10. SLSA v1.2 — https://slsa.dev/spec/v1.2/；Source requirements — https://slsa.dev/spec/v1.2/source-requirements
11. in-toto — https://in-toto.io/；Sigstore — https://www.sigstore.dev/
12. CycloneDX / ECMA-424（2nd ed., 2025-12）— https://ecma-international.org/publications-and-standards/standards/ecma-424/
13. T/BFIA 056-2025《大语言模型金融应用评测规范》— https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html
14. “3+12+X”金融大模型评测体系（《金融业大模型应用指南》，2025-11）— https://m.mpaypass.com.cn/news/202512/01095534.html
15. 中国信通院《驾驭工程：赋能智能原生软件工程研究报告（2026年）》（2026-09-28）— https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm；PDF — https://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020260928603514637493.pdf；标准评估与 30+ 单位 — http://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247500785&idx=2&sn=d88ba2c561064a5f6e1112ecbe91a6f1
16. IEEE 3398-2026（生成式预训练 Transformer 赋能软件工程生命周期推荐实践）— https://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247502787&idx=2&sn=5de62ca3d44ceae10c7dc094de6d4e2a
17. T/CCSA 388.13—2026《研发运营一体化（DevOps）能力成熟度模型 第13部分：平台工程能力要求》— https://www.ttbz.org.cn/standardDetail/659d2c9138034b4aa0093d24645d9c72.html；信通院 AIDevOps 标准 — http://mp.weixin.qq.com/s?__biz=Mzk0NDYwMzY1NA==&mid=2247558165&idx=2&sn=d41f897e71746afe641922c2bb431c60
18. 信通院 AI+软件系列标准与评估（2026）— http://mp.weixin.qq.com/s?__biz=Mzk0MDUzOTcxNg==&mid=2247499184&idx=2&sn=6a1cc71c3c6f75c5849493e2453a9ab3

**安全、工程与测试实践**
19. OWASP SAMM — https://owaspsamm.org/；ASVS — https://owasp.org/www-project-application-security-verification-standard/；DSOMM — https://dsomm.owasp.org/
20. OWASP Top 10 CI/CD Security Risks — https://owasp.org/projects/top-10-cicd-security-risks
21. Microsoft Learn（STRIDE 威胁建模）— https://learn.microsoft.com/en-us/training/modules/design-solutions-secure-applications/4-evaluate-application-threats-threat-modeling；OWASP Threat Dragon — https://www.threatdragon.com/docs/home/about.html
22. Architecture Decision Records — https://adr.github.io/
23. Google Engineering Practices — https://google.github.io/eng-practices/
24. Software Engineering at Google（ch10 Documentation；ch13 Test Doubles）— https://abseil.io/resources/swe-book/html/ch10.html；https://abseil.io/resources/swe-book/html/ch13.html
25. Google Testing Blog，Test Sizes；Just Say No to More End-to-End Tests — https://testing.googleblog.com/2010/12/test-sizes.html；https://testing.googleblog.com/2015/04/just-say-no-to-more-end-to-end-tests.html
26. Google SRE Book — Release Engineering https://sre.google/sre-book/release-engineering/；Managing Incidents https://sre.google/sre-book/managing-incidents/；Postmortem Culture https://sre.google/sre-book/postmortem-culture/；SLO https://sre.google/sre-book/service-level-objectives/；Embracing Risk https://sre.google/sre-book/embracing-risk/
27. Google SRE Workbook — Canarying Releases https://sre.google/workbook/canarying-releases/；Error Budget Policy https://sre.google/workbook/error-budget-policy/
28. DORA，2025 State of AI-assisted Software Development — https://dora.dev/research/2025/dora-report/；Balancing AI tensions — https://dora.dev/insights/balancing-ai-tensions/；AI Capabilities Model — https://dora.dev/ai/capabilities-model/report/；Survey Questions — https://dora.dev/ai/capabilities-model/questions/
29. DORA，2024 State of DevOps Report — https://services.google.com/fh/files/misc/2024_final_dora_report.pdf；DORA ROI of AI-assisted Software Development 2026 — https://services.google.com/fh/files/misc/dora-roi-of-ai-assisted-software-development-2026.pdf
30. DORA software delivery performance metrics — https://dora.dev/guides/dora-metrics/
31. DORA，Streamlining change approval（2019 State of DevOps 研究）— https://dora.dev/capabilities/streamlining-change-approval/
32. DORA，Trunk-based development / Working in small batches — https://dora.dev/capabilities/trunk-based-development/；https://dora.dev/capabilities/working-in-small-batches/
33. JPMorganChase & UCL，ARC-V（FSE 2026 Industry Papers）— https://conf.researchr.org/details/fse-2026/fse-2026-industry-papers/20/Industrial-Deployment-of-an-AI-Multi-Agent-System-for-Requirements-Driven-Code-Verifi；ACM — https://dl.acm.org/doi/10.1145/3803437.3805221
34. Meta，RADAR（FSE 2026）— https://dl.acm.org/doi/10.1145/3832783.3834493；全文 — https://ar5iv.labs.arxiv.org/html/2605.30208
35. Anthropic，How the Claude Code team does code review（2026-10-15）— https://claude.dev/blog/solving-code-review-at-anthropic/
36. Meta，TestGen-LLM（FSE 2024）— https://dl.acm.org/doi/10.1145/3663529.3663839；State of AI 2024 转述（73% 接受）— https://www.stateof.ai/2024-explore/agents
37. Meta，Predictive Test Selection（ICSE-SEIP 2019）— https://dl.acm.org/doi/10.1109/ICSE-SEIP.2019.00018；全文 — https://ar5iv.labs.arxiv.org/html/1810.05286
38. Google，Taming Google-scale continuous testing（ICSE-SEIP 2017）— https://ieeexplore.ieee.org/abstract/document/7965447
39. Google，Speculative Testing at Google with Transition Prediction（ICST 2025）— https://www.computer.org/csdl/proceedings-article/icst/2025/10988976/26S4E4J14Qg
40. Google，Presubmit Rescue（2024）— https://dl.acm.org/doi/10.1145/3643656.3643896；Predicting the Lifetime of Flaky Tests on Chrome（FTW 2024）— https://dl.acm.org/doi/10.1145/3643656.3643899
41. Pact，Contract testing — https://docs.pact.io/；WireMock，Service virtualization — https://wiremock.org/docs/solutions/service-virtualization/
42. Principles of Chaos Engineering — https://principlesofchaos.org/
43. OpenTelemetry Documentation — https://opentelemetry.io/docs/
44. AIOpsLab（Microsoft Research，MLSys'25）— https://microsoft.github.io/AIOpsLab/
45. CNCF，HolmesGPT — https://www.cncf.io/blog/2026/01/07/holmesgpt-agentic-troubleshooting-built-for-the-cloud-native-era/
46. Google Cloud，Gemini Cloud Assist × Personalized Service Health（2025-05）— https://cloud.google.com/blog/products/devops-sre/gemini-cloud-assist-integrated-with-personalized-service-health；Tenable，Gemini Trifecta（2025-09）— https://www.tenable.com/blog/the-trifecta-how-three-new-gemini-vulnerabilities-in-cloud-assist-search-model-and-browsing
47. ArgRE（IEEE，2026）— https://ieeexplore.ieee.org/abstract/document/11610972；Adversarial Review（ICML 2026）— https://arxiv.org/html/2608.18167v1；Google Jules critic — https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/
48. LLM ambiguity detection（Cambridge，2026）— https://www.cambridge.org/core/journals/proceedings-of-the-design-society/article/contextaware-large-language-models-for-ambiguity-detection-in-requirements/E3685BED3A8F7EC801E42CA699D392A7；中文需求缺陷检测综述 — https://crad.ict.ac.cn/cn/article/doi/10.7544/issn1000-1239.202660595
49. Google AutoCommenter（AIware/FSE 2024）— https://ar5iv.labs.arxiv.org/html/2405.13565；Microsoft AI-powered code review — https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/
50. GitHub security features — https://docs.github.com/en/code-security/getting-started/github-security-features；Copilot public code matching — https://docs.github.com/en/enterprise-cloud@latest/copilot/how-tos/copilot-in-your-ide/copilot-for-common-tasks/find-matching-code；Merge queue — https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue
51. SAFe，Team and Technical Agility（ART）— https://framework.scaledagile.com/team-and-technical-agility-discipline；Martin Fowler，Feature Toggles — https://martinfowler.com/articles/feature-toggles.html；Flagger — https://flagger.app/；Argo Rollouts — https://argo-rollouts.readthedocs.io/en/stable/
52. ISTQB Glossary，Acceptance testing — https://glossary.istqb.org/
53. 腾讯“质量门禁是机制不是流程”（公开整理）— https://developer.aliyun.com/article/1788287；腾讯 Harness Engineering（公开技术文档整理）— https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md
54. 华为 AI 软件工程实践 — https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk；华为 AI Coding 实践与挑战（清华软件论坛，2026-06）— https://www.thss.tsinghua.edu.cn/info/1023/2694.htm
55. 腾讯 WeTest QAgent — https://cloud.tencent.com.cn/developer/article/2582805；WeTest AI-Native — https://kr.wetest.net/blog/embraces-ai-native-1129.html
56. 蚂蚁全链路压测（QCon 上海 2025）— https://qcon.infoq.cn/2025/shanghai/speaker/9815；SOFAStack Loadcenter — https://antdigital.com/docs/11/313940
57. 字节跳动，TestGPT-Server（FSE 2025）— https://dl.acm.org/doi/10.1145/3696630.3728545
58. 阿里云多 Agent 研发小组（公开手册）— https://github.com/aliyun/ai-agent-handbook/blob/b9fdb50f283f7c499111bd191a2de4a45baea478/06-case-study/%E7%AC%AC%2025%20%E7%AB%A0%E3%80%80%E7%A0%94%E5%8F%91%E6%95%88%E8%83%BD/%E7%BB%84%E7%BB%87%E5%8D%8F%E4%BD%9C%EF%BC%9A%E5%A4%9A%20Agent%20%E7%BB%84%E6%88%90%E7%A0%94%E5%8F%91%E5%B0%8F%E9%98%9F%EF%BC%8C%E6%8F%90%E5%8D%87%E4%BA%A4%E4%BB%98%E6%95%88%E7%8E%87.md；字节 AgentKit（AICon 北京 2026）— https://aicon.infoq.cn/202612/beijing/presentation/7416
59. The Software Engineering Factory（2026，预印本）— https://arxiv.org/html/2611.21623；human-as-author（预印本）— https://ar5iv.labs.arxiv.org/html/2605.17675

> 说明：本报告仅写 `research/05-e2e-process.md`。URL 为检索时核验的官方/原始来源；标注“转述/整理”者为二手材料，未作为关键结论的唯一依据。
