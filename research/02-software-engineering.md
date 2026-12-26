# AI 时代端到端质量看护体系调研（二）：软件工程与研发效能领域

> 调研日期：2026-12-25。方法：优先论文、官方博客/报告与权威调查；区分“公开事实”与“作者判断”；未直接抓取原文、仅见搜索摘要或转载者已标注。

## 一、摘要：六条关键发现

1. **看护对象从“代码”扩展为“代码—过程—工具”三层。** 华为将其概括为“创造性中的确定性”与“过程中的可验证性”[19]；信通院“驾驭工程”把范式定义为从“人指挥机器”到“机器在边界内自主执行”[32]。
2. **供给超过评审能力，头部公司以“风险分级”而非“全部 AI 评审”应对。** Meta 人均落地 diff 的显著代码行同比 +105.9%、人均月 diff +51%，80%+ 增量来自 agentic AI，24 小时内获评审比例下降[1]。RADAR 已评审 53.5 万+ diff、合入 33.1 万+；其回滚率约为非 RADAR 的 1/3、生产事故率约 1/50（观察性结果）[1]。
3. **评审走向“对抗式 critic + 确定性兜底”。** Jules 的 critic 对每次生成做对抗审查（首版 one-shot、只标不改）[4]；CriticGPT 审查代码时约 60% 优于无模型基线[33]；GitHub Copilot code review 累计 6,000 万次，71% 给出可操作反馈、29% 沉默[10]。
4. **AI 测试生成的成败在“过滤器”。** Meta TestGen-LLM 75% 可编译、57% 稳定通过、仅 25% 提升覆盖率[2]；蚂蚁用两个 skill 与三重证据防线把预发接口自测压缩 4–8 倍[25]。
5. **信任与稳定性仍是硬约束。** DORA 2025：90% 用 AI、80%+ 自报提效、59% 称质量提升，但 30% 几乎不信任 AI 代码，不稳定性上升[17]；WQR 2025-26：近 90% 组织在 QE 中探索 GenAI，仅 15% 规模化[18]。Veracode 称 45% 的 AI 代码含安全缺陷[37]；AIDev 的 45.6 万 PR 显示 agent 更快但更少被接受[35]。
6. **国内进入“平台 + 门禁 + 评测”阶段。** 腾讯 50% 新增代码由 AI 辅助、评审 AI 参与度 94%、28% 缺陷由 AI 发现并被采纳、有效问题检出 +44%[21]；阿里云 15-Agent 在 19 道基准题中约 10 道追平专家、5 道接近，仍暴露 Skill 回归等四类问题[31]。

## 二、范式变化：AI for Quality 与 Quality for AI

两条主线：**AI for Quality**（评审、测试生成、模糊/变异测试、代码审计、故障定位）与 **Quality for AI**（AI 产出可信，且 AI 工具可评测、可约束、可追责）。二者共用一个闭环：信号 → 风险分级 → 自动处置或人工路由 → 确定性验证 → 证据留存 → 反馈校准（阈值、规则、知识库、评测集）。

控制点前移并内嵌：华为把编码军规、缺陷库、优秀案例注入生成上下文，由 Code Check Subagent 结合 RAG 校验并智能修复，追求“生成即合规、全程可验证”[19]；信通院称产业正从“工具集成期”过渡到“流程自治期”[32]。作者判断：AI 不消灭阶段门，而是把它从人工逐项检查变为机器可执行、可审计的持续回路；DORA“AI 是放大器”说明收益取决于平台、数据、版本控制与小批量等既有能力[17]。

## 三、国际实践

**Meta：风险校准重做评审。** RADAR 是多级漏斗：按作者/来源分类（人工 diff、确定性 codemod、AI codemod、RACER runbook）→资格门与静态启发式→DRS（Diff Risk Score）→LLM 评审 ACR→确定性验证；ACR 自动放行需置信度≥8/10 且全部变更属安全类别，任何风险信号转人工[1]。DRS 阈值：人工 diff 默认 P5、非白名单 runbook P20、白名单 P50；runbook 需 60 天无生产事故、低回滚/拒绝率、每日 10–2,000 限额与 denylist（名称含“test”者排除自动合入）[1]。作者可随时改人工评审，机器人合入前有可配置延迟窗口[1]。论文承认数据为观察性、非随机，低风险筛选会放大安全效果，但“风险分层+可暂停/回退+逐步扩量”最具复制价值。测试侧，TestGen-LLM 以编译/通过/稳定性/覆盖率四道过滤器保证有效增量[2]；ACH 以变异引导生成测试，并以 LLM 检等价变异体（P 0.79/R 0.47）[3]。另据媒体披露的内部目标，Meta 核心产品团队 2026 年 55% 代码变更有智能体参与、80% 中高级工程师用 AI 工具（未获官方确认）[42]。

**Google：critic、TAP 与安全修补。** Jules 的 critic 在生成完成前对抗评审，可调用代码解释器、搜索验证输出；首版 one-shot、只标记不修复[4]。Speculative Testing 在 TAP 的 postsubmit 阶段以 Transition Prediction 调度推测性测试周期，优先更快发现新破坏，缓解 CI 时延与机器成本[5]。CodeMender 半年内向开源上游提交 72 个安全修复，并尝试主动重写消除整类漏洞[6]；Gemini Code Assist 在 GitHub 提供 PR 级摘要与缺陷提示[7]。据媒体，Google 内部新代码的 AI 生成占比已达 75%（2024-10 约 25%、2025 秋约 50%），口径为“AI 生成后由工程师审核”[8]。

**Amazon：把证明做成生产服务。** ARG 成立十年，生产服务每天处理数十亿次查询；Tiros 成为 Amazon Inspector 网络分析基础，Zelkova 支撑 IAM 策略分析；团队正把 Lean 与 LLM 结合以扩大可验证系统规模[9]。对安全与基础设施关键不变量，“证明”与“测试”互补，覆盖率不能替代证明。

**Microsoft/GitHub：规模化评审的信号治理。** Copilot code review 自 2025-04 至 2026-03 累计 6,000 万次（10 倍增长），占 GitHub 评审 1/5 以上，12,000+ 组织对每个 PR 自动启用；71% 评审给出可操作反馈、29% 沉默，平均 5.1 条评论；agentic 架构使正向反馈 +8.1%，更强推理模型以 16% 时延换 6% 正向反馈[10]。它以点赞/点踩与“问题是否在合入前解决”为生产信号，而非评论数[10]。微软 CEO 称内部 20%–30% 代码由 AI 生成[11]；微软研究院让 447 名工程师评审同一批代码，发现“AI 使用披露”不影响评价，资历标签却显著影响评价[12]（据摘要）。

**Uber/Netflix：模型与数据的右移。** Uber Michelangelo 承载 400+ 用例、月 2 万+ 训练任务、峰值每秒 1,500 万+ 实时预测；2025 上半年将安全机制内建进 ML 生命周期，平台强制默认检查，团队补充单测、离线评估、影子验证与细粒度监控[13]。Netflix ChAP 自动生成、执行并监控生产混沌实验[15]；Data Canary 用生产流量验证目录元数据转换，10 分钟内发现并阻断坏数据[14]。

**DORA 与 WQR。** DORA 2024：AI 采用每 +25%，稳定性 -7.2%、吞吐 -1.5%[16]；2025：90% 用 AI、80%+ 自报提效、59% 称质量提升、30% 几乎不信任，AI 与吞吐正相关但不稳定性上升；提出七项 AI 能力（清晰传达的 AI 立场、健康数据生态、AI 可访问的内部数据、强版本控制、小批量工作、以用户为中心、高质量内部平台）与七种团队画像[17]。WQR 2025-26（2,000 名高管）：近 90% 组织在 QE 中探索 GenAI、仅 15% 规模化，非采用者 4%→11%；障碍为数据隐私 67%、集成复杂度 64%、技能 50%；自动化近 50% 仍在规划、覆盖率约 1/3；测试数据生成 AI 使用率 95%[18]。

## 四、国内实践

**华为：可信软件工程嵌入生成。** 双难题：以工程化手段遏制随机性与幻觉的“创造性中的确定性”，以及打破黑盒、可追溯的“过程中的可验证性”[19]。做法是把编程规范资产（编码军规、缺陷库、修复经验库、优秀案例）注入生成前上下文，由代码检查 Subagent 检查上百条规则、智能修复并回归，保证“生成即合规”[19]。清华软件论坛披露：AI 生成代码的缺陷与安全漏洞显著增加、复杂遗留系统收益远低于预期；瓶颈在需求理解与软件规划；Agent 产出远快于人工审查，故以“智能分流”让审查者聚焦高风险片段，并以“遗言机制”在上下文耗尽前传递摘要，使相关任务准确率保持 80% 以上[20]。

**腾讯：数据最完整的国内样本。** 《2025 腾讯研发大数据报告》：90%+ 工程师用 CodeBuddy，50% 新增代码 AI 辅助生成，评审 AI 参与度 94%，28% 缺陷由 AI 发现并被采纳，有效问题检出 +44%，全年修复 540 万+ Bug/漏洞，平均解决时长 -8 小时[21]。WeTest 以 QAgent 为 AI 底座，提供 AI 自动化测试、AI 用例管理、AI 专家智能体、垂类精调模型与 AI 压测[22]；TestMate 把 Harness Engineering 当控制系统——前馈由知识、规则与质量策略（Guides）限界，反馈由单测、接口、静态检查与线上信号（Sensors）验证，区分目标式探索与规格化输入，并以 Token 成本、成功率、失败分布衡量健康[23]。

**其他国内实践。** 字节 TestGPT-Server 是已部署的微服务 API 全自动测试系统，以 LLM 解析接口与代码语义，结合定向请求生成与引导式随机模糊测试找 Bug[24]。蚂蚁把预发接口自测拆成两个 skill，针对幻觉与“假执行”设“落盘即凭证、关卡硬拦截、执行后审查”三重防线，把 8 节点链（云帆/DRM 配置变更与回滚、千里调用、antlogs 日志断言）脚本化，实现约 4–8 倍压缩，并拟引入独立对抗 Agent 实现“守门人与执行人分离”[25]；蚂蚁与浙大等的 FSE 2025 研究访谈 20 位安全从业者，剖析 SAST 评估基准与工业需求的错位[26]；蚂蚁数科 SmartCogent 以多专家模型 + RAG 做合约审计，称检出率较通用模型提升 76%/57%、误报率降低 55%/68%[45]。微众银行面向 Text2SQL/Excel 问数构建评测体系：覆盖 RAG 准确性、忠实度、召回、采纳率、可执行性、性能与输出稳定性，把合规、信息安全、伦理、模型安全设为底线；以 M-A-2-Q 自动生成直述/曲述/模糊与正常/澄清/追问等不同复杂度的评测集[27]（据演示文稿预览）。小红书以三层分离落地 GUI Agent（意图理解规划→探索生成可泛化用例→轻量稳定执行），维护 1,000+ 页面、数万条边的路径图谱；2026 春节大促自动化用例覆盖率约 75%、AI 生成用例约占人工用例 92%、可执行覆盖率约 66%，沉淀后存量用例/路径约 95%、稳定性约 98%[23][28]。百度文心快码 3.5S 以多 Subagent 分别负责生成、审查、测试与安全并互相校验；安全智能体覆盖需求澄清、编码、单测、合规、部署[29]。阿里云通义灵码在用友实现 37% 生成占比、30% 采纳率、评审覆盖率 +30%，在蔚来 AI 生成代码占比超 30%（“天探”最高 70%+）[30]；2026 年推出 Agentic Testing Service 与 15-Agent 研发小组：Leader 调度 15 个角色，交付含测试报告、审查证据与完整 trace，要求实现与验证由不同 Agent 承担，无法收敛触发 Human Gate；19 道基准中约 10 道追平专家、5 道接近，周期从约 1 个月缩到 1 周内，但暴露 Skill 回归等四类问题[31]。

**信通院：为驾驭工程立标准。** 2026-09 报告提出连接、编排、循环、效能、安全、评估优化六项能力，构建 L1–L5 成熟度与基础/执行/保障/进化四层框架，以“运行—评估—优化—再运行”闭环衡量水位；联合腾讯、阿里、华为、天翼云、三大运营商数科、工行、农行、邮储、复旦、同济、浙大等 30+ 单位编制标准并启动首批评估[32]（报告页 412，依据目录、PDF 摘要与转载）。

## 五、端到端闭环

**需求验证**仍最薄弱、公开量化最少。已有做法：把 PRD、系分、测分与代码交给 Agent 生成用例（蚂蚁[25]）；安全设计前置需求澄清（百度[29]）；从历史合入反推 SPEC（华为[20]）。阿里云 15-Agent 自评承认基准是“从专家代码反推需求”，比真实需求干净得多[31]——需求侧歧义与遗漏仍难自动补齐。作者判断：需求阶段应产出可验证验收标准、风险分级与“需求—测试—证据”追踪，而非只产出文档。

**AI code review：单遍与对抗式分层。** 单遍胜在时延成本，易漏边界条件与“看似合理”的假设；对抗式 critic 提升召回但增加时延与误报，需确定性检查兜底。Jules 首版 one-shot[4]、CriticGPT 60% 偏好[33]、Refute-or-Promote 以跨模型家族验证在高难 SWE-bench 子集产出 5 个已验证修复[34]是三层证据。落地应分层：低风险、模式化变更走自动评审 + 确定性验证；中高风险走 AI 初审 + 人类/独立 critic；自动放行必须可回滚可暂停（RADAR）[1]。“沉默是更好的信号”：GitHub 29% 不出评论以免噪声[10]。腾讯 94% 参与、28% 采纳说明规模化可行，但“采纳且被解决”才关键[21]。

**AI 测试生成：先证明再放行。** 有效模式一致：生成→多层过滤器/证据校验→只留可证明有效产出→回写知识。Meta 四层过滤[2]；蚂蚁用日志断言拦住“返回值对但走降级分支”的假通过，强调“落盘即凭证”[25]；TestMate 区分确定性规则与 LLM 语义断言并保留失败证据[23]。GUI 测试靠“业务地图/知识库 + 受限探索”：小红书路径图谱、58 同城 Plan+ReAct（稳定性约 85%）优于纯 ReAct[23]。

**TIA/精准测试：走向统一风险服务。** Google TAP 以 Transition Prediction 优先调度最可能发现新破坏的推测测试[5]；Meta DRS 支撑约 20 项风险感知功能（含 cherry-pick 风险、重构优先级、高风险 diff 的评审者推荐）[1]。作者判断：TIA 将与评审路由、发布门禁共用风险评分，统一优化“跑哪些测试、谁来看、卡不卡发布”。

**模糊/变异与安全。** TestGPT-Server 把引导式随机 fuzzing 与 LLM 语义结合[24]；ACH 用少量针对性变异体驱动测试，避免变异测试成本爆炸[3]；DARPA AIxCC（2025）夺冠系统与开源 CRS 证明自主“找洞—修洞”成形[40]；CodeMender 的 72 个上游修复是佐证[6]。但 Veracode 45% 漏洞率说明生成侧仍需专门安全门禁[37]。

**形式化与 AI 代码溯源。** ARG 的 Tiros/Zelkova 与 Lean+LLM 说明形式化正成为平台服务[9]，要点是选对不变量并与测试分层。溯源三类：来源分类（Meta 区分人工/确定性 codemod/AI codemod/RACER runbook 并差异限额）[1]；过程留痕（阿里云完整 trace 与审查证据[31]，蚂蚁以执行记录为唯一事实源[25]）；复用与版权控制（Copilot 公共代码匹配/过滤约 150 字符窗口与 code referencing；2026-04 起微软客户版权承诺不再以阻止公共代码匹配为保障前提）[41]。代码水印作用有限：Anthropic 称代码场景“一般较少水印”，编译产物、测试与 API 基本不受影响[44]。故溯源应靠“来源分类 + 变更证据 + 构建/制品来源”组合。

**人机协同与评审瓶颈。** 瓶颈本质是注意力稀缺。组合：风险分流（Meta、华为“智能分流”）、人在环最终控制（RADAR 作者可改人工、机器人延迟窗口）、独立验证（阿里云“实现与验证不同 Agent”、蚂蚁拟引入对抗 Agent）、人的角色从执行者变确认者（蚂蚁：人工只确认用例/策略、给真实入参、确认配置变更）[25]。VLHCC 2026 的 447 人实验提示 AI 披露被正常化后不造成偏差，资历标签会[12]；AIDev 中 agent PR 更少被接受[35]也说明信任要靠证据与体验建立。

## 六、度量：从产出计数到结果与验证

| 层次 | 指标 | 数据/示例 | 要点 |
|---|---|---|---|
| 交付结果 | 部署频率、前置时间、变更失败率、MTTR、稳定性 | DORA 2024/2025：AI 与吞吐正相关、不稳定性上升[16][17] | 按 AI 采用率分组纵向对比，不以个体效率替代组织结果 |
| 安全结果 | 回滚率、生产事故率、缺陷逃逸率 | RADAR 1/3、1/50[1]；腾讯年修复 540 万+[21] | 按严重度与 AI 参与归因；公开数据少，应自建基线 |
| 供给与采用 | AI 代码占比、评审 AI 参与度 | 微软 20–30%[11]；Google 75%（媒体）[8]；腾讯 50%/94%[21]；用友 37%/30%[30] | 口径差异大（采纳/生成/提交/过审），须标注定义 |
| 评审有效性 | 采纳率、有效问题检出、正向反馈 | RADAR 放行率 60.31%[1]；GitHub 71%/29%/5.1 条[10]；腾讯 28%/+44%[21] | 看“采纳且被解决”，设沉默率与误报率 |
| AI 工具自身 | 基准通过率 + 生产信号 | SWE-bench Pro 公开集最高 43.6%、商业子集最高 17.8%[36]；AIDev[35]；GitHub 持续实验[10] | 离线 eval + 线上影子/灰度 + 抽检三角验证 |
| 测试健康 | 覆盖率、flaky、变异得分 | TestGen-LLM 25% 增覆盖[2]；WQR 覆盖率约 1/3[18]；小红书稳定性 98%[23] | 覆盖率非目标，用有效断言 + 稳定性 + 变异杀伤 |

GitClear 对 2.11 亿行代码的分析称 2024 年重复代码块出现频率上升 8 倍[38]，这类供给侧技术债指标应与回滚率、逃逸缺陷同看，否则成本会在“提效”叙事中延迟暴露。

## 七、组织模式

**QE 平台化**：DORA 2025 显示 90% 组织使用内部平台、76% 有专职平台团队[17]；腾讯 WeTest QAgent[22]、阿里云 ATS[30]、华为 CodeArts[19] 都把测试做成平台服务与“质量产品”。**AI champion**：Block 于 2025-08 启动 AI Champions 项目，50 名开发者各投入 30% 时间做仓库级 AI 赋能[39]；其价值不是布道，而是逐个仓库解决上下文、工具与验证问题。**质量门禁 owner**：Meta 以 runbook owner、OrgRADARPolicyConfig 与 denylist 明确“谁能自动合入、阈值多少、何时暂停”[1]；GitHub 12,000+ 组织把 CCR 默认到每个 PR[10]；阿里云设 Human Gate[31]；华为以智能分流聚焦高风险[20]。作者判断：门禁 owner 应从“签字”转为“规则、阈值、评测集与事故复盘”的 owner，并与生成侧分离。**AI 工具自身的评测**：GitHub 的持续实验—正反馈/解决率—模型取舍[10]、Meta 的过滤器与 ACR 评估[1][2]、微众的指标—评测集—分析闭环[27]、蚂蚁的执行证据与拟议对抗评审[25]，都在把工具评测产品化；WQR 的“仅 15% 规模化、11% 非采用者”[18]提示上线前应先过 eval 与风险分级。

## 八、对比、启示与局限

| 实践 | 核心机制 | 关键公开数据 | 可借鉴/局限 |
|---|---|---|---|
| Meta RADAR | 来源分类 + DRS + ACR + 确定性验证；runbook 治理 | 53.5 万+ 评审、33.1 万+ 合入、2.5 万+/日；回滚率 1/3、PI 1/50 | 风险分层 + 可暂停；观察性、低风险选择偏差 |
| Google | Jules critic；TAP 推测测试；CodeMender | 72 个上游修复；TAP 优先发现新破坏 | 生成内 critic 与测试调度；首版 one-shot |
| Amazon ARG | Tiros/Zelkova/Lean+LLM | 日数十亿查询；支撑 Inspector 与 IAM | 关键不变量形式化；适用面窄 |
| Microsoft/GitHub | CCR 默认化；agentic review；生产信号 eval | 6,000 万次；71% 可操作/29% 沉默；1.2 万组织 | 信号治理 + 持续 eval；时延/成本取舍 |
| Uber/Netflix | 平台默认检查 + 影子/监控；ChAP；Data Canary | 1,500 万预测/秒峰值；<10 分钟阻断坏数据 | 右移自动判定；公开细节有限 |
| 腾讯 | 平台 + AI 评审 + 测试智能体 | 50% 新增代码 AI 辅助；评审 AI 94%；28% 缺陷 AI 发现；+44% 检出 | 全链路数据；自报口径、缺独立复核 |
| 华为 | 规范资产注入 + Check Subagent + 智能分流 + 遗言机制 | 长程任务准确率 80%+ | 确定性/可验证性工程化；外部复现有限 |
| 蚂蚁 | 两 skill + 三重防线 + 日志断言；拟对抗 Agent | 4–8 倍压缩；8 节点证据链 | 证据链与脚本兜底；范围限于预发接口 |
| 小红书/百度/阿里云 | GUI Agent / 多 Subagent / 15-Agent 团队 | 小红书 75%/92%/66%、稳定性 98%；阿里 19 题约 10 追平、5 接近 | 分层 + 知识图谱 + 证据交付；样本小、自评 |
| 微众/信通院 | 智能体评测体系；驾驭工程 L1–L5 | 六能力/四层/30+ 单位 | 以评促建；标准文本与量化基线待公开 |

**启示。** ①先建“风险分级 + 确定性验证 + 可回退”的门禁骨架，再扩 AI 生成规模，阈值应可配置、可灰度、可暂停。②把“有效性证明”写进工具：过滤器、日志断言、独立验证 Agent、证据链，不能让生成者自证。③评审瓶颈靠“分流 + 沉默权 + 采纳率”治理，而非堆评论，以“问题是否在合入前解决”衡量。④度量分三层（采用—过程—结果），公开数据必须带口径，以回滚率、生产事故率、缺陷逃逸率、评审采纳率与 AI 工具 eval 为主，警惕 AI 代码占比等虚荣指标。⑤组织上平台化、设 champion、明确门禁 owner，并为 AI 工具建立“上线前 eval + 线上影子/灰度 + 抽检”闭环。

**局限。** 厂商与咨询自报占比较高；国内多为演讲、演示与案例材料，缺少第三方复现；信通院报告原文未能直接抓取，本文依据目录、PDF 摘要与转载解读；Google 75%、Meta 内部目标等媒体口径未经官方确认，已在文中标注。后续应以企业自建基线与对照实验补足。

## 参考文献

[1] Adams C. et al. *Automating Low-Risk Code Review at Meta: RADAR, Risk Calibration, and Review Efficiency*. arXiv:2605.30208, 2026. https://arxiv.org/abs/2605.30208 （ACM DOI: 10.1145/3832783.3834493）
[2] Alshahwan N. et al. *Automated Unit Test Improvement using Large Language Models at Meta*. FSE 2024. https://dl.acm.org/doi/10.1145/3663529.3663839
[3] *Mutation-Guided LLM-based Test Generation at Meta*. FSE 2025. https://dl.acm.org/doi/10.1145/3696630.3728544
[4] Korevec K., Hassen M., Zhang Y. *Meet Jules’ sharpest critic and most valuable ally*. Google Developers Blog, 2025-08-12. https://developers.googleblog.com/en/meet-jules-sharpest-critic-and-most-valuable-ally/
[5] *Speculative Testing at Google with Transition Prediction*. ICST 2025. https://research.google/pubs/speculative-testing-at-google-with-transition-prediction/
[6] Popa R. A., Flynn F. *Introducing CodeMender: an AI agent for code security*. Google DeepMind, 2025-10-06. https://deepmind.google/blog/introducing-codemender-an-ai-agent-for-code-security
[7] *A deep dive into code reviews with Gemini Code Assist in GitHub*. Google Cloud Blog, 2025-08-01. https://cloud.google.com/blog/products/ai-machine-learning/gemini-code-assist-and-github-ai-code-reviews
[8] 环球网. *谷歌：内部75%新代码由AI生成，工程师转型为审核员*. 2026-04-23（转引 Business Insider）. https://news.qq.com/rain/a/20260423A06DFT00
[9] *A decade of mathematical certainty: Reflections on the Automated Reasoning Group*. Amazon Science, 2026-08-11. https://www.amazon.science/blog/a-decade-of-mathematical-certainty-reflections-on-the-automated-reasoning-group
[10] Gopu R., Apirian D. *60 million Copilot code reviews and counting*. GitHub Blog, 2026-03-05. https://github.blog/ai-and-ml/github-copilot/60-million-copilot-code-reviews-and-counting/
[11] 界面新闻/央广网. *微软CEO称公司三成代码由AI编写*. 2025-05-01. https://tech.cnr.cn/techyw/kan/20250501/t20250501_527155406.shtml
[12] *Where AI Use Is Normalized, Author Seniority but Not AI Disclosure Biases Code Review*. Microsoft Research, VLHCC 2026. https://www.microsoft.com/en-us/research/wp-content/uploads/2026/09/vlhcc2026-seniority-ai.pdf
[13] Wang J., Wang S., Li J. *Raising the Bar on ML Model Deployment Safety*. Uber Engineering Blog, 2025-10-30. https://www.uber.com/blog/raising-the-bar-on-ml-model-deployment-safety/
[14] *The Data Canary: How Netflix Validates Catalog Metadata*. Netflix Tech Blog, 2026-06-19. https://netflixtechblog.com/the-data-canary-how-netflix-validates-catalog-metadata-18b699d58e36
[15] *Automating chaos experiments in production*（ChAP）. arXiv:1905.04648. https://arxiv.org/abs/1905.04648 ；Netflix Chaos Monkey. https://github.com/Netflix/chaosmonkey
[16] DORA. *Accelerate State of DevOps Report 2024*. https://dora.dev/research/2024/dora-report/ ；报告 PDF: https://services.google.com/fh/files/misc/2024_final_dora_report.pdf
[17] DORA. *State of AI-assisted Software Development 2025*. https://dora.dev/research/2025/dora-report/ ；AI Capabilities Model. https://dora.dev/ai/capabilities-model/report/ ；Introducing DORA’s AI Capabilities Model. https://cloud.google.com/blog/products/ai-machine-learning/introducing-doras-inaugural-ai-capabilities-model
[18] OpenText/Capgemini/Sogeti. *World Quality Report 2025-26 (17th Edition)*. https://www.opentext.com/en/media/report/world-quality-report-17th-edition-2025-26-en.pdf ；新闻稿: https://www.opentext.com/about/press-releases/world-quality-report-2025-ai-adoption-surges-in-quality-engineering-but-enterprise-level-scaling-remains-elusive ；TDM 数据: https://www.sogeti.be/featured-articles/test-data-management-from-compliance-burden-to-strategic-enabler/
[19] InfoQ. *华为AI软件工程实践：30年专业经验沉淀打造企业级确定性的高质量软件*. 2026-03-26. https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk （转载: https://www.tmtpost.com/7929917.html）
[20] 清华大学软件学院. *华为2012实验室潘瑞琪做客清华软件论坛分享“华为AI Coding实践与挑战”*. 2026-06-23. https://www.thss.tsinghua.edu.cn/info/1023/2694.htm
[21] 新浪科技. *腾讯官宣AI成果：50%的新增代码由AI辅助生成*. 2025-10-24. https://finance.sina.com.cn/tech/it/2025-10-24/doc-infuyrfq6957124.shtml
[22] 腾讯云开发者社区. *打造全新QAgent WeTest AI业务新上线*. 2025-10-30. https://cloud.tencent.com.cn/developer/article/2582805 ；WeTest. *Official Upgrade! WeTest Embraces AI-Native*. 2025-06-27. https://kr.wetest.net/blog/embraces-ai-native-1129.html
[23] 沙丘智库. *测试智能体驱动质量工程范式革新，腾讯、小红书、58同城实践案例*. 2026-08-31. https://www.shaqiu.cn/article/58 ；张晔. *测试智能体驱动质量工程新范式*. InfoQ 2026. https://aicon.infoq.cn/2026/shanghai/speaker/10408
[24] Wang J. et al. *TestGPT-Server: Automatically Testing Microservices with Large Language Models at ByteDance*. FSE 2025 Industry. https://dl.acm.org/doi/10.1145/3696630.3728545
[25] 周海华（支付宝技术部）. *AI 写的代码，让 AI 来自测：预发接口测试的自动化与可信化*. 掘金, 2026-12-08. https://juejin.cn/post/7716590387712983074
[26] 蚂蚁集团. *持续探索安全可信，2025年收获46篇顶会顶刊论文成果*（含 FSE 2025 SAST 评估研究）. 2026-03-11. https://mp.weixin.qq.com/s?__biz=MzkxMDMwNjk1OA==&mid=2247502795&idx=1&sn=b3f30d529d229071ce2586c26aa172a7
[27] 符敬伟（微众银行）. *智能体智能化评测体现：Text2SQL和Excel问数的评测*. 2025-11. https://www.sgpjbg.com.cn/baogao/963806.html ；预览: https://www.renrendoc.com/paper/490608742.html
[28] 51Testing. *小红书GUI Agent落地实践，移动端测试的AI化演进*. 2026-08-19. https://www.51testing.com/mobile/view.php?itemid=7811089
[29] 文心快码. *“一人即团队”——一句话驱动智能体团队（3.5S Subagents）*. 2025-09-15. https://cloud.baidu.cn/article/3574090 ；百度. *BCS 2025｜陈洋：智能体在安全领域的应用实践*. 2025-06-06. https://comate.baidu.com/zh/news/news/19
[30] 阿里云. *用友接入通义灵码后，超37%代码由大模型生成*. 2025-08-13. http://mp.weixin.qq.com/s?__biz=MzA4NjI4MzM4MQ==&mid=2660253719&idx=1&sn=17c46a23f7919cccd1dbfdeafa591805 ；*蔚来汽车携手通义灵码入选2025 WAIC标杆案例*. https://developer.aliyun.com/article/1673829 ；Alibaba Cloud. *Agentic Testing Service 1.0*. https://help.aliyun.com/en/pts/intelligent-test-ast-1-0/product-overview/what-is-ats
[31] 马云雷. *15 个 Agent 组成研发小队：多智能体协作的端到端研发体系*. 阿里云开发者社区, 2026-11-12. https://developer.aliyun.com/article/1782806 ；评述: *阿里云把15个Agent编成一个研发小组：19道题里只有10道追平专家*. 腾讯云社区, 2026-11-11. https://cloud.tencent.com.cn/developer/article/2781669
[32] 中国信息通信研究院. *驾驭工程：赋能智能原生软件工程研究报告（2026年）*. 2026-09-28. https://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/t20260928_741306.htm ；PDF: https://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020260928603514637493.pdf ；标准评估: https://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247500785&idx=2&sn=d88ba2c561064a5f6e1112ecbe91a6f1 ；解读: https://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247502001&idx=2&sn=00e02881f78f63189cb584a5c20c51e7
[33] OpenAI. *Finding GPT-4’s mistakes with GPT-4*（CriticGPT）. 2024-06-27. https://openai.com/index/finding-gpt4s-mistakes-with-gpt-4/
[34] *Refute-or-Promote: Adversarial Stage-Gated Multi-Agent Review for High-Precision LLM-Assisted Defect Discovery*. arXiv:2604.19049, 2026. https://arxiv.org/abs/2604.19049
[35] Li H., Zhang H., Hassan A. E. *The Rise of AI Teammates in Software Engineering (SE) 3.0*（AIDev）. arXiv:2507.15003, 2025. https://arxiv.org/abs/2507.15003
[36] *SWE-Bench Pro*. arXiv:2509.16941, 2025. https://arxiv.org/abs/2509.16941
[37] Veracode. *2025 GenAI Code Security Report*. 2025-07-30. https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals
[38] GitClear. *2025 AI Copilot Code Quality Report*（Press 汇总，含 InfoWorld 报道）. https://www.gitclear.com/press_mentions
[39] Jones A. *Building an Agentic Engineering Org / Launch a Champions program*. 2026-02-06. https://angiejones.tech/tools-arent-enough-scaling-ai-adoption-for-engineering-teams/
[40] DARPA. *AI Cyber Challenge marks pivotal inflection point for cyber defense*. 2025-08-08. https://www.darpa.mil/news/2025/aixcc-results
[41] Microsoft Learn. *Contractual protections / Filtering out matching public code*. https://github.com/microsoftdocs/learn/blob/main/learn-pr/github/github-copilot-management-and-customizations/includes/3-github-copilot-contractual-protections-disabling-matching-public-code.md ；GitHub Copilot. https://github.com/features/copilot
[42] IT之家. *扎克伯格为Meta设立“硬指标”：最高80%工程师需在工作中使用AI*. 2026-03-27（转引 Business Insider）. https://www.163.com/dy/article/KP1U5GMU0511B8LM.html
[43] InfoQ. *Enhancing Reliability Using Service-Level Prioritized Load Shedding: Netflix at QCon SF 2025*. 2025-11-20. https://www.infoq.com/news/2025/11/netflix-prioritized-loadshedding/
[44] NAV. *Claude vannmerker teksten sin, men den sporer ikke deg*（Anthropic 关于代码水印的公开说明）. 2026-08-24. https://ki-utvikling.nav.no/nyheter/claude-tekstvannmerking
[45] 蚂蚁数科. *TC590优秀案例｜SmartCogent-AI驱动的智能合约开发平台*. 2026-03-20. http://mp.weixin.qq.com/s?__biz=MzkyNTI2Mzk1Mw==&mid=2247485823&idx=1&sn=d57e0b24be89cd263b19d7ef54745bbb
