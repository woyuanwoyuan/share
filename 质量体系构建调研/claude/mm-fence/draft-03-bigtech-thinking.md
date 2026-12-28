## 3. 国内外大厂的质量看护体系思路

本章回答委托的第一个问题：腾讯、字节、阿里、Google 等"质量看护体系"的思路各是什么。它不是机制碎片清单，而是按公司讲清"它怎么想、怎么搭、怎么量、凭什么说自己有效"，再用统一坐标做横向对照。本章综合 A1（国内）与 A2（国际）两条调研线，并按 `00-ppt-fact-audit.md` 的裁决逐条修正 PPT 口径；凡未核实者只作线索，不作为事实或设计依据。核心立场先讲清楚：**机制骨架可迁移，效果承诺不可迁移**。

### 3.1 读法：统一模板、证据分级与研究设计分档

大厂公开材料的证据强度差异极大：有的是同行评审论文加随机实验，有的是企业自报活动量，有的是招聘 JD 的第三方解读，还有的只是 PPT 转述；不先定读法，横向对比会退化成"谁的数字大谁更强"。本章统一用三件工具：九问模板、A–D 证据分级、研究设计分档。

**九问模板**（每家都按此九问填写，便于横向比较）：

| # | 模板问题 | 要看的要点 |
|---|---|---|
| 1 | 要解决的问题 | 评审容量、爆炸半径、生成/验证不分离，还是合规证据不足？问题决定体系形状 |
| 2 | 体系怎么搭 | 平台/流程/角色/工具如何组合；哪些是默认路径 |
| 3 | 门禁在哪、判据、谁批准 | 门禁设在哪个状态转换；判据可执行；批准人具名；例外有到期 |
| 4 | 验证怎么做、谁验证、是否分离 | 生成与验证是否独立上下文/角色/模型/系统；最终裁判是模型还是确定性系统 |
| 5 | 证据怎么留 | 需求→提交→评审→测试→发布→运行→复盘的证据可追溯、可导出、可复现 |
| 6 | 人在环怎么处理 | 什么风险必须人签；AI 批准是否算人；批准是否绑定 commit；不收敛 |
| 7 | 反馈怎么回流 | 事故/回退/逃逸缺陷/对账差异是否变成 eval、规则、门禁用例；有无 owner/复审 |
| 8 | 凭什么说有效 | 数据+研究设计+证据等级；结果指标还是采纳信号 |
| 9 | 成熟度与可核查性 | 已规模化/试点/产品发布/研究预览；证据 A–D；开放问题 |

**证据分级**：A＝监管/标准原文或同行评审论文；B＝公司官方博客、年报、技术报告、开源文档；C＝权威媒体、会议演讲、招聘信息；D＝搜索摘要、社区整理。招聘 JD 只证明"正在建设/要求"，不证明"已落地"；厂商自报数据未经独立审计，不可与其他厂商横比；相关性研究（DORA、GitClear、Veracode 等）不得写成因果。

**研究设计分档**（证据强度从高到低）：

| 档位 | 能回答 | 不能回答 |
|---|---|---|
| 随机对照（RCT） | 在实验条件下的因果效应 | 外推到其他组织/仓库 |
| 双重差分/准实验（DiD） | 机制前后差异 | 未观测混杂、选择偏差 |
| 前后对比 | 同期变化 | 同期模型/流程变化的影响 |
| 生产遥测/描述性 | 机制在运行 | 缺对照，不能判因果 |
| 厂商声明 | 产品叙事 | 独立效果 |

这套读法为什么必要：Meta RADAR 是 A 级论文，但观察性比较且有选择偏差；Google AutoCommenter 是本章大厂案例中唯一严格 RCT，结论却反直觉（AI 评审不省时间）；腾讯、华为、蚂蚁、信通院的核心机制多为二手转述或未找到原文；厂商效率数字都是自报。**本章写法：机制讲透，效果降级；"凭什么有效"必须同时写证据等级与研究设计。**

### 3.2 国内大厂

【归纳】国内大厂没有另起一套"AI 质量学"，而是把 AI 嵌入既有研发平台与门禁：腾讯 WeDev/CodeBuddy、华为 CodeArts、阿里云效、字节 AgentKit、美团研发平台；竞争点在"门禁工程化"与"平台统一"。平台集中度是许多做法的前提，后文 3.5 会单独拆开。

#### 3.2.1 腾讯

**一句话思路**：腾讯的强项不是某个 AI 工具，而是把"门禁"做成平台里的硬机制，并用"门禁本身可被反证"防止质量数字失真；AI 编码/评审已规模化【归纳】。

| # | 维度 | 腾讯的做法 |
|---|---|---|
| 1 | 问题 | AI 生成量上升、评审成瓶颈；质量数字可被"做出来"、门禁退化为仪表盘；超大规模靠人盯守不住【转述】 |
| 2 | 体系 | WeDev 打通研效工具链；CodeBuddy 编码/评审；WeTest 测试执行；Harness 以 Rule/Skill/SubAgent/Workflow/Scripts/MCP 组织 PM、需求、方案、闸门总控、开发、代码审查、测试验证等角色【B/C；腾讯云开发者社区，Harness 以 JK Launcher 为例，不等于腾讯内部生产系统】 |
| 3 | 门禁 | 设在提交/合入/发布/线上；判据为可执行脚本与阈值（静态扫描、单测、覆盖率、安全、SubAgent 评分）；批准为评审人/owner；Rule 是软约束，Scripts 才是硬门禁；门禁对象是状态转换【转述】 |
| 4 | 验证 | 代码审查与测试验证独立成两道关；独立 SubAgent 评分（PPT 称 P0–P6、独立 SubAgent 评分 ≥95，标【转述·PPT】未找到原文，不作事实/设计依据）；AI 评审是增强，人工承担最终责任；2025 年 AI 评审参与 94%【自报】 |
| 5 | 证据 | WeDev 日数据互通 8000 万+次；评审/CI/扫描记录；线上问题回流用例库与判据；跨阶段 trace 公开少【自报】 |
| 6 | 人在环 | 评审人/owner 签核；高风险人工；AI 不能自证；闸门总控在开发前把关可行性与风险【转述】 |
| 7 | 反馈 | 线上问题→用例库/判据→门禁规则；门禁规则本身用变异测试"体检"（社区实测 175 个变异漏 78 个、4 类真缺陷）【转述】 |
| 8 | 有效性 | 50% 新增代码 AI 辅助、90% 工程师用 CodeBuddy、评审 AI 参与 94%、28% 缺陷 AI 发现、有效检出 +44%；均【自报】，无独立审计；是活动量，不是缺陷逃逸率/变更失败率/回滚率 |
| 9 | 成熟度 | AI 编码/评审已规模化；Harness 7 角色、闸门总控、门禁反证属 2026 公开实践；证据 B/C；开放问题：SubAgent 评分校准与对抗、跨阶段 trace、门禁反证覆盖率 |

**可迁移点**：软 Rule vs 硬 Scripts（Scripts/CI 才是硬门禁）；门禁反证（删断言、断依赖、构造变异）；门禁对象是状态转换（越早越便宜，慢到被绕过等于不存在）。**纠偏**：PPT 的"门禁是机制不是流程"**不是腾讯官方**，出自阿里云社区作者对腾讯 10 个岗位 JD 的解读【转述】（https://developer.aliyun.com/article/1788287），不能作为官方体系引用。

#### 3.2.2 字节跳动 / 火山引擎

**一句话思路**：公开强项在"测试生成"与"Agent 平台化"：LLM 解析接口与代码语义，定向生成请求并用引导式 fuzzer 探测；AgentKit 把 Spec、权限、沙箱、门禁、观测做成平台能力。内部治理细节公开少【归纳】。

| # | 维度 | 字节/火山引擎的做法 |
|---|---|---|
| 1 | 问题 | 微服务 API 测试人工成本高；Agent 交付需 Spec 约束目标、边界、依赖与验收，否则多 Agent 自由协商会失控【转述】 |
| 2 | 体系 | TestGPT-Server（接口/代码分析→定向请求+引导式 fuzzer→LLM 响应分析+断言挖掘）；AgentKit（智能体开发与运行框架，源自内部实践，含任务规划、权限/沙箱/门禁/观测） |
| 3 | 门禁 | AgentKit 产品层有权限/沙箱/门禁/观测；内部 CI 门禁判据公开少；Spec 验收标准可作为门禁输入【转述】 |
| 4 | 验证 | 测试生成+执行+断言挖掘；LLM 响应分析识别崩溃；是否独立验证 Agent 公开不明 |
| 5 | 证据 | Spec、测试执行结果、Agent 观测/trace（平台能力）；内部证据链公开少 |
| 6 | 人在环 | AgentKit 权限/沙箱+人工确认；具体审批模型公开少 |
| 7 | 反馈 | 失败请求/断言回流公开少；fuzzer 反馈属运行期【假设】 |
| 8 | 有效性 | FSE 2025：14,366 个微服务 API，较现有测试请求提升 40.52%，发现 50 个崩溃缺陷、2 个功能缺陷，人工投入极小；部署在字节【事实，DOI:10.1145/3696630.3728545】 |
| 9 | 成熟度 | 测试生成已规模化部署（论文+产品）；AgentKit 2025-12 发布、源自内部实践；内部治理 B/C；开放问题：功能缺陷检出、误报、跨服务契约、内部门禁 |

**关键洞察**：TestGPT-Server 是本报告最硬的国内证据（A 级论文；ACM 全文 403，摘要经 OpenAlex/Semantic Scholar 双源核实），但"50 崩溃 vs 2 功能缺陷"说明 LLM 生成测试+fuzzer 对崩溃、协议、边界有效，对业务逻辑正确性弱。钱包核心风险是资金逻辑与不变量，不能把"AI 测试生成"当主力验证，必须补"业务不变量/对账/幂等"验证。论文未给出误报率与功能缺陷召回数据。

#### 3.2.3 阿里巴巴 / 阿里云 / 蚂蚁

**一句话思路**：阿里/蚂蚁把多智能体研发做成"角色分工+实现与验证分离+交付物即证据"；蚂蚁再用 HOP 的外部确定性核验兜住模型不确定性【归纳】。

| # | 维度 | 阿里/蚂蚁的做法 |
|---|---|---|
| 1 | 问题 | 编码提速后需求确认、协作、测试、Review 仍慢；模型可靠性 70–85%，金融要求 99%；生成与验证不分离，AI 会自证；交付缺证据【转述/自报】 |
| 2 | 体系 | 阿里云 15-Agent 研发小队（AgentCore 运行面+AgentLoop 优化面，Leader 调度 15 个 Worker）；云效质量门禁/通义灵码；蚂蚁 ATS、HOP、Finova、预发接口自测（2 skill+三重防线，【转述·PPT】未找到原文） |
| 3 | 门禁 | 预发"关卡硬拦截"；云效质量门禁（规约/单测/安全/覆盖率）；ATS 测试门禁；判据为测试通过、规约、安全、验收；批准为 owner+人工审查（执行后审查）【转述/归纳】 |
| 4 | 验证 | 实现与验证由不同 Agent 承担；HOP 以业务逻辑程序化表达+知识图谱+受控工具链+全流程核验做外部确定性验证；拟引入独立对抗 Agent（【转述·PPT】未核实）；预发自测用关键日志断言防"假通过" |
| 5 | 证据 | 交付除代码/PR 外，必须含测试报告、审查证据、进度、阻塞信息、完整运行轨迹（Trace/Session/Trajectory）；落盘即凭证；AgentLoop 把 Trace 转成 Dataset/Evaluation/Experiment |
| 6 | 人在环 | Human Gate（反复不收敛时请人判断）；执行后审查；高风险人工；具体审批模型公开少 |
| 7 | 反馈 | AgentLoop 离线实验（20 个专家 commit 建 Benchmark）+在线经验库（SOP、工具调用反模式）；Finova 评测集；HOP 核验反馈 |
| 8 | 有效性 | 15-Agent：19 道题约 10 道与专家近似等价、5 道接近专家；交付周期约 1 个月→1 周以内；两个场景样例上线（非全公司生产）。蚂蚁：简单任务可靠性 70–85%、金融 99% 及格线；预发自测 8 节点链 4–8 倍压缩（【转述·PPT】未核实）【自报】 |
| 9 | 成熟度 | 15-Agent 属试点/样例（2 场景、19 题，基准题缺第三方盲评）；HOP 已开源并在金融风控等场景初步应用；预发自测见 PPT；证据 B/C；开放问题：19 题统计显著性、独立对抗 Agent、HOP 在研发质量的应用、60 万行差分验真 |

**关键判断**："交付物即证据"最接近五要素；但 15-Agent 仅 2 场景、19 题，约 4 道明显不如专家，不能写"追平专家"。HOP 的"核验"可迁移为钱包的"资金不变量核验器"：实现 Agent 负责生成，独立核验器负责用确定性规则判决。**注意**：预发自测"2 skill+三重防线"仅见 PPT，不作设计依据。

#### 3.2.4 华为

**一句话思路**：华为把质量做成"可信软件工程"：组织经验固化成军规、缺陷库与精准测试，CodeArts 做门禁级检查，Committer/Reviewer 责任制兜底；AI 检视智能体是增量，不是替代【归纳】。

| # | 维度 | 华为的做法 |
|---|---|---|
| 1 | 问题 | 代码检视标准难统一、规范落地依赖个人经验；检视与修复割裂、闭环周期长；自定义规范接入难；长程任务瓶颈在需求理解与规划（【转述·PPT】） |
| 2 | 体系 | 可信软件工程；编码军规；缺陷库注入上下文；Code Check Subagent/码道检视修复智能体；精准测试；CodeArts；Committer 制度 |
| 3 | 门禁 | CodeArts 三级检查（IDE 级/MR 门禁级/版本级）；MR 门禁级增量、快速、分钟级；CodeArts Repo 合入门禁/保护分支/强制评审；军规作为可执行规则；精准测试按变更影响选用例；发布灰度【事实/转述】 |
| 4 | 验证 | Code Check Subagent/检视修复智能体做 AI 检视；是否独立于生成 Agent 公开不明；精准测试是确定性验证；Committer/Reviewer 人工复核 |
| 5 | 证据 | 缺陷库、检查报告、测试报告、CodeArts Repo 追溯（提交/评审/合并/构建/发布）；跨阶段 trace 公开少 |
| 6 | 人在环 | Committer/Reviewer 责任制；高风险变更人工；灰度人工决策 |
| 7 | 反馈 | 缺陷库注入上下文（历史缺陷回流到生成/检查）；精准测试用例库；事故复盘公开少 |
| 8 | 有效性 | 码道检视修复智能体：109 条检视意见召回 91.3%，303 条修复意见修复率 90.4%（厂商评测，CSDN 2026-09-28）；长程任务准确率 80%+（【转述·PPT】未找到公开原文）；无缺陷逃逸/回滚率公开数据【自报】 |
| 9 | 成熟度 | 军规/精准测试/Committer/CodeArts 长期落地（B）；AI 检视智能体 2026 年产品化（B/C）；证据 B/C；开放问题：Subagent 独立性、军规覆盖率、缺陷库更新机制、80%+ 口径 |

**关键判断**：规则+上下文+责任制（军规是可执行规则、缺陷库是组织记忆、Committer 是具名责任）；门禁级检查是 MR 级，增量、快速、分钟级，解决"门禁慢就被绕过"。CodeArts Repo 2020 年统一内部代码仓、2022 年支撑 20 万研发人员——是"平台前提"的典型。码道 91.3%/90.4% 是厂商评测，不是独立审计。

#### 3.2.5 美团

**一句话思路**：美团是"AI Coding 占比最高"的公开案例：AI 时代规范价值被放大，规范必须固化为 AI Rule；Pre-PR 让 AI 先过滤基础问题，人工 CR 转向业务语义；测试必须 Human-in-the-loop；Agent 评测闭环是反馈飞轮【归纳】。

| # | 维度 | 美团的做法 |
|---|---|---|
| 1 | 问题 | 90%+ 代码由 AI 生成，31 万行系统高速膨胀；AI 不自动收敛复杂度，风格差异放大腐化；CR 成瓶颈；AI 全自动生成用例路线失败（缺全局业务认知、漏高危、发散无用用例）【自报】 |
| 2 | 体系 | 规范→AI Rule/Skill；Pre-PR（提交前 AI 多轮自查）；高阶模型 Judge 低阶模型；跨厂商模型互审；Human-in-the-loop 测试 SOP（范围→风险分级→分组→生成→覆盖矩阵）；AIDE；Agent 评测白皮书/闭环 |
| 3 | 门禁 | Pre-PR 作为提交前门禁；规范即配置（全局/业务线/项目组多层规则）；平台校验权限/安全/运行状态；关键变更人工确认；AI CR 与人工 CR 分工 |
| 4 | 验证 | AI 审查规范/Bug/异常/一致性/性能；人工 CR 聚焦技术方案与业务逻辑；高阶模型 Judge、跨厂商模型互审；测试由人定范围/风险，AI 填步骤/矩阵；AIDE 平台校验权限/安全/运行状态 |
| 5 | 证据 | 开发记录/人工纠错审核后进入知识沉淀；Trace/Session/Trajectory→Pipeline/Dataset/Evaluation/Experiment；知识库评测双周报告/错题归因/贡献卡；Pre-PR 文档 |
| 6 | 人在环 | 关键决策节点人工确认；RD as QA（100% 需求研发兼测试）；人定测试范围与风险；人验收业务语义 |
| 7 | 反馈 | Agent 评测闭环；知识库问答可用率 59.3%→95.3%、覆盖率 66.1%→96.7%（半年，闪购商家知识库）；经验库沉淀 SOP/反模式；评测驱动本体优化【自报】 |
| 8 | 有效性 | 90%+ 代码 AI 生成、31 万行重构不停止交付、月均 16 需求；AI 发现 10 个隐藏性能隐患；知识库指标大幅提升；均【自报】，缺缺陷逃逸/回滚率 |
| 9 | 成熟度 | AI Coding 管理已规模化（90%+）；Pre-PR/模型互审/HITL 测试 SOP 已落地；Agent 评测体系产品化；证据 B；开放问题：Pre-PR 拦截率/误报率、跨厂商互审成本与合规、门禁强制性 |

**关键判断**："人人对齐→人机对齐"（顺序错了 Rule 就是一纸空文）；**全自动 AI 生成用例路线 A 失败**，改为"人定范围/风险，AI 填步骤/矩阵"——这是"AI 替代测试"的反证；**跨厂商模型互审**是独立验证的另一种实现，但成本/合规/数据出境是前提。

#### 3.2.6 国内金融机构（微众 / 工行 / 建行 / 招行）

| 维度 | 微众银行 | 招商银行 | 工商银行 | 建设银行/建信金科 |
|---|---|---|---|---|
| 1 问题 | 金融大模型/Text2SQL 输出不确定，需业务正确+合规底线 | 大模型是"概率应用"，不确定性高，需持续调试迭代 | 核心系统零停机、AI 规模化与安全同步 | 模型风险与 AI 研发工艺不规范 |
| 2 体系 | Text2SQL/ChatBI 评测：相关性、忠实度、召回、可执行性、性能、稳定性、合规底线【转述·PPT】 | AI First；1588 工作项分级、856 场景；大模型工程体系【自报/媒体】 | 工银智涌+全链路安全+企业级灰度+主机下移；500+ 场景、5.5 万人年；安全检测 69 项【自报/媒体】 | 端到端 MRM 平台+AI 研发工艺规范；600+ 场景【转述·PPT，未核实】 |
| 3 门禁 | 评测通过作为发布门禁；合规底线一票否决 | 评测通过率/风险预警作为发布与运营门禁 | 企业级灰度、自动化灰度测试、投产零停机；风委会审批（NFRA 8 号仅见 PPT） | MRM 评审、模型上线审批；工艺规范检查 |
| 4 验证 | 独立评测集；人工复核；独立验证 Agent 公开少 | 评测+人工；独立验证公开少 | 灰度对比、自动化测试、独立审计（监管） | 独立模型验证（MRM 二线） |
| 5 证据 | 评测报告、日志；公开少 | 评测与运营数据；日志 | 监管日志、投产记录、灰度报告 | 模型文档、验证报告、监控 |
| 6 人在环 | 人工复核/合规审批 | 人工复核/风控 | 风委会/人工监督 | 模型风险管理委员会/审批 |
| 7 反馈 | 评测集迭代；公开少 | 风险预警→模型/场景迭代 | 1-5-10 故障响应→复盘；模型退出 | 持续监控；风险事件→模型迭代 |
| 8 有效性 | 无公开量化；仅维度 | 迭代 32→8 天、260 亿 Token/日、1556 万小时替代、预警提前 42 天（自报/媒体） | "投产零停机"、500+ 场景、5.5 万人年（【自报/媒体】） | 模型风险事件 -30%、部署周期 -2 月（【转述·PPT】，Asian Banker，未核实） |
| 9 成熟度 | 评测体系较成熟（B/C）；研发内环门禁公开少 | 规模化运营（B/C）；研发门禁细节 C | 工程化程度高（B）；AI 研发内环门禁公开少 | MRM 平台化（B）；研发门禁细节 C |

**关键判断**：金融业最强在"监管证据+MRM+灰度/双跑/对账"，最弱在研发内环门禁；互联网最强在研发内环，最弱在独立审计/监管证据。两者互补：研发内环用互联网门禁，外环用金融 MRM/监管证据。**口径**：SR 26-2 明确 GenAI/agentic AI 不在范围（脚注 3）且"does not set forth enforceable standards"【事实·Lead核实，https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm】，对我方是方法论借鉴而非合规义务（我们不是美国银行）；EU AI Act Annex III 5(b) 排除反欺诈用途，说明应按用途/风险分级而非按"是否用了 AI"分级【事实·Lead核实】。**不得引用**：微众评测维度、建行 MRM 600+、建行 -30% 均未核实，不作事实或设计依据；招行/工行数字为自报/媒体，不与互联网厂商横比。**证据与开放问题**：B/C；开放：研发内环门禁、MRM 与 AI 工程衔接、各行数据独立审计。

#### 3.2.7 中国信通院《驾驭工程》

**一句话思路**：这是"标尺"而非"产品"：L1–L5 成熟度、六能力、四层、运行—评估—优化—再运行闭环、全链路审计；回答"自治到什么等级需要什么门禁与证据"。**本轮未找到公开原文，以下均为【转述·PPT】，只作形态参照，不作事实或设计依据。**

| # | 维度 | 《驾驭工程》框架 |
|---|---|---|
| 1 | 问题 | 智能体工程缺少统一成熟度标尺与治理闭环 |
| 2 | 体系 | L1 工具接入→L2 运行底座→L3 治理闭环→L4 协同自治→L5 规模生产；六能力（连接、编排、循环、效能、安全、评估优化）；四层；运行—评估—优化—再运行；全链路审计 |
| 3 | 门禁 | 分级要求；进入 L3 前完成权限分级与审计事件定义；L1 强调可登记、可调用、可关停、人工确认 |
| 4 | 验证 | 评估优化能力；独立评估（标准层面） |
| 5 | 证据 | 全链路审计 |
| 6 | 人在环 | 人工确认（L1） |
| 7 | 反馈 | 运行—评估—优化—再运行 |
| 8 | 有效性 | 标准/框架，非效果数据 |
| 9 | 成熟度 | 原文未核；企业自评待核实 |

**怎么用**：不要把 L1–L5 当"等级竞赛"，应把它当"门禁/证据清单"；钱包目标应是 L2–L3（运行底座+治理闭环），而非 L4–L5（协同自治/规模生产），因为资金安全与多法域【判断，且依赖未核实的分级定义】。**限制**：CAICT 相关工作是智能体治理/评估（媒体），不能替代原文核验；A7 沿用 L1–L5 作为工作语言，建议报告统一注明"据 PPT 转述"。

### 3.3 国际大厂与 AI 原生公司

【归纳】国际大厂的共同骨架是"风险分层 × 独立验证 × 证据回流"：低风险自动、高风险加人、AI 可以生成但不能自证、事故变 eval。与国内相比，更偏"研究+产品化+风险校准"，更强调结果指标/护栏；但公开材料的证据等级同样参差不齐。

#### 3.3.1 Meta

**一句话思路**：Meta 的答案不是"让 AI 替代评审"，而是用风险模型决定哪些 diff 不需要人读：RADAR 是"漏斗"，TestGen-LLM 是"过滤器"【归纳】。

| # | 维度 | Meta 的做法 |
|---|---|---|
| 1 | 问题 | AI 让 diff 的量和大小同时膨胀（每 human-landed diff 显著代码行 +105.9% YoY、人均 diff 量 +51%、80%+ 增量来自 agentic AI）；评审供给跟不上；24 小时内被评审的 diff 占比下降；部分大团队积压数千个待评审 diff |
| 2 | 体系 | RADAR（Risk Aware Diff Auto Review）：作者/来源分类→资格门→静态启发式→Diff Risk Score（DRS）→LLM 自动代码评审（ACR）→确定性验证→合入；按 deterministic codemod / AI codemod / RACER runbook / human 分流；组织可配阈值 |
| 3 | 门禁 | 多层全过才自动合入；DRS 阈值（human 默认 P5，allowlist RACER P50，非 allowlist P20）；ACR 置信度 ≥8/10 且全部变更属"安全类别"，出现任何风险信号即否决；排除开源/SOX/需额外评审；bot 每日上限 10–2,000；RACER 需 60 天无 PI、低回退、低拒绝、最小落地量；denylist；合入前可配置延迟，人工仍可拒绝 |
| 4 | 验证 | 生成与验证分离：DRS 模型+ACR 语义审查+确定性验证；RACER 在沙箱生成并跑构建/测试/静态分析；ACR 只做"能否不读人"的二元判断 |
| 5 | 证据 | Phabricator 的 diff 元数据/时间戳、DRS 分数、ACR 判定、资格路径、回退/PI 遥测；论文明确不公开 diff 级数据；未见签名/provenance/SLSA 证据 |
| 6 | 人在环 | 低风险自动、高风险人工；human diff 可走 RADAR Verification（延迟评审）→RADAR Approval（免评审）；作者可随时选择人工；作者资格要求 SWE 岗位/年提交 >10 个 diff/实习生 ≥60 天/有 oncall |
| 7 | 反馈 | 回退/PI 作为安全监控；阈值 p25→p50 校准；runbook 60 天风险史；denylist；但论文未描述"事故→eval"的自动闭环 |
| 8 | 有效性 | 535,290 reviewed / 331,720 landed / 峰值 25K diff/天；approve rate 60.31%；回退率为非 RADAR 的 1/3、PI 1/50（Fisher 显著）；中位关闭时间"over 330%"、评审墙钟时间 -35%；**观察性/DiD，非随机；作者自述 "not a causal estimate"** |
| 9 | 成熟度 | 证据 A（PACMSE/ASE 2026 论文，arXiv:2605.30208）；开放问题：因果效应未识别、DRS 依赖历史标签、PI 归因困难、知识扩散/评审学习效应、跨组织可迁移性 |

**TestGen-LLM（过滤器）**：arXiv:2402.09171（FSE 2024）在 86 个 Kotlin 组件（Stories 31、Reels 55）上：75% 的**测试类**至少有 1 个新测试可构建、57% 稳定通过、25% 提升行覆盖；3 次 test-a-thon 共 1,979 个类、196 个被改进（约 10%），73% 的改进建议被接受。**注意**：单位是测试类不是用例；摘要写 "test cases"、正文写 "test classes"；摘要 11.5% vs 正文约 10%，论文内部矛盾；无 RCT，test-a-thon 有注意力效应；只测行覆盖【事实+限定】。

**怎么读**：RADAR 可迁移的不是"1/3、1/50"（相对非 RADAR diff 的比率，RADAR 只收低风险 diff，有选择偏差），而是**资格模型**（按来源/作者/路径/风险史分流）与**阈值校准方法**；不能写成"降低 50 倍"。**"快 4.3 倍"论文中不存在**：原文 "over 330%"，4.3=1+3.3 换算；更合理读法是中位时间约为对照的 1/4.3；属 DiD 风格观察性估计。

#### 3.3.2 Google

**一句话思路**：把质量做成默认路径——统一评审、静态分析、测试平台、AI 评审和安全修复；用"有效误报率"和"测试大小分级"控制噪声与成本。AutoCommenter 的随机 A/B 是本线见到的**最强因果证据**，但结论恰恰是"不省评审时间"。

| # | 维度 | Google 的做法 |
|---|---|---|
| 1 | 问题 | 评审容量与一致性；静态分析噪声导致开发者忽略；CI 规模/延迟/成本；AI 生成代码的安全修复 |
| 2 | 体系 | Monorepo + Critique + Tricorder + TAP（presubmit/postsubmit + speculative cycles）+ AutoCommenter + CodeMender；测试分 small/medium/large；presubmit 只跑快而稳的测试，postsubmit 跑全量 |
| 3 | 门禁 | Tricorder 新检查准入：单检查 <10% 有效误报、总体 <5%；presubmit 红灯阻断；测试大小约束（small 单进程/单线程、medium 单机、large 多机）；AutoCommenter 只评论不阻断；CodeMender 所有补丁先由人类研究员评审 |
| 4 | 验证 | AutoCommenter：独立人工评分（15 名评分者、约 370 条评论）+ 评论解决率估计；TAP：生产数据评估 + 自动 culprit finder/rollback；Tricorder：有效误报率；CodeMender：静态/动态/差分测试/模糊测试/SMT 求解器 + LLM critique + 人工复核 |
| 5 | 证据 | AutoCommenter 的 thumbs up/down 与 "Please fix"；TAP 遥测；Tricorder 分析器指标；CodeMender 上游补丁；未见签名/provenance 链 |
| 6 | 人在环 | AutoCommenter 是建议，开发者决定是否解决；CodeMender 人类研究员逐条评审后才提交上游；TAP Build Cop/自动回滚；presubmit 仍需人工批准 |
| 7 | 反馈 | AutoCommenter：有用率 → 屏蔽 17 个不可操作 URL → 更新摘要 → 达到 80% 目标；TAP：flake 分类、culprit finding；Tricorder：分析器反馈闭环 |
| 8 | 有效性 | AutoCommenter：54% 有用率（开发者反馈）→ 目标 80%；A/B（2023-07，按邮箱 SHA256 末位随机分组）显示**评审总时长、主动评审时间、评论-回复轮次均无统计显著变化**，编码速度略有提升；评论解决率约 40%（6,000 对快照估计，人工抽查 40 对、80% 确为作者解决）；TAP 推测性测试：3 个月生产数据（1,200 亿 test×cycle、770 万 breaking targets、约 2 万次唯一 breakage），新破坏检测中位时间 107→37 分钟（约 -65%）；CodeMender：6 个月向上游提交 72 个安全修复 |
| 9 | 成熟度 | 证据 A（AutoCommenter AIware '24；TAP ICST 2025 Industry；SWE at Google 为 B）；开放问题：AutoCommenter"有用"≠"正确"、不省时间；TAP 依赖 monorepo/Bazel/海量数据；CodeMender 为研究预览；"Jules critic"未找到公开来源；Tricorder 有效误报率在 AI 生成评论上的适用性 |

**怎么读**：Google 的启示是"**不要用节省评审时间论证 AI 评审**"；AutoCommenter 价值在一致性与质量基线，不在省时；Tricorder 的"有效误报率"比"技术正确率"更适合做门禁准入。TAP 依赖 monorepo/Bazel/海量数据；CodeMender 是研究预览；"Jules critic"未找到公开来源。

#### 3.3.3 Microsoft / GitHub

**一句话思路**：不追求"AI 替代人"，而是让 AI 成为每个 PR 的**默认第一 reviewer**，人仍然是批准者；用"可操作率/沉默率/解决率"而不是"评论数"衡量；GitHub 进一步把多 reviewer 的 precision-recall 做成可调档位【归纳】。

| # | 维度 | Microsoft / GitHub 的做法 |
|---|---|---|
| 1 | 问题 | PR 评审慢/漏；AI 代码增加；数千开发者/仓库的评审一致性；安全与合规 |
| 2 | 体系 | 微软内部 AI reviewer 作为 PR 的第一个 reviewer；仓库级指南/自定义 prompt；GitHub Copilot code review（agentic）；多 reviewer + 投票/聚合；ReviewBench；SDL 10 项实践（设计/编码/构建部署/运行/零信任） |
| 3 | 门禁 | AI review 是建议性 reviewer，人类批准仍是合入门；GitHub 分支保护/必需检查；SDL 安全实践；Copilot review 的 check run；原则是 "Silence is better than noise" |
| 4 | 验证 | 微软 1P/3P 共同演化：内部先试、GitHub 产品化、再把外部经验回流；GitHub 多 reviewer 独立查找 + 投票/agentic aggregation 去重去误报；ReviewBench 用 grounded/augmented precision/recall/F1 + LLM grader |
| 5 | 证据 | 生产信号：thumbs up/down + "是否在合入前解决"；60M 次评审；90%+/600K；ReviewBench（219 个 PR、187 个仓库、19 种语言，基于 1.039 亿 PR 分布）；SDL 文档 |
| 6 | 人在环 | AI 先审、人决定；微软 "human in the loop review flows"；GitHub 人类保留 merge button；SDL 要求安全评审/威胁建模 |
| 7 | 反馈 | thumbs/解决率 → 调 prompt/模型/架构；模型升级带来 +6% 正向反馈（延迟 +16%）；agentic 架构 +8.1% 正向反馈；多 reviewer 与 ReviewBench 持续校准 |
| 8 | 有效性 | 微软：>90% PR、>60 万 PR/月；5,000 个仓库接入后中位 PR 完成时间改善 10–20%（早期实验/数据科学研究）；GitHub：累计 6,000 万次评审、使用量 10 倍、占 GitHub 上 >1/5 的评审；71% 评审有可操作反馈、29% 完全沉默；平均 5.1 条评论/评审；**均为自报，非 RCT** |
| 9 | 成熟度 | 证据 B；开放问题：微软"覆盖 90% PR"≠"质量提升 90%"；10–20% 来自早期实验；GitHub "actionable" 定义未公开细节；ReviewBench 用 LLM 评分；微软 SFI 页面 404/需登录，未取得原文；SDL "管道模板"未单独核实 |

**怎么读**：强项是把 AI 评审嵌入默认工作流、用沉默率控制噪声；弱项是证据以覆盖率和自报为主，缺缺陷逃逸率/事故率。钱包：默认 reviewer 可学，但"覆盖率"≠"有效性"。

#### 3.3.4 Anthropic

**一句话思路**：把人类时间/注意力当成最稀缺资源；"did a human read the code"是坏代理，正确问题是"这个变更可能怎么坏、哪个检查（自动或人）最该抓住它"。AI 可以生成，但不能自证；批准是责任，不是橡皮图章【归纳】。

| # | 维度 | Anthropic（Claude Code 团队）的做法 |
|---|---|---|
| 1 | 问题 | agent 产量远超人类阅读；人工逐行评审不可行；评审的第二个作用（共享上下文）也在被机器取代 |
| 2 | 体系 | PR 前自验（跑测试/构建/lint + fresh-context subagent 评审）→ 必需 CI → AI review（并行 bug hunter + verifier 投票）→ 独立 security review → 风险分级审批 → merge queue + flag + 渐进发布 → 快速检测/回滚；内部先用、latest 通道先行 |
| 3 | 门禁 | CI 红灯阻断；bug review 或 security review 有未关闭 finding 即阻断；分类器定 0/1/2 人；部分路径永远要人；**agent 批准永不算人**；**批准只覆盖特定 commit**，无法担保的新 commit 需重新批准；merge queue 在最新 main 上重跑；CODEOWNERS/分支保护 |
| 4 | 验证 | 生成与验证分离：PR 前 fresh-context subagent；PR 上多个 agent 并行找 bug，另一组 verifier 对每个 finding 投票，足够票数才发布；security review 独立；每个 finding 必须被回答（修或说明理由）；过滤器在内部 PR 上做过 A/B |
| 5 | 证据 | 事故/回退 → 专家确认 → eval 集；每日运行；prompt/tool/model 变更后重新评分；人类审批数（中位/p95）、人类评论数、等待时间；回退/事故率作护栏；rounds-to-pass；git blame 分析 |
| 6 | 人在环 | 风险表：低=文档/文案/内部功能/flag 后的增量，自动检查绿后 0 人；中=普通产品变更/缓存/自动更新/系统提示，1 人；高=最高风险代码 + 固定路径，2 人；只有 trusted list 作者走轻路径，其他人要第二人；prompt 的人承担 "required reviewer" 角色；"you land it, you own it" |
| 7 | 反馈 | 事故即 eval（含 fix-forward 与回退）；每日评分，分数升则保留、降则回退；轮次上限 3，之后只审新 diff；按 bug 类别提示批量修复；不重复发已发 finding；夜间扫描存量代码；评论按"修了/说错了/有意为之/不重要"分类度量噪声 |
| 8 | 有效性 | 2026-06→09：合并 PR 翻倍以上，回退占比下降 40%+；Anthropic monorepo 每日落地 2,500（5 月）→30,000+（9 月）；内部 PR 获实质评论比例 16%→54%（研究预览时）；一轮通过 65%→78%；需 5+ 轮 8.9%→1.5%；平均评审轮次 2.08→1.32；**自报、前后对比、非 RCT**；约 90% 代码由 Claude 编写（自报） |
| 9 | 成熟度 | 证据 B；开放问题：**尚无"指标恶化时自动收紧审批"的 circuit breaker**（博客明确说工程师希望有）；trusted-author 白名单；90% AI 代码；长期缺陷逃逸未公开；产品与内部政策有差异（见下） |

**口径**："六层检查"来自图 B（required CI、AI review、security review、human approval、merge queue + flags、fast rollback）；正文另把"PR 前自验"列为第 1 步，合计 7 个编号步骤；引用宜写"六层 + PR 前自验 + 回滚"。

**采纳时的口径限制（重要）**："agent 批准不算人 / 批准绑定 commit"是 **Claude Code 团队内部流程，不是产品默认**。Claude Approvals 文档允许用 policy file 设置 `claude: comments` / `claude: approves`、`seats: 0/1/2`，并明确"GitHub 会把 Claude 的批准计入分支规则，除非用 policy 排除"【事实·Lead核实，https://docs.claude.com/en/docs/claude-code/approvals】。因此钱包采纳时必须写"**政策文件 + 分支保护双强制**"，不能写成"产品默认行为"。

**自陈没有熔断器**：原文 "We don't yet have circuit breakers that tighten approval when those numbers move; engineers here want them before more code moves to zero-human merges."【自报·原文】连最激进的 AI 原生公司都未做到"指标恶化自动收紧审批"；我方若设计，必须标"自建，超越 Anthropic 现行"。

**三条硬规则可直接采纳**：agent 批准不算人；批准绑定 commit；指挥 agent 的人算评审人（"On an agent-written PR, the person directing the agent counts as one of the required reviewers"）——不能靠"是 AI 写的"免责。**作者信任维度**：审批档位不只由变更风险决定；原文 "Only trusted authors get the lighter paths, mostly the team that owns it. Everyone else needs a second person to approve." 同时 "Some paths always need a person, anything owners have listed as sensitive and any CI workflow file." 因此钱包的审批矩阵应是四维：变更风险 × 作者信任 × 路径敏感度 × 是否 agent 生成。

#### 3.3.5 Amazon / AWS

**一句话思路**：生产变更的本质风险是"爆炸半径"；用 one-box、wave、bake、自动回滚把半径压到最小；用自动推理（Automated Reasoning）证明配置/权限/网络边界；用 Greenlight 把 Agent 规则放到 harness 之外【归纳】。

| # | 维度 | Amazon / AWS 的做法 |
|---|---|---|
| 1 | 问题 | 多区域/多 AZ 大规模部署的爆炸半径；无人值守部署的可靠性；Agent 不可信、规则可能被 Agent 改写 |
| 2 | 体系 | 流水线 alpha/beta/gamma（gamma 与生产同构）→ one-box → 生产 wave（递增规模）→ bake → 滚动部署；自动回滚；不可变包 + checksum；ARG 证明 IAM/S3/VPC；Greenlight 规则引擎 |
| 3 | 门禁 | 高严重度 alarm 触发自动回滚；代码评审清单（Testing/Monitoring/Rollout 三组问题）；Greenlight 默认拒绝（deny-by-default），规则由人批准，策略在 Agent harness 之外确定性执行，违规 tool call 执行前阻断 |
| 4 | 验证 | gamma 集成/端到端/负载/兼容性测试；one-box 混合舰队；bake 期持续监控；ARG 数学证明；Greenlight 用自动推理检查规则冲突/越权路径，并展示会被阻断的场景与历史 tool call |
| 5 | 证据 | CloudWatch alarm、部署历史、bake 指标、回滚记录；ARG 证明；Greenlight traces；包 checksum；未见完整 provenance/签名链 |
| 6 | 人在环 | 代码评审清单；Greenlight "你批准规则、你保持控制"；Agent 的每个 tool call 受规则约束；oncall 被 page，但回滚常已在进行 |
| 7 | 反馈 | alarm→自动回滚；bake 失败不晋级；Greenlight 用最新 traces 提出规则更新，人对比后批准；ARG 持续扩展证明范围 |
| 8 | 有效性 | 官方文档描述机制；**未给出"事故率下降 X%"的量化效果**；Greenlight 为 preview；ARG 已在 S3 Block Public Access、IAM Access Analyzer、VPC Network Access Analyzer、Reachability Analyzer、Clean Rooms、Verified Permissions 等生产服务中使用 |
| 9 | 成熟度 | 证据 B；开放问题：Greenlight 预览、无公开疗效数据；ARG 依赖形式化模型与专家；hands-off 依赖 24 regions/76 AZ、高严重度 alarm、大规模舰队；钱包不具备这些前提 |

**关键细节**：bake 时间——one-box 后 ≥1 小时、第一波后 ≥12 小时、后续每波 2–4 小时；默认全区域约 4–5 个工作日；滚动部署保持 ≥66% 容量，有的团队一次只动 5% 的 box，回滚一次换 33%。这些是"高流量多区域"的产物，不能直接搬到 10–30 个局点。**怎么读**：AWS 的强项是"可逆交付 + 可证明边界"；但未给出"事故率下降 X%"的量化效果，Greenlight 是 preview；ARG 已在多个生产服务使用，但依赖形式化模型与专家。对我方：借用 one-box/局点分层/硬阈值/自动回滚；Greenlight 的"规则在 Agent 外、默认拒绝、执行前阻断"是方向，暂不作生产门禁。

#### 3.3.6 Netflix / Uber / Shopify

| 公司 | 体系 | 门禁/判据 | 验证/证据 | 有效性（自报） | 证据等级 |
|---|---|---|---|---|---|
| Netflix | Kayenta 自动金丝雀分析；Chaos Monkey 随机终止生产实例/容器；Chaos Engineering 四步（稳态假设、真实事件、生产实验、持续自动化） | Kayenta：baseline vs canary 指标比较；Mann-Whitney U + effect size；critical metric 可直接判失败；group/summary score；pass/fail/marginal；50% NODATA 阈值 | 时序指标、可插拔 judge（默认 NetflixACAJudge）；Chaos Monkey 以"暴露故障、倒逼韧性"为逻辑 | 无公开量化效果；原 Netflix 博客 403，仅取得 Spinnaker 文档/开源 README | B（开源文档/原则） |
| Uber | uReview（AI 第二评审者）+ Fixer；6 个 monorepo；Phabricator；Software Factory（2026） | uReview 四段：多 assistant 生成 → 按 assistant/语言/类别设置信度阈值过滤 → 语义相似去重 → 类别分类器抑制低价值类别；不阻断合入，是"第二评审者" | 评论 usefulness 反馈；5 次重跑判断"已解决"；golden comments 测 precision/recall/F1；Hive/Kafka 长期数据；周均约 6.5 万 diff 中 >90% 被分析；75% 评论有用；>65% 被解决（人类评论 51%）；6 monorepo、中位 4 分钟、每周 1 万 commit、约 1,500 小时/周 | 自报、生产观测；Claude-4-Sonnet + o4-mini-high 组合 F1 最高 | B（官方博客） |
| Shopify | Test Budget（时间约束的 CI）；核心 monolith 17 万+ 测试 | 固定时间预算；按 failure_rate/avg_duration/churn/coverage/complexity 等优先级排序；到预算即停 | 历史测试结果；failure_rate 在跑 60% 测试选择集时可捕获 80% 失败；测试选择集约为全量中位 40% | 2022 年数据；非 AI 专项 | B（官方博客） |

**判断**：Netflix Kayenta 是"统计金丝雀"典型：需足够样本做 Mann-Whitney 与 effect size；低流量局点会得到宽置信区间/不显著，不能判"安全"。Uber uReview 证明"第二评审者+过滤+解决率"可提升信噪比；"5 次重跑判已解决"是可借鉴的低成本确定性代理。Shopify 测试预算解决 CI 时间问题，不直接适用于资金类测试。

#### 3.3.7 AI 原生公司（Cursor / Cognition / Factory）

| 公司 | 做法 | 质量/验证要点 | 证据 |
|---|---|---|---|
| Cursor | Rollouts + Security Reviewer + Bugbot | Rollouts 从 PR 盯到生产：对比部署前基线，定位可疑变更，按配置发 ping、暂停渐进发布或开 revert PR；能抓单 endpoint/单区域回归、区分"预期效果"与"回归"、在合入前标记缺失的 instrumentation。Security Reviewer 在每个 PR 上读全库上下文，给 severity/攻击路径/一键修复。Bugbot 称快 3 倍、便宜 22%、多找 10% bug | B（官方博客，自报） |
| Cognition | Devin Review + Bug Catcher + Autofix + CI/lint 循环 | Devin Review 用于每个 PR；Bug Catcher 按置信度标注；Autofix 自动修；CI/lint 不过就继续修；2026-02 一周合并 659 个 Devin PR（2025 最佳周 154）；"需要大量测试验证的场景，确保验证机制到位" | B（官方博客，自报） |
| Factory | Droid 1.0 "Agent Factory" 闭环 | 新模型 → 评估（behavioral assertions、live 环境、QA、每日 benchmark）→ 读 traces → 提出带假设的改动 → 在每个受影响模型上做受控实验 → **工程师评审并合入**；"nothing ships until an engineer reviews and merges"；跟踪 20+ 模型；live error logs 进入评估 | B（官方博客，自报） |

**判断**：AI 原生公司的共同点是"**把评估/回归做成产品的一部分**"（每日 benchmark、behavioral assertions、trace 分析、受控实验），但公开材料多为自报、历史短、缺独立审计；"工程师在环"仍是硬约束（Factory 明确"工程师评审并合入"）。Cursor Rollouts 的"合入前检查 instrumentation"提醒我们：变更进生产前先确认"坏了能否看见"。

### 3.4 横向对照：五要素坐标下的落点

| 体系 | 确定性门禁 | 独立验证 | 证据链 | 人在环治理 | 反馈飞轮 | 证据 |
|---|---|---|---|---|---|---|
| 腾讯 | 强：CI/合并/发布硬脚本；门禁反证 | 强：评审/测试两道关；SubAgent 评分待核 | 中：WeDev 数据互通、CI/评审记录 | 中：评审人/owner 签核 | 中强：线上问题→用例/判据 | B/C |
| 字节 | 中：AgentKit 权限/沙箱/门禁 | 中：测试生成+执行；独立验证 Agent 不明 | 中：Spec/观测/trace 产品能力 | 中：权限/人工确认 | 弱/中：公开少 | A（论文）+B/C |
| 阿里/蚂蚁 | 强：预发关卡硬拦截；云效/ATS | 强：实现/验证分离；HOP 外部核验 | 强：交付含测试报告、审查证据、完整轨迹 | 中：Human Gate；执行后审查 | 中：AgentLoop Trace→Eval→Experiment | B/C |
| 华为 | 强：军规、CodeArts 门禁级、精准测试 | 中：AI 检视；独立性未证 | 中：缺陷库、检查报告、Repo 追溯 | 强：Committer/Reviewer 责任制 | 中：缺陷库注入上下文 | B/C |
| 美团 | 中强：Pre-PR；规范即配置；平台校验 | 中强：高阶 Judge、跨厂商互审、人 CR | 中：开发记录、知识沉淀、评测集 | 强：关键变更人工确认；RD as QA | 强：Agent 评测闭环；知识库指标 | B（自报） |
| 金融 | 强：灰度、双跑/对账、风委会 | 强：MRM 二线、内审、算法审计 | 强：监管日志、模型文档、验证报告 | 强：风委会、人工监督 | 中：复评/退出/风险事件 | B/C |
| 信通院 | 框架（分级要求） | 评估体系 | 全链路审计 | 人工确认（L1） | 运行—评估—优化—再运行 | PPT 转述，未核 |
| Meta | 强：资格门+DRS 阈值+ACR≥8/10+确定性验证 | 强：DRS+ACR+验证分层；非独立 agent 投票 | 中：diff 元数据、DRS/ACR、回退/PI 遥测 | 中：低风险自动、高风险人；作者/路径/SOX 排除 | 中：阈值校准、runbook 风险史、denylist | A（观察性/DiD） |
| Google | 强：Tricorder 误报率准入；presubmit；测试大小；TAP | 强：独立人工评分；A/B；自动 culprit/rollback；CodeMender | 中：评审反馈、TAP 遥测、分析器指标、上游补丁 | 中：AutoCommenter 建议；CodeMender 人审；Build Cop | 强：有用率→屏蔽 URL→80%；flake/culprit | A（含 RCT） |
| MS/GitHub | 中强：AI reviewer 默认；分支保护；SDL | 中强：多 reviewer 投票/聚合；ReviewBench；1P/3P 回流 | 中：thumbs、解决率、ReviewBench、SDL | 中：AI 先审、人批准；human-in-the-loop | 中强：连续实验、模型/架构升级、ReviewBench | B（自报） |
| Anthropic | 强：CI+AI/security review 阻断+0/1/2 人+批准绑定 commit+merge queue | 强：fresh-context subagent；verifier 投票；独立 security review | 强：事故 eval、每日评分、审批/等待指标、rounds-to-pass | 强：风险分级；trusted authors；prompted-by 负责 | 强：事故→eval；轮次上限；类别批量修复；夜间扫描 | B（自报，前后对比） |
| AWS | 强：one-box/wave/bake/自动回滚；Greenlight 默认拒绝 | 强：ARG 数学证明；Greenlight 自动推理；alarm/bake | 中强：alarm、部署历史、证明、traces、checksum | 中：人批准规则；Agent tool call 受规则约束 | 中强：alarm→回滚；Greenlight 用新 traces 更新规则 | B（官方文档） |
| Netflix/Uber/Shopify | 中：Kayenta 统计判定；uReview 第二评审者；Test Budget | 中强：Mann-Whitney+effect size；5 次重跑；failure_rate 捕获率 | 中：时序指标；Hive/Kafka；历史测试结果 | 中：金丝雀 pass/fail；人决定合入 | 中：judge 校准；反馈阈值；历史失败率 | B（开源/官方博客） |
| AI 原生 | 中：Rollouts 基线/暂停/revert；CI/lint；behavioral assertions | 中：trace/benchmark/受控实验；多模型评估 | 中：生产信号、trace、每日 benchmark | 强：工程师评审并合入 | 中：评估→改动→受控实验→合入 | B（自报） |

**横向读出的三件事**：①门禁落点分两类——合入/发布前的静态与测试，和生产变更的爆炸半径（one-box/wave/bake）；钱包两者都要，后者更重要，因为资金错误不能靠回滚完全消除。②独立性来源不同——国内偏"角色/Agent 分离"，国际偏"上下文/模型/证据分离+确定性系统"；真正的独立性是"换证据来源/换裁判系统"，不是"换个 Agent"。③证据链成熟度与"是否金融"强相关——金融最强在监管证据，互联网最强在研发内环；钱包要两者都建。

**平台型 vs 风险校准型**：平台型优化"覆盖、一致、默认路径"（Google、Microsoft/GitHub、Uber、Shopify），依赖统一平台、高流量、集中 CI；风险校准型优化"把稀缺人类注意力分给高风险"（Meta、Anthropic、AWS Greenlight），依赖历史标签/事故数据、可配置审批、可信作者/路径与可观测结果指标。**判断**：两者不互斥（Tricorder 是平台型里的质量校准，RADAR 也建在 monorepo 上）；钱包应先做风险校准型轻量版，再用统一 PR 模板、证据格式、CI 门禁固化。

### 3.5 前提依赖型 vs 机制骨架型

**前提依赖型**依赖 Monorepo、高流量统计金丝雀、单一法域 SOX、零人工合入、内部 A/B 实验基础设施——钱包不具备；**机制骨架型**与规模无关、可直接迁移。

**前提依赖型**：

| 前提/实践 | 代表 | 钱包是否具备 | 处理 |
|---|---|---|---|
| Monorepo/统一代码平台 | 腾讯 WeDev、华为 CodeArts Repo（20 万研发）、美团 | 否（多局点、多版本、可能多仓） | 建"证据总线"与跨仓依赖图，不追求单仓 |
| 高流量/灰度/A/B | 腾讯/工行/招行；Netflix Kayenta；Google A/B；Uber 6.5 万 diff/周 | 否（低流量、离线；最大局点除外） | 用确定性不变量、对账、回放、合成交易；最大局点可做统计/回放 |
| 大 QA/专职评审 | 腾讯 94% AI 评审、美团 RD as QA | 否（小团队） | 独立验证角色+自动化+外部审计 |
| 单一法域 | 国内互联网；Meta 明确排除 SOX | 否（多法域） | 规则参数化、证据按法域留存 |
| 零人工合入/高信任 | 美团 Pre-PR；Meta RADAR；Anthropic trusted authors | 否（资金安全不可妥协） | 高风险保留人工签核；仅低风险非资金路径试点 |
| 模型多样/在线 | 美团跨厂商互审 | 部分（离线/数据出境） | 本地模型/离线评测/单厂商独立 prompt |
| 历史标签/事故数据 | Meta DRS（53.5 万 diff）；TAP（1,200 亿 test×cycle）；AWS 24 regions/76 AZ；Anthropic 30K/day | 不具备（初期） | 先规则/启发式，后模型；先建标签与事故库 |
| 形式化/自动推理 | AWS ARG/Greenlight | 不具备（初期） | 先对关键不变量做属性测试/轻量形式化；Greenlight 仅作方向 |
| 内部 A/B 实验基础设施 | Google、Microsoft | 不具备 | 配对前后对比、局点分层、变更级证据 |

**机制骨架型**（与规模无关，可直接迁移）：

| 机制 | 解决风险 | 七阶段 | 证据 |
|---|---|---|---|
| 门禁三要素（可执行判据+具名 owner+例外到期） | 门禁变审批/被绕过 | 需求/设计/开发/测试/发布 | 门禁配置、owner、例外到期 |
| 门禁反证（变异/负向测试） | 假通过/仪表盘 | 测试/发布 | 变异/负向测试报告 |
| 软 Rule vs 硬 Scripts | 规范只写在文档 | 开发 | Rule 版本、CI 脚本、执行日志 |
| 生成/验证分离 | AI 自证 | 开发/测试 | 独立评审/验证报告 |
| 交付含 trace/测试报告/审查证据 | 交接丢证据 | 全阶段 | 证据包、可复现脚本 |
| 快慢门禁+变更影响分析 | 门禁慢被绕过 | 开发/测试 | 影响分析、精准测试 |
| 缺陷库/事故回流 | 重复缺陷 | 复盘 | 缺陷库、回归集 |
| 风险分级+人工签核 | 高风险漏放 | 需求/发布 | 风险分级、签核 |
| 可逆交付（flag/灰度/回滚/错误预算） | 爆炸半径 | 发布/运行 | 灰度/回滚记录 |
| 评测集版本化+独立评测 | 模型退化 | 测试/发布 | eval 报告、版本 |
| 双跑/对账/幂等/限额 | 资金错账 | 运行 | 对账报告、差异处置 |
| 离线证据包+签名 | 弱网/离线无法回传 | 发布/运行 | 本地证据、签名、同步日志 |

**结论**：钱包采用机制骨架，不采用前提：不追求单仓、不做全自动零人工资金合入、不用低流量统计金丝雀证明安全、不把单一法域 SOX 排除照搬成"合规豁免"；以"联邦证据总线+局点分层+确定性不变量+离线证据包"替代平台前提。效果承诺不可迁移，机制骨架可迁移。

### 3.6 证据强度评估（本轮独立分析的核心发现）

本轮最有价值的发现不是"哪家更强"，而是：**大厂数字的证据强度比 PPT 呈现的弱得多**。PPT 的框架成立，但数字必须大幅修正。

| # | 说法 | 来源/等级 | 研究设计 | 正确口径 | 对设计的影响 |
|---|---|---|---|---|---|
| 1 | 腾讯"门禁是机制，不是流程" | 阿里云社区作者对腾讯 10 个岗位 JD 的解读【转述】 | 二手 | 不是腾讯官方；不得作为"腾讯官方体系"引用 | 可采用，但须写成"我方判断"并独立论证 |
| 2 | RADAR：回退率 1/3、事故率 1/50 | arXiv:2605.30208【A】 | 观察性/DiD，非随机；只收低风险 diff（选择偏差）；作者自述 "not a causal estimate" | 是"相对非 RADAR diff 的比率"；不能写成"降低 50 倍" | 学资格模型与阈值校准，不学"安全承诺" |
| 3 | RADAR：中位关闭快 4.3 倍 | 同上【A】 | 论文无此数 | 原文 "reduces median time to close by over 330%"；4.3=1+3.3 换算；更合理读法是中位时间约为对照的 1/4.3 | 不作指标引用 |
| 4 | TestGen-LLM：75%/57%/25% | arXiv:2402.09171【A】 | 无对照；86 个 Kotlin 组件；test-a-thon 效应 | 单位是测试类不是测试用例；摘要与正文口径不一致（test cases vs test classes）；只测行覆盖 | 作为"AI 测试生成能力边界"的证据，不作效果承诺 |
| 5 | TestGen-LLM：73% 建议被接受 | 同上【A】 | 同上 | 分母是"被改进的建议"；1,979 个类中 196 个被改进（约 10%）；摘要 11.5% vs 正文约 10%，论文自相矛盾 | 同上 |
| 6 | AutoCommenter：有用率 54%→80% | arXiv:2405.13565【A】 | 随机 A/B（邮箱 SHA256 末位分组） | 80% 是目标不是实测；A/B 显示评审总时长、主动时间、轮次均无显著变化，编码速度略升 | 不能用"省评审时间"论证 AI 评审；价值在一致性与质量基线 |
| 7 | 微软 90%+ PR/60 万+ PR/月；GitHub 6,000 万次、71% 可操作/29% 沉默 | 官方博客【B/自报】 | 无对照/生产观测 | 是覆盖率不是质量提升；"actionable" 定义未公开 | 覆盖率≠有效性 |
| 8 | Anthropic：约 90% 代码由 Claude 编写；合并 PR 翻倍、回退占比 -40%+ | 官方博客【B/自报】 | 前后对比，非 RCT | 自报；"30,000/day"是 Anthropic monorepo 不是 Claude Code 仓库；无熔断器 | 学机制，不学效果承诺 |
| 9 | DORA 2025：90% 使用 AI、30% 低信任、近 5,000 人 | 仅见 PPT【转述·PPT】 | 问卷自评，非客观测量；一手 PDF 未证实 | questions 页问的是 "trust the quality of AI-generated output"，不是"代码"；"30%"若成立是两档合并 | 不作为核心论据；改用 METR 对照实验与 Google A/B |
| 10 | 腾讯 Harness P0–P6/SubAgent≥95、华为长程 80%+、蚂蚁预发自测 2 skill、信通院 L1–L5、建行 MRM 600+ | PPT【转述·PPT】 | 未找到公开原文 | 不得作为事实或设计依据 | 仅在"待核实"中保留；不作为体系设计依据 |
| 11 | 美团全自动 AI 生成用例 | 美团技术团队【B/自报】 | 实践复盘（失败案例） | 明确失败：缺全局业务认知、漏高危、发散无用用例；改为"人工定范围 + AI 填步骤" | "AI 替代测试"的反证；采用 HITL 测试 SOP |

**A. Google AutoCommenter 的随机 A/B 是本章最强因果证据，结论反直觉**：评审总时长、主动评审时间、评论-回复轮次均无统计显著变化，编码速度略升。AI 评审的收益不在"省时间"，而在覆盖更多变更、统一一致性、把人的注意力留给高风险；任何"AI 评审提效 X%"都应要求给研究设计。

**B. 美团全自动 AI 生成用例失败，是"AI 替代测试"的反证**：缺全局业务认知、漏高危、发散无用用例，改为"人工定范围/风险，AI 填步骤/矩阵"。AI 可生成步骤、矩阵、夹具，但不能替代风险定级与 oracle 定义；资金 oracle 必须由不变量与对账给出。

**C. Anthropic 自陈没有熔断器**："We don't yet have circuit breakers that tighten approval when those numbers move; engineers here want them before more code moves to zero-human merges." 连最激进的 AI 原生公司都未做到"指标恶化自动收紧审批"；任何"自动降级/收紧"设计必须标"自建"，并给出独立触发、执行、审计与恢复机制。

**D. 研究设计分档决定我们能说什么**：大厂案例中唯一严格 RCT 是 AutoCommenter（不省时间）；RADAR 是 DiD 风格观察性；Anthropic/Microsoft/Uber/GitHub 是前后对比或生产信号；Cursor/Cognition/Factory 是厂商声明。DORA、GitClear、Veracode 等相关性研究不能写成因果；METR 对照实验"预期快 24%、自评快 20%、实测慢 19%"只在该实验条件下成立，不能外推。

**E. 结论**：大厂数字的证据强度比 PPT 呈现的弱得多；**机制骨架可迁移，效果承诺不可迁移**。引用应成对看：AI 代码占比 × 返工/事故；覆盖率 × 变异得分/稳定性；评审速度 × 缺陷逃逸率。

### 3.7 对 MobileMoney 钱包的体系级启示

【判断】以下启示不是"照搬某家"，而是把 3.2–3.6 的机制骨架落到钱包的资金结构、多局点交付与认证义务上。

| # | 体系级启示 | 依据与对钱包的意义（落点） |
|---|---|---|
| 1 | **门禁单位是"资金状态转换 + 局点版本发布"，不是 PR** | 腾讯"门禁对象是状态转换"（转述）；每个局点/版本/法域各有门禁与证据包，资金状态转换（受理→记账→清算→对账）单独设门，代码合并只是其中一道（需求/设计/开发/测试/发布/运行） |
| 2 | **独立验证必须有外部确定性系统，不能只靠"另一个 Agent"** | 阿里/蚂蚁 HOP；字节 50 崩溃/2 功能缺陷；账本/对账/幂等/限额/双跑作终裁，LLM-as-judge 只做筛查（测试/发布/运行） |
| 3 | **低流量局点不能用统计金丝雀证明"无影响"** | Netflix Kayenta 需统计功效；用不变量+回放/影子+局点分层+硬阈值+可逆发布；"没有信号"≠"安全"（发布/运行） |
| 4 | **门禁要能被反证，软 Rule 落到硬 Scripts** | 腾讯门禁反证（转述）；变异/负向测试/删断言、季度体检、反证报告入证据；门禁慢就被绕过（测试/复盘） |
| 5 | **审批四维：变更风险 × 作者信任 × 路径敏感度 × 是否 agent 生成** | Anthropic trusted authors/sensitive paths/CI workflow；A7 R0–R6 仅按变更；资金路径永远 2 人、agent 批准不算人、批准绑定 commit、指挥 agent 的人算评审人、**政策文件+分支保护双强制**（开发/发布） |
| 6 | **反馈飞轮以事故/对账差异/逃逸缺陷为输入，不以 AI 代码占比为成绩** | Anthropic 事故转每日 eval；Meta 用回退/PI 作护栏；美团评测闭环；度量成对（复盘） |
| 7 | **先"风险校准型轻量版"，再平台型固化** | Google/MS 平台型；Meta/Anthropic 风险校准型；先按变更/路径/资金影响分级，再统一 PR 模板、证据格式、CI 门禁（全阶段） |
| 8 | **可逆交付：one-box/局点分层/bake/硬阈值/自动回滚/flag 到期** | AWS；Cursor Rollouts；M-Pesa 2024-02 重复入账且冲正失败；资金错误不能靠回滚消除，需配合对账/召回/冲正（发布/运行） |
| 9 | **目标 L2–L3 治理闭环，不追 L4–L5** | 信通院 L1–L5（转述未核）；SR 26-2 对 GenAI 留白；EU AI Act 按用途分级；资金安全与多法域决定上限；"可控自治"不是"无人"（治理） |
| 10 | **证据是交付物** | 阿里/蚂蚁"交付即证据"；认证复评持续可导出；离线局点只验证执行（全阶段/证据链） |

**三条最重要的判断**：

1. **门禁单位是"资金状态转换 + 局点版本发布"，不是 PR**：代码合并只是研发内环一道门；钱包真正的门在"受理→记账→清算→对账→余额"的状态转换与每个局点/版本的发布上；"PR 通过"≠"资金安全"。

2. **"我们不持牌，但我们持有证据"需要限定**。用户已确认 MobileMoney Fintech 是委托方自己的项目，GSMA 认证是我方义务；认证名单中 MobileMoney Fintech LTD（Ghana）证书 MMC20260520001 于 2026-06-04 签发【事实·Lead核实】。GSMA 原则 1.1.1（托管资金=流通中负债）、1.2.1（实时借贷记）、1.2.2（定期对账）直接构成资金不变量【事实·Lead核实】。认证按实体/国别分别持有，Ghana 证书不自动覆盖肯尼亚、中亚、南美；M-Pesa 局点是否要求供应商持证需商务/法务确认。准确表述是："我们持证（Ghana）且持有证据；在未持证局点，以证据链承担供应商责任。"

3. **规模本身是论据**：M-Pesa FY2026 交易量 46.41Bn 笔/年（≈1,472 笔/秒），交易额 41.68Trn KSh；交易量 +25.1% 而交易额 +8.9%，小额高频在增多；1 bp 对账差异在 41.68Trn 上即 KShs 41.68 亿【事实·Lead核实】。资金不变量核验必须是 P0；"这个错误概率很小可以接受"的论证，在 46.41Bn 量级上都会变成确定性发生。

**最后**：本章与既定前提一致；终点不是"无人"，而是"可控自治"。但迁移的是机制骨架，不是效果承诺。落地顺序：先资金不变量与证据链，再门禁与独立验证，再谈自治；先有基线，再谈提效。Anthropic 自陈无熔断器提醒：连最激进的 AI 原生公司都还在"人仍然在环"，钱包没有理由更激进。

> 本章主要出处：`01-cn-bigtech.md` §3、§6；`02-global-bigtech.md` §2–§8、来源；`00-lead-verified-facts.md` §1、§5、§6、§8、§9；`00-ppt-fact-audit.md`；关键一手 URL：Meta RADAR https://arxiv.org/abs/2605.30208 ；Meta TestGen-LLM https://arxiv.org/abs/2402.09171 ；Google AutoCommenter https://arxiv.org/abs/2405.13565 ；Anthropic 代码评审 https://claude.dev/blog/solving-code-review-at-anthropic/ ；Claude Approvals https://docs.claude.com/en/docs/claude-code/approvals ；AWS hands-off https://aws.amazon.com/builders-library/automating-safe-hands-off-deployments/ ；AWS Greenlight https://aws.amazon.com/greenlight/ ；GitHub Copilot code review https://blog.github.com/ai-and-ml/github-copilot/60-million-copilot-code-reviews-and-counting/ ；Microsoft AI review https://devblogs.microsoft.com/engineering-at-microsoft/enhancing-code-quality-at-scale-with-ai-powered-code-reviews/ ；Uber uReview https://www.uber.com/en-US/blog/ureview/ ；Shopify Test Budget https://shopify.engineering/test-budget-time-constrained-ci-feedback ；字节 TestGPT-Server https://doi.org/10.1145/3696630.3728545 ；腾讯 2025 研发大数据报告 https://xueqiu.com/3338215700/358092501 ；美团 Agent 评测 https://tech.meituan.com/2026/05/07/Agent-AI-Coding.html ；阿里云 15-Agent https://developer.aliyun.com/article/1782806 ；华为门禁级检查 https://www.cnblogs.com/huaweiyun/p/18082061 ；SR 26-2 https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm 。
