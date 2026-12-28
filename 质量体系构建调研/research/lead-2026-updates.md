# 2026 年重要更新（Lead 补充，务必纳入最终报告）

## 1. 美国模型风险管理指引：SR 11-7 → SR 26-2
- 美联储 2026-04-17 发布 SR 26-2《Revised Guidance on Model Risk Management》，取代 SR 11-7（2011-04-04）和 SR 21-8（2021-04-09）。
- 适用性：对受美联储监管、总资产超过 300 亿美元的银行组织最相关。
- 新指引强调：基于风险的方法，按机构的模型风险画像、规模和复杂度裁剪；反映过去 15 年监管经验与行业反馈，以及建模实践的重大进展。
- 官方链接：https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm ；附件 PDF：https://www.federalreserve.gov/supervisionreg/srletters/SR2602a1.pdf
- OCC 同步 Bulletin 2026-13：https://www.occ.ustreas.gov/news-issuances/bulletins/2026/bulletin-2026-13.html
- 写作要求：最终报告应写“SR 11-7 及其 2026 年替代文件 SR 26-2”，不能把 SR 11-7 当作现行有效指引；可说明“框架延续、风险基础方法强化”。

## 2. 中国信通院《驾驭工程：赋能智能原生软件工程研究报告（2026年）》
- 发布：2026-09-28；报告页：https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm ；PDF：https://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020260928603514637493.pdf
- 核心概念：驾驭工程（Harness Engineering）是智能原生时代的软件工程核心管控框架与生态底座；通过约束规则、反馈闭环与治理体系，实现从“人指挥机器”到“机器在边界内自主执行”。
- 六大核心能力：连接（Connection）、编排（Orchestration）、循环（Loop）、效能（Efficiency）、安全（Safety）、评估优化（Evaluation & Optimization）。
- 四层技术框架：基础层、执行层、保障层、进化层。
- 能力成熟度：L1-L5 五个等级。
- 标准：《智能原生软件工程 驾驭工程能力成熟度模型》，联合腾讯、阿里、华为、天翼云、中国移动、联通数科、工商银行、农业银行、邮储银行、复旦大学、同济大学、浙江大学等 30+ 产学研单位编制；2026 年已开展首批/第二批评估。
- 报告数据（截至 2026 年 5 月）：软件相关企业 67.3% 在生产过程中应用 AI；31.2% 在核心研发过程嵌入智能体；AI 代码生成工具渗透率 54.4%、自动化测试 49.1%；AI 项目迭代时间中约 35% 消耗在接口调试、格式兼容与异常处理；国内商用/开源大模型超过 200 个。
- 国内平台举例：阿里 HiClaw、华为 AgentArts、腾讯 CodeBuddy/WorkBuddy；华为 AgentArts 长程任务完成率 80%、记忆召回 90%（据报告）。
- “循环能力”要点：多模式触发（定时、事件、目标驱动）；评估智能体判定启停，避免无限循环；隔离 Worktree、冲突检测、变更快照；加载 Skill/知识库/场景约束；探索、实现、验证、评估四类智能体分工，执行与评估物理隔离，独立评估智能体配专属规则库；时间/成本/迭代三类预算，阈值触发暂停告警；连续失败/无效重复自动熔断并通知人工。
- “效能能力”要点：上下文预算（强制输入、可选参考、按需检索、禁止输入四类边界）；按任务复杂度/风险等级做模型路由；成本治理涵盖模型调用、人工干预、工具执行、等待时延、故障返工、安全治理六类成本。
- 评估框架参考：CAICT《智能原生软件工程 驾驭工程能力成熟度模型》以 AI 原生端到端交付为核心；阿里云 STAROps 获“全域 4 级”（据公开报道）。
- 写作要求：这是 2026 年国内最重要的“端到端智能软件工程治理”框架之一，可作为报告“组织/成熟度/路线图”章节的主线，与 DORA、WQR、MLCommons、ISO 42001 对照。

## 3. DORA 2025 数据（已核实）
- 90% 技术从业者使用 AI；80%+ 自评提效；30% 对 AI 生成代码信任很少或没有。
- AI 采用与交付吞吐、产品表现正相关；与交付不稳定性上升相关。
- DORA 2024：每 +25% AI 采用，交付吞吐约 -1.5%、交付稳定性约 -7.2%。
- DORA 2026 ROI 报告：AI 是放大器；最大直接障碍是“verification tax”（验证税）；信任是基础能力；回报取决于组织系统成熟度。

## 4. 其他补充（写作时可用）
- 腾讯“门禁是机制不是流程”：审批可被说服、门禁不可绕过；门禁对象是状态转换；分层设闸；判据要有反证；快门禁/慢门禁；线上门禁闭环回流。
  - https://developer.aliyun.com/article/1788287
- 腾讯 Harness Engineering：两轨道 + 长期记忆；P0-P6 阶段；协议层/管线层/纪律层；TDD、根因先行、Verify 提供运行证据、Review 比对契约、独立 SubAgent 评分 ≥95。
  - https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md
- 字节/火山 AgentKit：Spec 驱动、多 Agent、权限/沙箱/Skills/MCP、质量门禁、观测评测；度量交付周期、一次通过率、人工介入率、缺陷；逐步提升自治等级。
  - https://aicon.infoq.cn/202612/beijing/presentation/7416
- 阿里云 15-Agent 研发小组：交付含测试报告、审查证据、阻塞信息、完整 trace；实现与验证由不同 Agent 承担；改一个 Skill 可能让另一条用例回归。
  - https://github.com/aliyun/ai-agent-handbook/blob/b9fdb50f283f7c499111bd191a2de4a45baea478/06-case-study/%E7%AC%AC%2025%20%E7%AB%A0%E3%80%80%E7%A0%94%E5%8F%91%E6%95%88%E8%83%BD/%E7%BB%84%E7%BB%87%E5%8D%8F%E4%BD%9C%EF%BC%9A%E5%A4%9A%20Agent%20%E7%BB%84%E6%88%90%E7%A0%94%E5%8F%91%E5%B0%8F%E9%98%9F%EF%BC%8C%E6%8F%90%E5%8D%87%E4%BA%A4%E4%BB%98%E6%95%88%E7%8E%87.md
- 汇丰科技 Agentic SDLC：代码数字孪生、TDD、业务约束 Harness、CodeGA；跨境汇款 API 40 个代码仓幂等性独立实现率 >90%；通用 Agent 生成测试可能漏业务顺序与边界。
  - https://www.shaqiu.cn/tracking/practice%3ashaqiu-zhiku%3aagentic-sdlc-dhfgnb-mruas93w
- 美团“AI 质量围栏”岗位：公司级研发质量门禁体系，覆盖架构、代码、测试、变更、发布；质量风险从事后发现向事前预防；门禁效果度量。
  - https://zhaopin.meituan.com/web/position/detail?highlightType=social&jobUnionId=4844561988
