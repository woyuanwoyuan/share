> 第 4 章「监管与标准 → 门禁与证据」、第 6 章「AI 时代的看护：可控自治」｜ 整合自 A5 `05-regulation-mapping.md`、A7 `07-ai-governance-metrics-org.md`，采用 `00-lead-verified-facts.md` 的 Lead 核实事实与 `00-ppt-fact-audit.md` 的裁决口径 ｜ 2026-12-28

## 4. 监管与标准 → 门禁与证据

监管对质量体系的价值不在于「合规清单」，而在于把外部义务翻译成**可执行、可验证、可举证的判据**。本章的立场是：我方作为 ToB 供应商不持牌，但监管责任通过合同、认证与检查权最终落在产品与证据上；因此每一条义务都要落到七阶段中的某一环、某一个门禁、某一份证据。凡本轮未取得原文的条款，一律标【待核实】，**不进入设计依据**。

### 4.1 GSMA 认证：我方义务而非行业参考

【事实·Lead核实】GSMA 认证名单（[G2]）列有 **MobileMoney Fintech LTD**（Ghana，证书 **MMC20260520001**，2026-06-04 签发）。用户 2026-12-28 确认 MobileMoney Fintech 是委托方自己的项目。这意味着 GSMA Mobile Money Certification Principles（[G1]，版权 © 2019）的 8 条原则——1 资金安全 / 2 AML-CFT-Fraud / 3 人员管理 / 4 运营质量 / 5 系统安全 / 6 透明度 / 7 客户服务 / 8 数据隐私——**是认证维持义务，不是「行业最佳实践」**，应直接作为门禁判据来源。

**原则 → 义务 → 不变量/门禁**（原文逐字核实：1.1.1、1.1.2、1.1.3、1.2.1、1.2.2、2.5.2–2.5.4、3.3.2；4.4/4.5/4.7/5.3.6/5.3.7 为 Lead 映射的条款号与义务方向，逐字原文未保留，复评前应回原文核对）：

| GSMA 条款 | 义务（原文要点） | 对应不变量 / 门禁 |
|---|---|---|
| 1.1.1 | 托管账户中资金等于未偿移动货币负债总额（funds equal to the total value of outstanding mobile money liabilities） | INV-02；日终信托/托管对账门禁，覆盖率 <100% 阻断 |
| 1.1.2 | 用户资金 ring-fenced，破产时不被债权人追索 | INV-02；托管账户与自有资金隔离断言 |
| 1.1.3 | 缓释托管银行、发债主体、投资实体破产导致的损失 | 托管资产集中度/分散度检查、月度评估 |
| 1.2.1 | 可行时仅授权借贷记**实时**处理的交易 | INV-01/03/04/08；拒绝「受理成功即成功」；最终性状态门禁 |
| 1.2.2 | 定期与金融生态伙伴对账并结算余额 | INV-07；日终对账闭合门禁、差异 aging |
| 2.5.2 | 基于 KYC 强度的交易与余额限额 | INV-05/18；限额前置、并发超限测试 |
| 2.5.3 | 阻断账户交易的能力 | INV-05/16；阻断 kill switch、动作审计 |
| 2.5.4 | 用国内与国际 AML/CFT、制裁名单筛查账户 | INV-05；筛查不可关闭、名单版本化 |
| 2.7 | 风险为本的反欺诈政策与措施 | R6 规则/模型治理；反欺诈评测集 |
| 3.3.2 | 对代理（及次级代理）在代理合同下的行为担责 | 代理合同条款、代理端审计、组织责任边界 |
| 4.4 | 事件与问题管理 | 运行/复盘：事件分级、报告时钟、RCA、整改 |
| 4.5 | 变更与配置管理 | 发布：变更审批、配置哈希、漂移检测 |
| 4.7 | 业务连续性 | 运行/复盘：BCP/DR 演练、RTO/RPO |
| 5.3.6 | 交易与用户活动的审计轨迹 | INV-11；append-only/WORM、trace_id、哈希链 |
| 5.3.7 | 定期测试安全系统与流程 | 测试/复盘：年度独立评估、渗透测试、门禁反证 |

**两条必须写清的认证事实**：

1. **认证是 3 年周期复评，不是一次性项目。**【事实·Lead核实】名单分 Active / Expired 两栏，存在大量过期证书；有效期普遍 3 年（Safaricom 2024-08-06 → 2027-08-05；Vodafone M-Pesa Mozambique 2026-09-22 → 2029-09-22）。推论【判断】：门禁与证据必须**持续可导出**，不能复评前突击；复评要求应反向驱动证据账本——一次采集、多次复用、按原则索引。
2. **证书按实体/国别持有，Ghana 证书不自动覆盖肯尼亚。**【事实·Lead核实】MTN Uganda、MTN Côte d'Ivoire、Vodacom Mozambique、Mixx by Yas Tanzania 各自持证；肯尼亚 Safaricom 自己持有 MMC10020240806001（2027-08-05 到期）。因此 Ghana 证书不覆盖肯尼亚、中亚、南美；M-Pesa 局点是否要求**供应商**持证，还是只要求**持牌运营商**持证，**需商务/法务确认**。产品侧 8 条原则仍作为全局基线（同一套代码），但对外不得宣称「肯尼亚已持证」。

4.4/4.5/4.7/5.3.6/5.3.7 落在测试/发布/运行/复盘，说明**认证复评是七阶段控制回路的日常产出，不是合规部的突击任务**。

### 4.2 肯尼亚（最大局点）：逐条要求

本节条款号均来自本轮取得的原文（NPS Act、NPS Regs、DPA、DPA 2021 年条例、POCAMLA、CBK 网络安全指引、CBK 授权名录）。取证方式：`claude/fetch.py` 直连 CBK/FRC/ICT 部 PDF；需 JS 的 Kenya Law AKN 页面用 headless Chrome 渲染后提取。以下缩写：NPS Act = National Payment System Act 2011；NPS Regs = National Payment System Regulations 2014。

#### 4.2.1 National Payment System Act 2011（Cap 491A）

| 项 | 原文要点 |
|---|---|
| 名称/编号/生效 | Cap. 491A，No. 39 of 2011；2011-12-02 assent；**2014-03-24 生效**；经 Microfinance (Amendment) Act 2013、Companies and Insolvency Legislation (Consequential Amendments) Act 2015、AML/CFT Laws (Amendment) Act 2023（Act No. 10 of 2023）、Virtual Asset Service Providers Act 2025（Act No. 20 of 2025，**2025-11-04**）修订 [K1][K2] |
| s.12(1) | 未获授权不得在肯尼亚从事 PSP 业务；违者罚款不超过 50 万肯先令或监禁不超过 3 年，或两者并罚 |
| s.13(1)/(6) | 开业前须向 CBK 申请授权；授权有效期 **12 个月**，可续期 |
| s.2「payment service provider」(iii) | 定义包括「any other person, company or organization that processes or stores data on behalf of such payment service providers or users of such payment services」 |
| s.26(1)(2) | CBK、结算系统参与者、支付清算所系统运营方、系统运营方须将支付系统运营/支付工具发行记录保存 **7 年**（自每份记录之日起）；可用电子方式保存 |
| s.20 / s.22 / s.23 / s.31 | CBK 要求提供信息、发出指令、审计与检查的权力；s.31(2)(b) 是 CBK 发布指引的依据 |

**对供应商的含义【判断】**：s.2 定义 (iii) 把「为 PSP 或用户处理/存储数据」的第三方纳入 PSP 定义。钱包/云供应商是否因此触发 CBK 授权或备案，**需法务确认**；即使不直接持牌，CBK 仍可通过 s.20/s.23/s.31 与外包规则对第三方行使检查权。CBK《Procedures for Authorization of PSPs》（[K12]）把授权分为 preliminary engagement、名称批准、Form 1 与 KES 5,000 申请费等阶段，申请人须提交业务计划、三年财务预测、治理与内控、AML 内控、外包/代理安排。

#### 4.2.2 National Payment System Regulations 2014（LN 109/2014）

| 项 | 原文要点 |
|---|---|
| 名称/编号/生效 | Legal Notice No. **109 of 2014**（Kenya Gazette Supplement No. 119，2014-08-01）；**2014-08-15 生效**；2022-12-31 经 24th Annual Supplement（LN 221 of 2023）修订 [K3][K4] |
| reg 23(2) | 拟外包运营职能，须在协议实施前**至少 30 天**通知 CBK |
| reg 23(5)(c) | 重大外包合同须允许 CBK 对第三方行使监督/检查权 |
| reg 24 | 风险管理须遵守 CBK 技术标准及 Third Schedule 的国际标准/风险管理指引 |
| reg 25(3) | 须设 Trust；所有款项进入 Trust Fund；余额不得低于欠客户金额；不得与自有资金混同；不得转入自有经营账户 |
| **reg 29(1)(a)** | 须使用能提供 **「accurate and fully accessible audit trail of all transactions from the origin of the electronic transfer payments to its finality」** 的系统 |
| reg 29(1)(b) | 每笔电子转账记录保存**至少 7 年** |
| reg 29(2) | 每月结束后 **10 天内**向 CBK 报送：交易量/金额/地理分布、欺诈/盗窃/抢劫事件、重大服务中断与重大安全漏洞、投诉及处理 |
| reg 29(3) | 每年 12 月 31 日后 **3 个月内**报送：经审计财务报表、PSP 与 Trust 账户分别审计的报表、独立审计机构出具的 **system security audit report** |
| reg 31 | 须使用能够筛查交易的系统，以符合 POCAMLA 2009、Prevention of Terrorism Act 2012 及相关法规 |
| reg 43(1) | 电子货币个人交易限额不超过 **KES 70,000**，月度累计充值限额 **KES 1,000,000**（CBK 可对特定类别批准更高限额） |

**reg 29(1)(a) 本身就是可执行的门禁判据**【判断】：它要求交易从**发起点到终态（origin → finality）**全链路可追溯、完整可访问。翻译成工程判据即：每笔交易有唯一 `trace_id` 贯穿请求、分录、消息、回调、结算；日志 append-only/WORM；可按 trace 重放到终态；证据是 trace + 哈希链 + 重放报告。reg 29(2) 把「事件/中断/安全漏洞」变成**固定月报义务**，供应商必须提供自动取数接口与证据包，而不是事后手工拼表。reg 29(3) 的 system security audit report 使年度独立审计成为 recurring gate，不是可选动作。

#### 4.2.3 CBK 网络安全指引（2019）

| 项 | 原文要点 |
|---|---|
| 名称/依据 | 《Guideline on Cybersecurity for Payment Service Providers》，**2019 年 7 月**；依据 NPS Act 2011 s.31(2)(b) 发布；适用于所有获授权 PSP [K11] |
| 事件报告 | PSP 须 **24 小时内**通知 CBK；系统重要性支付系统（SWIPS/SIPS）**2 小时内**；随后提交 comprehensive report；按季度报送事件发生与处理报告 |
| 外包 | 外包协议须含事件报告、PSP 与 CBK 的审计权、安全失效罚则；须允许 CBK 查阅由服务商存储/处理的数据；外包前**至少 30 天**通知 CBK |
| 外包商事件 | 要求外包服务商在约定时限内报告安全事件/泄露；原文称「typically, 48 hours is a good benchmark」 |
| 独立评估 | 定期独立评估与审计；外部审计每年向董事会与 CBK 报告评估结果 |

**含义**【判断】：24h/2h 时钟是**事件分级 + 自动化计时**需求，必须与 DPA 72h/48h、NPS Regs 月报 10 天统一进同一个「事件时钟引擎」；外包商 48h 基准应写入供应商合同模板与供应商登记系统。

#### 4.2.4 Data Protection Act 2019（Cap 411C）与 2021 年条例

| 项 | 原文要点 |
|---|---|
| 名称/编号/生效 | Cap. 411C，No. 24 of 2019；2019-11-08 assent；2019-11-15 公布；**2019-11-25 生效**；2022-12-31 修订 [K5] |
| s.18 | 未向 Data Commissioner 登记，不得作为 data controller 或 data processor 活动；门槛由 Commissioner 规定 |
| s.23 | Data Commissioner 可对控制者/处理者的流程与系统开展 **periodical audits** |
| s.24 | 特定情形可指定 DPO（公共机构/私营机构、核心活动为定期系统监控、敏感数据） |
| s.31 | 高风险处理须在**处理前**开展 **DPIA**；须含处理描述、必要性与比例性、风险、缓解；高风险须咨询 Commissioner |
| s.43(1)(a) | 数据控制者须「without delay, within **seventy-two hours** of becoming aware」通知 Commissioner |
| s.43(1)(b) | 须在合理可行期限内书面通知数据主体（除非无法识别） |
| s.43(3) | **数据处理器**发现泄露后须不延迟通知控制者，合理可行时 **48 小时内** |
| s.48 | 向境外传输须证明适当安全保障，或为合同履行/公共利益/法律主张/重大利益/正当利益所必需等条件 |
| s.49 | 敏感个人数据出境须取得数据主体同意并确认适当保障；Commissioner 可要求证明、可禁止/暂停/附条件 |
| s.50 | 内阁秘书可基于国家战略利益/税收保护，规定某些处理**只能通过位于肯尼亚的服务器或数据中心**进行 |
| 2021 年一般条例 | 《The Data Protection (General) Regulations》，**LN 263 of 2021**；2022-01-14 公布并生效；reg 19 要求建立留存计划并 **periodic audit** 留存数据；reg 40 跨境条件；reg 41 保障措施；reg 49 DPIA 触发情形；reg 53 Commissioner 对评估报告合规的 periodic audits [K6] |
| 其他 2021 条例 | Registration of Data Controllers and Data Processors Regulations（LN 265 of 2021）；Complaints Handling Procedure and Enforcement Regulations（LN 264 of 2021） [K7] |

**更正**：本轮在 DPA 与 2021 年条例中**未找到「控制者须每年审计」的明文**；原文是 s.23 的 Commissioner 定期审计权、reg 19 的留存数据定期审计、reg 53 的评估报告合规审计。A4 引用的「年度数据保护审计」应改为上述口径。

#### 4.2.5 POCAMLA 2009（Cap 59A）与 2023 年条例

| 项 | 原文要点 |
|---|---|
| 名称/编号 | 《Proceeds of Crime and Anti-Money Laundering Act》，Cap. 59A，No. 9 of 2009；Revised Edition 2023 [K8] |
| s.44(1) | 报告机构须持续监控复杂、异常、可疑、大额交易及异常模式 |
| s.44(2) | 一旦怀疑，须在 **two days** 内向 Financial Reporting Centre（FRC）报告可疑/异常交易 |
| s.44(5) | 调查发现/记录保存**至少 7 年** |
| s.45 | 识别并核实客户身份；核实代理人；识别并核实受益所有人；按风险开展持续尽调 |
| s.45A | 对 FATF 高风险国家/地区业务适用强化尽调与反制措施 |
| s.46(4) | 客户记录保存**至少 7 年**（自交易完成或账户/业务关系终止起），并及时提供给主管机关 |
| 2023 年条例 | 《The Proceeds of Crime and Anti-Money Laundering Regulations, 2023》，**LN 153 of 2023** [K9] |

#### 4.2.6 CBK 授权名录与 Safaricom

【事实】CBK《Directory of Authorized Payment Service Providers (PSPs) as at December 17, 2026》（[K13]）第 1 项：**Safaricom PLC**，首次授权 **2016-01-01**，类别 **E-money issuer**，核准服务「To issue, process, store, send and facilitate mobile money payments」及商户支付平台。

规模决定了门禁的严格度【事实·Lead核实】：Safaricom FY2026（截至 2026-03-31）M-PESA 交易 **46.41Bn 笔**、**41.68Trn KSh**、月活 **40.99Mn**，约 **1,472 笔/秒**；1 bp 的对账差异即 KShs 41.68 亿。任何「概率很小」的缺陷，在这个量级都是确定性发生。

作为最大客户，Safaricom 会把 NPS Act/Regs、POCAMLA、DPA、CBK 指引下的义务转成供应商合同义务（驻留、7 年记录、审计权、变更通知、分包批准、事件报告、BCP、认证、监管检查配合）。**供应商不直接持牌，但必须让持牌方可证明合规**【判断】。具体条款未公开，按【假设】处理，需商务/法务尽调。

#### 4.2.7 肯尼亚 AI/模型监管现状

- 【事实（检索）/判断】2026-12-28 在 CBK 站内检索未见 AI 监管指引或草案；现行支付规则无 AI/模型专门条款。
- 【事实】肯尼亚《National AI Strategy 2025–2030 Implementation Roadmap》（ICT 部，2025-12）第 130 页：「while specific AI regulations are still in development, existing laws such as the Data Protection Act and the Consumer Protection Act provide a foundational framework... Kenya does not have a comprehensive and specific regulatory framework for AI.」[K10]
- 结论【判断】：当前对 AI 的约束来自 **DPA（DPIA/跨境/泄露）、消费者保护法、外包与网络安全指引、合同**，而非专门 AI 规则。反欺诈/信用评分/客服 AI 仍须走 DPA s.31 DPIA（若构成高风险处理）；**每月跟踪 CBK 与 ICT 部**。【待核实】

#### 4.2.8 肯尼亚监管 → 门禁速查

| 义务 | 可执行判据 | 证据 | 阶段 |
|---|---|---|---|
| CBK 许可范围（NPS Act s.12/13） | 功能/局点→牌照/义务映射；发布前校验「功能在持牌范围」；授权 12 个月续期提醒 | 牌照、义务映射表、续期记录 | 需/设/发 |
| 审计轨迹（NPS Regs reg 29(1)(a)） | 每笔交易 origin→finality 可追溯、可重放；日志 append-only/WORM；端到端 trace ID | 交易 trace、日志完整性哈希、回放报告 | 设/开/运 |
| 记录 7 年（reg 29(1)(b)；POCAMLA s.46(4)） | WORM 存储；留存策略 ≥7 年；季度检索/哈希校验；到期前禁删；备份同策略 | 留存策略、检索记录、完整性校验 | 运/复 |
| 月报 10 天（reg 29(2)） | 自动生成交易量/金额/地理分布、欺诈/盗窃/抢劫、重大中断/安全漏洞、投诉报表；10 天内报送 | 月报、报送回执、取数日志 | 运 |
| 年度系统安全审计（reg 29(3)） | 每年 3 月底前完成独立 system security audit；整改闭环 | 审计报告、整改记录 | 复 |
| 网络安全事件 24h（CBK 2019 指引） | 事件分级；24h 内报 CBK（SWIPS/SIPS 2h）；季度报告；演练 | 事件时间线、CBK 回执、季度报告 | 运/复 |
| 泄露 72h/48h（DPA s.43） | 控制者 72h 报 ODPC；处理者 48h 报控制者；通知模板；演练 | 时间线、通知回执、演练报告 | 运/复 |
| 跨境（DPA s.48/49/50；Reg 40/41） | 数据分类 + 目的地白名单；DPIA/SCC/BCR/adequacy 证据；未批准跨境阻断；s.50 本地化开关 | DPIA、TIA、SCC/BCR、同意记录 | 设/运 |
| KYC/STR（POCAMLA s.44/45/46） | KYC/受益所有人/持续尽调不可跳过；筛查不可关闭；STR 2 天内；留存 7 年 | KYC 档案、筛查日志、STR 回执 | 需/运 |
| 交易限额（reg 43） | 个人 ≤KES 70,000；月度累计 ≤KES 1,000,000；可配置但不得超过监管上限 | 限额配置、超限拦截日志 | 设/运 |
| 外包（reg 23；CBK 指引） | 外包前 30 天通知；合同含 CBK 审计权/事件报告/退出；分包透明 | 通知回执、合同、供应商登记 | 设/运 |

**取证状态（必须随报告披露）**：

| 已核实到原文并摘录条款 | 仍待核实 |
|---|---|
| NPS Act s.2(iii)、s.12(1)、s.13(1)(6)、s.26(1)(2)、s.20/22/23/31；NPS Regs reg 23(2)(5)(c)、24、25(3)、29(1)(a)(b)、29(2)、29(3)、31、43(1)；DPA s.18、23、24、31、43、48、49、50；DPA 条例 LN 263/2021 reg 19/40/41/49/53；POCAMLA s.44(1)(2)(5)、45、45A、46(4)；CBK 指引 24h/2h/48h/30 天；CBK 名录 Safaricom | NPS Regs reg 12（客户登记）、reg 25(2)(c)（maker-checker）、reg 38–41（消费者保护）条款号已定位但未摘原文；NPS Act 2025 VASP 修订对 PSP 定义/数据条款的影响未分析；2026 年 CBK AI 监管草案（未检出）；Safaricom 供应商合同条款（未公开）；DPA「年度审计」（无此明文）；PAPSS 肯尼亚参与情况 |

### 4.3 多法域差异与局点合规配置包（jurisdiction profile）

**设计原则**：差异做「**局点 profile + 全局不变量**」，**不做代码分叉**：10–30 个局点、多版本并存、部分离线，「某国特例」极易侵蚀全局资金安全；资金语义不允许按局点配置，只有阈值、时限、名单、驻留区域可以。

| 维度 | 不可配置（全局不变量，代码/策略强制） | 可配置（profile 取值，受全局 floor/ceiling 约束） |
|---|---|---|
| 账本与资金 | 复式记账、分录平衡、余额非负（透支产品除外）、幂等、状态唯一单向、托管覆盖、实时记账、迁移前后总量相等 | 币种/小数位/舍入模式、费率与税费、限额、对账切日、透支开关 |
| KYC/AML | KYC 完成前不得开通交易（限额账户除外）；筛查不可关闭；名单版本可追溯 | KYC 分层、EDD 阈值、证件类型、本地核验商、名单集合 |
| 审计与留存 | append-only/WORM/哈希链；审计不可绕过；事件时钟不可停 | 留存年限（≥全局 floor，如 7 年）、审计频率、本地审计机构 |
| 数据与跨境 | 最小化、租户隔离、未批准不出域、密钥管理/轮换 | 驻留 region、备份/KMS region、目的地白名单、SCC/BCR/adequacy 机制 |
| 事件与报告 | 时钟从「发现」起算且不可停；PII/密钥不得入日志 | 通知时限（≤全局 ceiling）、模板、渠道、语言 |
| 发布与变更 | 审批绑定 commit；AI 不得自批；变更可追溯 | 审批人数（只能加严）、变更窗口、观察期、灰度比例 |
| AI 与模型 | 模型/提示/工具版本可追溯；高风险人工复核不可关闭 | 人工复核阈值（只能更严）、模型部署区域、评测集 |
| 外包与第三方 | 供应商登记、分包透明、审计权 | 审批流程、合同附件、通知渠道 |

**如何保证「局点可加严不可放宽」**：①**全局边界 + 方向语义**：`policy/global.yaml` 定义每项 floor/ceiling（留存 min、时限 max、地域 allowed、控制 required），避免「数值大就是严」的歧义；②**双层校验 + 有效值**：CI 用 JSON Schema + OPA/conftest 校验 profile，K8s 准入（Kyverno/Gatekeeper）运行期拒绝弱于 floor 的配置，`effective = strictest(global, profile)`，配置哈希入证据包；③**棘轮与例外**：floor 只能经变更控制提高，降低须合规负责人 + 局点 owner 双签；例外须 owner、理由、到期日、补偿控制，到期自动失效、禁止续期；④**漂移检测**：定期比对期望 profile / 运行配置 / 实际数据流，越界告警并阻断；⑤**禁止代码分叉**：业务代码不得出现 `if (country == ...)`，用 adapter/feature flag/配置驱动，架构测试（ArchUnit）禁止国家分支，CI 跑 profile 矩阵契约测试。

**配置变更就是合规变更**，必须走门禁与审计：

| 阶段 | 门禁/动作 | 证据 |
|---|---|---|
| 提出/评审 | GitOps PR；必填「监管依据/影响局点/生效日」；CODEOWNERS 合规+安全+局点 owner 双人；放宽类升级为 global 变更 | PR、监管依据、双签 |
| 校验/审批 | Schema/OPA/策略测试；diff 与影响分析；profile 矩阵测试；合规负责人签核；必要时法务意见 | 测试报告、审批单 |
| 发布 | 签名制品；灰度到单租户；观察窗；可回滚 | 部署记录、灰度指标 |
| 运行/复盘 | 准入控制、配置哈希、漂移检测、审计日志；季度再认证 | 运行时快照、告警、再认证报告 |

禁止直接改生产库/控制台；break-glass 必须审计并事后复核；客户/监管可查询「某局点某日有效配置」。

**新增一个局点要补什么**：①法律清单与牌照映射（监管机构、牌照、本地实体）；②数据地图与 DPIA（分类、驻留、跨境、DPO/登记）；③留存与记录要求（交易/KYC/审计/AI 日志）；④事件/泄露时限、渠道、模板；⑤AML/CFT（CDD、STR、制裁、留存）；⑥AI 分级与人工监督；⑦支付轨道/币种/语言/消费者保护（披露、费用、投诉）；⑧外包/第三方审批、安全认证、共享责任矩阵与合同附件；⑨profile conformance 测试矩阵、试点、签核、证据包、培训，并纳入月度跟踪。

**诚实的边界**：除肯尼亚外，本轮**多数法条原文未取得**（WAF/403/需 JS），已降级【待核实】，**profile v1 只能先覆盖肯尼亚**。现状如下：

| 区域 | 国家（公开名称，本轮未取得原文） | 状态 | 对 profile 的含义 |
|---|---|---|---|
| 非洲 | 坦桑尼亚、乌干达、卢旺达、尼日利亚、加纳、南非、埃及、埃塞俄比亚 | 名称/方向已知，条款号/留存/时限【待核实】 | 只能占位，不得写成判据；先补证再建 profile |
| 中亚 | 哈萨克斯坦、乌兹别克斯坦、吉尔吉斯斯坦、塔吉克斯坦 | 未取得原文；个人数据境内存储要求**待核实** | 若属实，需 per-region 驻留；跨境默认阻断 |
| 南美 | 巴西、哥伦比亚、秘鲁、智利、阿根廷、墨西哥 | 未取得原文；智利 21.719 生效日待核实 | 碎片化最高；同一功能许可/接口/通知差异最大 |

对未完成 profile 的局点，**禁止宣称合规**；只能以「待补证」状态上线，采取保守默认（未批准跨境默认阻断、留存取全局 floor 7 年、通知时钟取最严 ceiling），并需法务签核 + 高管例外批准。**不能把肯尼亚条款当其他国家条款**。【判断】

### 4.4 核心映射表：监管 → 门禁/证据

翻译四步：**拆要素**（主体/动作/对象/时限/证据）→ **变谓词**（「应留存」→「写入 WORM、留存 N 年、季度校验、到期前禁删」）→ **绑阶段与 owner**（需/设/开/测/发/运/复）→ **定证据与频率**。下表 18 行；A5 源文档 §7 为完整 35 行。

| # | 法域 | 来源 | 具体要求 | 翻译成门禁判据 | 证据 | 阶段 | 配置/强制 | 等级 |
|---|---|---|---|---|---|---|---|---|
| 1 | 肯尼亚 | NPS Act s.12/13 [K1,K2] | 未授权不得经营 PSP；开业前申请；授权 12 个月续期 | 义务台账：功能→牌照/义务映射；发布前校验「在持牌范围」；续期提醒 | 牌照、义务映射、续期记录 | 需/设/发 | 局点配置（义务清单）+ 全局模板 | 事实 |
| 2 | 肯尼亚 | NPS Regs reg 23(2)(5)(c)；CBK 指引 [K3,K11] | 外包前 30 天通知 CBK；合同含 CBK 审计权/事件报告/退出；外包商 48h 基准 | 供应商登记分级；合同强制条款检查；分包变更走审批；事件时钟 | 通知回执、合同、事件时间线 | 设/发/运 | 全局强制（合同模板）+ 局点配置 | 事实 |
| 3 | 肯尼亚 | DPA s.48/49/50；Reg 40/41 [K5,K6] | 跨境须适当保障/充分性/必要性/同意；敏感数据特别要求；s.50 可要求境内服务器 | 数据分类标签；目的地白名单；未批准跨境在 CI/运行期阻断；s.50 本地化开关；DPIA 存在性校验 | DPIA、TIA、SCC/BCR、同意记录、阻断日志 | 设/运 | 局点配置（白名单/驻留，可加严）+ 全局不变量（未批准不出域） | 事实 |
| 4 | 肯尼亚 | DPA s.43；POCAMLA s.44(2) [K5,K8] | 控制者 72h 报 ODPC；处理者 48h 报控制者；STR 怀疑后 2 天内报 FRC | 事件时钟从「发现」起算且不可停；控制者/处理者双时钟；通知模板；STR 时限；半年演练 | 时间线、通知回执、STR 回执、演练报告 | 运/复 | 局点配置（时限，可加严）+ 全局不变量（时钟不可停） | 事实 |
| 5 | 肯尼亚 | NPS Regs reg 29(1)(a)(b)、29(2)(3)；POCAMLA s.46(4)；NPS Act s.26 [K3,K8,K1] | 端到端 audit trail；记录 ≥7 年；月报 10 天内；年度 system security audit | WORM/append-only；trace_id 贯穿 origin→finality；留存 ≥7 年；季度可检索/哈希校验；到期前禁删；自动月报；年度独立审计 | 留存策略、哈希链、月报、审计报告 | 开发/运/复 | 全局不变量（不可篡改）+ 局点配置（年限 ≥floor） | 事实 |
| 6 | 肯尼亚 | POCAMLA s.45/45A；NPS Regs reg 31 [K8,K3] | 客户身份/受益所有人/持续尽调；高风险国家强化尽调；交易筛查 | 开户字段与验证不可跳过；筛查不可关闭；名单/EDD 规则版本化 | KYC 档案、筛查日志、规则版本 | 需/运 | 全局不变量（筛查不可关闭）+ 局点配置（阈值/名单） | 事实 |
| 7 | 肯尼亚 | NPS Regs reg 43(1) [K3] | 个人交易 ≤KES 70,000；月度累计充值 ≤KES 1,000,000 | 限额前置且原子；并发超限测试；超限拦截日志；配置不得超过监管上限 | 限额配置、超限拦截日志、属性测试报告 | 设/运 | 全局下限 + 局点配置（只能更严） | 事实 |
| 8 | 肯尼亚 | CBK 授权名录 [K13] | Safaricom 为 E-money issuer（2016-01-01 首授） | 客户 profile：驻留锁定、变更通知 SLA、审计接口、7 年记录 | 驻留证明、通知记录、审计日志 | 设/发/运 | 局点配置（客户特定） | 事实/判断 |
| 9 | 肯尼亚 | DPA s.18/23/24/31 [K5] | 控制者/处理者登记；Commissioner 定期审计；DPO；高风险处理前 DPIA | 登记号与 DPO 记录校验；DPIA 触发检查门禁；审计配合 runbook | 登记证、DPO 任命、DPIA | 需/设/复 | 局点配置（DPO/登记）+ 全局模板（DPIA 方法） | 事实 |
| 10 | 全球（移动货币） | GSMA Principles [G1] | 1.1.1 托管覆盖；1.2.1 实时借贷记；1.2.2 定期对账；2.5.2–2.5.4 限额/阻断/筛查；3.3.2 代理担责 | 日终托管对账门禁；实时记账；对账闭合；限额前置；筛查；代理合同与代理端审计 | 托管对账、记账日志、对账报告、筛查日志、代理合同 | 设/开发/测/运 | 全局不变量 | 事实·Lead核实 |
| 11 | 全球 | FATF R.10/11/16/20 [转述] | CDD；记录 ≥5 年；旅行规则；STR | KYC 不可跳过；留存 ≥5 年（被肯尼亚 7 年覆盖）；转账报文含发起/受益信息 | KYC、报文样例、STR | 需/运 | 全局不变量 | 转述 |
| 12 | 欧盟 | AI Act Annex III 5(b) [E1,E2] | 信用评估高风险（反欺诈例外）；高风险义务；Annex III 2027-12-02 | 用途分级并记录「反欺诈例外」理由；模型卡/数据卡；人工复核不可关闭；日志；post-market | 模型卡、测试、QMS、日志 | 设/开发/测/发/运 | 全局模板 + 局点适用性 | 事实 |
| 13 | 美国 | SR 26-2 [U1,U2] | 模型风险管理；>$30B；GenAI/Agent 不在范围；非强制 | 模型清单、独立验证、持续监控、年度复评；GenAI/Agent 自建平行治理 | 模型清单、验证、监控、治理政策 | 设/运/复 | 全局模板 | 事实 |
| 14 | 中国 | NFRA 金发〔2026〕8 号 [转述·PPT] | 全生命周期、五维分级、人工监督、日志、算法审计 | AI 清单/分级；高风险审批；人工监督；算法审计（仅作模板） | 分级表、审批、日志 | 需/设/运/复 | 全局模板 | 转述·PPT |
| 15 | 欧盟 | CRA [C1,C2] | 2024-12-10 生效；报告义务 2026-09-11；主要义务 2027-12-11；24h/72h/14 天；SBOM | SBOM 门禁；漏洞 SLA；报告时钟；支持期声明 | SBOM、报告回执 | 开发/发/运 | 全局强制（若 EU 销售） | 事实 |
| 16 | 欧盟 | DORA [D1] | 2025-01-17 适用；ICT 风险、事件报告、TLPT、第三方 | ICT 风险登记；事件报告；年度演练；供应商登记 | 登记、报告、演练 | 设/运/复 | 局点配置（EU 客户） | 事实 |
| 17 | 全球 | ISO 25010/25059/29119；SOC 2 Type II；ISO 27001 [转述] | 质量模型；控制审计；ISMS | NFR 可测；覆盖/变异；控制证据；审计窗口 | NFR、测试、SOC2、证书 | 需/设/测/运/复 | 全局强制（ToB 合同） | 转述 |
| 18 | 哈萨克斯坦 | 支付法；个人数据法 [待核实] | 支付许可；个人数据境内存储（待核实） | region=KZ；跨境默认阻断；本地 KMS/备份 | 驻留证明、DPIA | 设/运 | 局点配置（驻留）+ 全局不变量（未批准不出域） | 待核实 |

**两个翻译示例（条文 → 判据，不是复述）**：

| 条文 | 可执行判据 | 证据 | 频率 |
|---|---|---|---|
| 「记录至少 7 年」（reg 29(1)(b)；POCAMLA s.46(4)） | 日志写入 WORM/不可篡改存储；留存策略由 profile 配置且 ≥全局 floor（7 年）；到期前禁止删除；备份副本同策略；每季度可检索校验 | 存储策略、完整性哈希、检索导出记录 | 每季度自动校验 |
| 「accurate and fully accessible audit trail ... from origin ... to finality」（reg 29(1)(a)） | 每笔交易生成 trace_id，贯穿请求/分录/消息/回调/结算；append-only + 哈希链；可按 trace 重放到终态；发现断链即阻断发布并告警 | 交易 trace、链校验报告、回放报告 | 每发布 + 每日 |

### 4.5 ToB 供应商的三项合规能力

核心表述：**「我们不持牌，但我们持有证据（we don't hold the license, we hold the evidence）」**。监管责任始终在持牌运营商；供应商的责任是**让运营商能履行责任**。具体五条【判断】：①**控制可配置**（限额/费用/汇率/KYC 规则按法域配置，变更留痕可回滚）；②**证据可导出**（对账、审计日志、模型卡、测试、演练、事件时间线按监管格式导出）；③**变更可审计**（版本/配置/模型/提示/工具调用全链路 trace，每次发布生成证据包）；④**故障可隔离**（多租户/局点隔离、离线 store-and-forward、降级不丢账）；⑤**责任可界定**（合同明确 SLA/RTO/RPO、通知时限、审计权、驻留、退出）。

**审计证据包（Audit Evidence Pack）**：证据账本按发布/事件/季度自动生成，哈希链 + WORM + 版本化，每条证据映射到控制 ID 与监管条款（NPS Regs reg 29、DPA s.43、POCAMLA s.44/46）。发布证据含 SBOM、provenance、测试报告、SAST/DAST、审批记录、配置哈希、模型卡、DPIA、驻留声明、留存策略快照；事件证据含时间线、影响范围、通知回执（ODPC/CBK/客户）、RCA、整改；季度证据含访问复核、留存完整性校验、备份恢复与 BCP 演练、漏洞 SLA、月报与年度 system security audit。客户/监管可在 **24 小时内**导出「监管就绪包」；独立 attestation 用 SOC 2 Type II、ISO 27001、ISO 42001、PCI DSS。**门禁**：证据完整性检查不通过不得发布，**证据缺失视为门禁失败**。

**共享责任矩阵（按局点版本化，写入合同附件，每年复核）**：

| 控制域 | 供应商（我们） | 持牌运营方/客户 | 云商/本地伙伴 | 关键证据 |
|---|---|---|---|---|
| 应用安全与 SDLC | 负责 | 监督/验收 | 基础设施 | SBOM、扫描、评审 |
| 数据驻留与加密 | 提供能力/证明 | 选择 region/承担合规 | 区域基础设施 | 驻留声明、KMS 配置 |
| KYC/CDD | 提供工作流/证据 | 决定政策/承担结果 | 本地核验商 | KYC 档案、审计 |
| 制裁筛查 | 提供引擎/名单机制 | 配置名单/处置 | 名单数据商 | 筛查日志、处置记录 |
| 监管报告 | 提供数据/接口 | 提交/签核 | — | 报告回执 |
| 事件响应 | 平台侧处置 | 客户/监管沟通 | 基础设施 | 时间线、通知回执 |
| 审计权/监管检查 | 配合/提供证据 | 主责 | 配合 | 审计日志、访问记录 |

**客户可验证性**：①信任门户（控制映射、认证证书、渗透摘要、SBOM 查询、漏洞披露、状态页）；②合同审计权 + 远程/现场审计支持 + 监管访问 runbook；③**证据 API** 按控制 ID/时间/局点拉取，只读且留痕；④数据主权（驻留声明、客户自管密钥可选、跨境审批、删除/导出证明、DPA s.50 开关）；⑤联合验证（联合演练、联合红队、客户参与评测集签认）；⑥透明沟通（事件/变更/分包变更通知、SLA/SLO 报告）；⑦**监管变更管理**：月度 horizon scanning → 影响评估 → profile 更新 → 客户通知 → 证据更新；季度合规评审；年度外部审计。

**离线局点的证据**：本地签名 + 异步补传 + 时间同步与防篡改；证据包随「信任包」分发（策略、规则库、漏洞库快照、SBOM、评测集，全部签名），缺任一项门禁只能降级为人工检查。**证书≠合规**：GSMA/ISO 证书是周期性、范围有限的，监管责任与持续证据不能外包。

### 4.6 AI 治理监管：方法论借鉴还是合规义务

| 框架 | 性质/适用范围 | 对供应商（我们） | 对持牌运营商 |
|---|---|---|---|
| 美联储 SR 26-2（2026-04-17） | 美联储+OCC+FDIC 指引；>$30B；取代 SR 11-7/21-8；**脚注 3 排除 GenAI/Agent**；原文「does not set forth enforceable standards or prescriptive requirements」[U1,U2] | 方法论借鉴：模型清单、独立验证、持续监控、「有效挑战」；客户合同可引用 | 若受美联储监管属监管预期，非法律 |
| EU AI Act | 法规；Annex III 5(b) 信用评估高风险且**有反欺诈例外**；Annex III 2027-12-02、Annex I 2028-08-02（Art. 113(c)）；Art 50 透明度自 2026-08-02 | 若在 EU 投放可能为 provider；否则基准/合同 | 若为 deployer 且在范围，属法律义务 |
| 中国 NFRA 金发〔2026〕8 号 | 中国金融监管文件；**仅见 PPT，未独立核实** | 客户要求/模板 | 中国境内合规义务 |
| 中国信通院《驾驭工程》L1–L5 | 成熟度模型；**仅见 PPT，未独立核实** | 仅借用级别命名，非监管 | 非监管 |
| NIST AI RMF / AI 600-1；ISO/IEC 42001 | 自愿/可认证 | 治理基线；**认证≠合规** | 方法论 |
| DORA / CRA | EU 法规；DORA 2025-01-17 适用；CRA 2024-12-10 生效，**报告义务 2026-09-11 起**（早于主要义务 15 个月），主要义务 2027-12-11 起 [C1,C2,D1] | 合同传导（EU 客户）；CRA 报告时钟已生效（24h/72h/14 天），事件/漏洞报告须先于产品合规就绪 | 若为 EU 金融实体/制造商 |
| 肯尼亚 AI | 无专门 AI 法；AI 战略称仍在制定 [K10]；DPA/消费者保护/外包指引约束 | DPA 处理者义务 + 合同 | DPA 控制者义务 |

**结论【判断】**：

1. **客户在非洲/中亚/南美，这些多为方法论参照而非合规义务。** SR 26-2 自述非强制且排除 GenAI/Agent；EU AI Act 只在 EU 投放/使用时才有法律义务（除非客户合同传导）；NFRA 8 号与 CAICT L1–L5 仅见 PPT，**不得作为设计依据**（标【转述·PPT】）；DORA/CRA 仅在 EU 客户/市场场景适用。
2. **GenAI 与 Agent 监管留白，意味着我方必须自建平行治理。** SR 26-2 脚注 3 明确「Generative AI and agentic AI models are novel and rapidly evolving. As such, they are not within the scope of this guidance.」；EU AI Act 只覆盖特定用途，没有任何监管给出「AI 编码 Agent 的审批档位、批准效力、自动降级」的答案。**第 6 章的 R0–R6、四维审批矩阵、自动降级机制是自建内部标准，不是「借鉴监管」**，应形成政策文件并向客户披露。
3. **留白不等于豁免。** DPA（DPIA、跨境、泄露）、消费者保护、外包/网络安全指引与合同仍适用；「反欺诈例外」也不是降低控制的理由——GSMA 2.5、POCAMLA reg 31 仍要求筛查与监控。
4. **可用的映射**：把内部 AI 治理映射到 NIST AI RMF 与 ISO/IEC 42001 作为客户保证材料，但**不做合规认证承诺**；若向 EU 银行交付，需法务按 provider/deployer 重新判定。

**关于 Reg (EU) 2026/1744**：推迟日期 2027-12-02 / 2028-08-02 已由实施时间线核实【事实·Lead核实】；但承载推迟的修订文件编号本轮未在 EUR-Lex 取得原文（EUR-Lex 需 JS），**编号标【待核实】，不得当作已核实的法规引用**。

## 6. AI 时代的看护：可控自治

本章回答两个问题：AI（编码助手与 Agent）能自主到什么程度；靠什么保证。核心三句：**权限跟目录风险走，不跟 Agent 能力走**；**审批档位是四维函数**；**收紧自动、放宽人工**。终点不是「无人」，而是「可控自治」——自治等级越高，门禁、证据与审计要求越强，且最高级别由风险封顶。

### 6.1 目录分级策略

Anthropic 自报约 90% 的 Claude Code 代码由 Claude 编写、monorepo 单日合并从 5 月约 2,500 次增至 9 月 30,000+ 次【自报】——人类评审注意力无法按「逐行读」分配，只能按风险分级：

| 类别 | 示例 | AI 权限 | 合入条件 | 验证要求 |
|---|---|---|---|---|
| 资金核心 | 账本/记账/余额/费用/结算/对账/幂等/限额 | 起草；**禁直合**；只读诊断 | 2 人（含非作者）；变更窗口；结账冻结 | 差分/逐笔对账/不变量/并发/脱敏回放 |
| 账务周边 | KYC/限额配置（非资金）/客户资料/账单/通知 | 起草；可主导 | 1 人（非作者）；客户/合规表述加签 | 契约/关键 E2E/SAST/SCA/灰度 |
| 普通业务 | 非核心服务/只读后台/报表/开发工具 | 可主导；可自动合并 | 0–1 人，按风险评分 | 单测/集成/SCA/SBOM/错误预算 |
| 文档与测试 | 文档/注释/用例/夹具/mock 数据 | 可主导；自动合并 | 0 人；1% 抽检 | lint/链接/密钥/测试资产过滤器 |
| 平台/数据/模型 | IaC/迁移/生产运维/模型/规则/提示/Skill | 起草；dry-run；只读诊断 | 2 人（DBA/on-call+owner；模型+MRM） | 锁分析/回滚/prod-like dry-run/eval/红队 |

**配套规则**：变更定级由分类器/规则决定，**不由作者自报**；资金核心目录在结账窗口冻结；新目录前 3 次变更强制人工 Gate；AI 不得评审/批准自己生成的变更；每个变更带 provenance（人/AI/agent、模型版本、会话 trace ID）。

### 6.2 四维风险矩阵 × 自治级别

**审批档位 = f(变更风险 R0–R6, 作者信任名单, 路径敏感度, 是否 agent 生成)**。A7 的矩阵原本只按变更定级，A2 依据 Anthropic 原文补上作者信任维度：「Only trusted authors get the lighter paths, mostly the team that owns it. Everyone else needs a second person to approve.」且「sensitive 路径与任何 CI workflow 文件总是需要人」【自报】。钱包必须采纳四维，否则「小改动」会成为绕过资金门禁的通道。

| 风险级 | 对象 | 最高自治 | Agent 可做 | 人必须做 | 门禁要点 |
|---|---|---|---|---|---|
| R0 文档与测试 | 文档/注释/用例/夹具/mock | L5 | 自主编辑/提交/合并；生成测试 | 1% 抽检；客户/监管表述签认 | lint/密钥/许可证；测试资产过滤器 |
| R1 非核心服务 | 内部工具/只读后台/报表/开发平台 | L5 | 实现/评审/合并/灰度/自动回滚 | owner 周抽检；架构变更人工 | 单测/集成/SAST/SCA/SBOM/签名/错误预算 |
| R2 核心周边 | 通知/KYC/限额配置（非资金）/客户资料/账单 | L4 | 实现/评审/提合；1 人批准后可合 | 1 人（非作者）；客户/合规加签 | 契约/集成/E2E/SAST/SCA/灰度/SLO |
| R3 核心账务 | 账本/记账/余额/费用/结算/对账/幂等/限额 | L3 | 起草/生成测试/跑验证；**禁直合** | 2 人（owner+账务/财务，含非作者）；窗口；结账冻结 | 差分/逐笔对账/不变量/幂等并发/脱敏回放/对账差异门禁 |
| R4 数据库变更 | schema/migration/backfill/索引/分区/数据修正 | L3 | 起草 migration+rollback+dry-run+锁分析；**禁直跑** | 2 人（DBA+owner）；数据修正双人复核 | migration lint/向后兼容/锁与行数/prod-like dry-run/备份回滚 |
| R5 生产运维 | 部署/扩缩容/重启/flag/密钥轮换/事故处置 | 只读 L4；写 L2 | 诊断/RCA/建议/dry-run/只读；写逐次批准 | on-call/事故指挥批准写；break-glass 双人；事后复核 | 变更单/SLO/错误预算/灰度/blast radius/全量审计/回滚 |
| R6 模型·规则·提示·Skill | 反欺诈阈值/评分卡/提示/工具定义/知识库/评测集 | L3 | 起草/跑 eval/红队/提阈值变更；**禁直发** | 2 人（owner+MRM；信用/欺诈加合规）；高风险 AI 治理委员会 | golden set/红队/漂移/公平性/可解释性/影子/金丝雀/回滚 |

**作者信任名单的治理**：名单项必须有 owner、有效期（到期复审）、变更记录；**新作者、外包、代理、第三方集成默认走更严路径**；**不能因为「变更小」自动放行**——定级看变更与路径，不看行数；敏感路径与 CI workflow 文件永远需要人。

**三条硬规则（可直接采纳，但须政策文件 + 分支保护双强制）**：「An agent's approval never counts as a person's, either.」；「An approval covers one specific commit.」新 commit 使旧批准失效，merge queue 重跑门禁；「the person directing the agent counts as one of the required reviewers」——资金路径上指挥 Agent 的人就是具名责任人，不能以「是 AI 写的」免责【自报】。**注意**：这是 Claude Code 团队内部流程，不是产品默认——Claude Approvals 允许配置 bot 批准计入 GitHub 分支规则，因此必须**同时**在策略文件与分支保护层强制，不能假设工具默认安全【事实·Lead核实】。

**永久不放开**：R3 直合、R4 直跑、R5 无人写、R6 无人发布；L4/L5 只给 R0/R1；Agent 不作 R3+ 审批人；资金类结论不由 LLM-as-judge 终裁。

### 6.3 升降级机制：自动降级、不可否决

| 晋升 | 最短观察 | 最少变更 | 硬条件 | 提议 / 批准 |
|---|---|---|---|---|
| L1→L2 | 1 个月 | ≥20 | 0 起 P0/P1；沙箱/预算/审计/关停演练 | owner+质量看护人提议；QE/安全批准 |
| L2→L3 | 3 个月 | ≥100 | 0 资金类逃逸；门禁反证通过；证据 ≥99%；回滚演练 | owner+质量看护人提议；QE/安全负责人批准 |
| L3→L4 | 6 个月 | ≥300 | 0 资金类逃逸；独立评估 Agent；误拦 <5%；例外 0 过期；红队；自动回滚 | 质量看护人+owner 提议；AI 治理委员会批准 |
| L4→L5 | 12 个月 | ≥1,000 | 0 资金类逃逸；外部审计；董事会批准；仅 R0/R1 | 质量看护人提议；董事会风险委员会批准 |

**提议≠批准**：质量看护人有否决权；按目录/风险级逐块升级，不做「全平台一次性放权」。升级考察的是**结果证据**，不是 AI 使用率或 Agent 一次通过率。

**降级必须自动，且不可否决**。触发条件【判断】：资金类逃逸、重复扣款、对账差异超阈、越权写、门禁绕过、门禁反证失败、R3+ 证据缺失、审批异常（如批准人非人类、批准绑定失效）。机制：**事件总线 → 策略引擎 → 自动写签名自治配置（不可否决）→ 通知 → 冻结晋升 6 个月 → 恢复需 RCA + 再演练 + 委员会批准**。局部降级（目录/团队/局点），平台级事件可全局降级；季度审议**只决定「恢复/晋升」**，不决定「是否降级」。原则是**收紧自动、放宽人工**：让系统在指标恶化时自己踩刹车，而不是等人开会。

**必须注明：这超越 Anthropic 现行做法。** Anthropic 官方博客自陈：「We don't yet have circuit breakers that tighten approval when those numbers move; engineers here want them before more code moves to zero-human merges.」【自报】即目前没有「指标恶化→自动收紧审批」的熔断器。我方这套机制是**针对钱包资金风险自建**，不能说成「借鉴 Anthropic」。

**永久不放开（重申）**：R3 直合、R4 直跑、R5 无人写、R6 无人发布——无论自治等级多高、指标多好，这四条都不解除。

### 6.4 独立验证的具体形态

**执行与评估分离**（核心原则：写代码的 Agent 不写放行结论；评估只看 Spec 与产物）：

| 维度 | 执行 Agent | 评估 Agent | 证据 |
|---|---|---|---|
| 上下文 | 作者会话、仓库、历史 | 全新上下文；不读作者记忆/自述 | 评估会话 ID、输入清单 |
| 模型 | 作者模型 | 不同家族/版本；可多模型 panel | 模型/版本、随机化顺序 |
| 规则库 | 作者团队工具 | QE/安全持有、签名、版本化 | 规则 ID、版本、签名 |
| 凭据 | 写权限（受沙箱限制） | 只读；无合并/发布/批准权 | 权限矩阵、访问日志 |
| 输入 | 需求、代码、测试 | **仅 Spec + 产物**（diff/测试/SBOM/trace） | 输入包哈希 |
| 输出 | 代码/PR | 签名报告：规则命中、证据哈希、置信度、未决项 | 报告签名、哈希链 |
| 审计 | 会话 trace | 评估日志、规则版本、人工复核 | 追加写账本 |

**对抗审查与变异测试**：跨模型互审（至少两个模型家族；同供应商须不同版本 + 独立规则库）；按变更行计算变异得分并设阈值阻断（建议 R3 ≥80%、R2 ≥70%、R1 ≥60%，按钱包基线校准）；红队 Agent 找反例；属性测试/差分 fuzz；多 Agent 交叉验证（Anthropic 让其他 Agent 先验证发现、多个 Agent 同时找 bug、投票后才发布【自报】）。

**反「假通过」清单**（门禁必须能识破这些形态）：

| 假通过形态 | 检测/门禁 |
|---|---|
| 空断言 / 只断言非空 | 变异测试、断言 linter、评审清单 |
| mock 失效 / 漂移 | 契约测试、mock schema 校验、定期与真实 stub 对账 |
| 失败自动重试掩盖 | 统计重试次数，>N 即失败；flaky 隔离 |
| 连真服务 / 共享环境 | 网络策略、测试替身、环境隔离、外呼检测 |
| 漏业务顺序与边界 | 状态机测试、顺序/边界矩阵 |
| 返回值对但走降级分支 | 关键日志断言、分支覆盖、故障注入、断言 fallback |
| 时区/币种/舍入/精度/幂等键碰撞 | 属性测试、币种矩阵、outbox/对账、重放测试 |

**LLM-as-judge 的边界**：只做筛查、分诊、回归信号、评审草案、聚类；**不做资金/信用/监管结论的最终裁决**。已知偏差包括位置偏差、冗长偏差、自我偏好【事实：Zheng 2023、Wang 2024、Panickssery 2024】；缓解用随机化顺序、长度归一化、跨模型 panel、多评审共识、人工校准、优先代码/规则 grader。**评估输出是证据之一，不是放行本身**；高风险最终放行用「人工复核 + 自动评测」双轨。

**形式化验证的边界**：只对少数关键不变量（余额非负、分录守恒、幂等、状态机合法迁移、不重复扣款、限额不被绕过）；放在设计阶段与 R3 门禁，方法用 TLA+/P、模型检查、属性测试、确定性回放，不求 UI/CRUD 全代码覆盖。原因：Spec 成本高、环境假设难穷尽、技能稀缺；AWS 2026 评估亦指出公开案例有选择性/幸存者偏差，不支持「全组织普遍适用」【事实】。它不替代测试、对账与人工审批，是 R3 的「第三只眼」。

**门禁自身健康度**：每季度「删断言、断依赖、绕过 mock、注入故障」做**反证**，预期拦截率 100%，失败即修并开事故；误拦率 <5%，样本回流规则/阈值；例外须有 owner、理由、到期日、补偿控制，到期自动失效。

### 6.5 Quality for AI：钱包里的 AI 功能

| 功能 | 主要风险 | 上线门禁 | 在线监控 | 人在环 | 监管参照 |
|---|---|---|---|---|---|
| 反欺诈/风控 | 误杀致排斥；漏判；漂移；歧视 | 独立验证；回测；分客群 golden set；公平性；影子；红队 | 召回/误杀；漂移；欺诈损失；申诉 | 高风险人工复核；申诉；阈值审批 | SR 26-2（方法论）；EU AI Act **反欺诈例外**；NIST；GSMA 2.5 |
| 信用评分（纳米贷/BNPL） | 歧视/代理变量；过度负债；拒绝理由不透明；漂移 | 独立验证；差异化影响；可解释与拒绝理由；人工信贷委员会；影子 | 通过率；违约/逾期；漂移；投诉 | 信贷分析员复核；申诉；人工终审 | EU AI Act Annex III 5(b) 高风险（反欺诈例外）；SR 26-2；当地数字信贷/消费者保护 |
| 多语言客服 | 幻觉/错误费率；注入；泄露；语言质量；无法升级 | 分语言 golden set；红队；RAG 忠实度；工具只读；人工转接；透明度告知 | 解决率；错答率；转人工率；PII 泄露；漂移 | 争议/投诉人工；抽检；禁资金操作 | EU AI Act Art 50（2026-08-02）；数据保护；消费者保护 |
| 异常检测/AIOps | 误报；漏报；自动修复爆炸半径；告警疲劳 | 历史事故回放；precision/recall；dry-run；只读优先；runbook 审批 | MTTD/MTTR；误报；动作成功率；回滚 | on-call 批准写；break-glass | DORA（若欧盟）；运营韧性；内控 |

**EU AI Act 反欺诈例外对分级的影响（必须保留）**：Annex III 5(b) 原文为「AI systems intended to be used to evaluate the creditworthiness of natural persons or establish their credit score, **with the exception of AI systems used for the purpose of detecting financial fraud**」【事实·Lead核实】。含义：①信用评分（若在 EU 投放/使用）落入高风险，义务更重；②反欺诈用途不在该高风险条目内，义务较轻；③**例外必须记录理由**——在模型卡/用途登记中写明「用途=欺诈检测」及证据，防止用例外标签规避信用评分义务；④对非洲/中亚/南美局点，EU AI Act 不适用，此区分是**方法论参照**；⑤**例外不降低我方标准**：GSMA 2.5.2–2.5.4、POCAMLA reg 31 仍要求限额、阻断、筛查与监控，反欺诈模型仍走 R6 门禁。

**评测集（golden set）**：按风险/任务/语言/客群/渠道分层；版本化（hash、签名、变更日志）；SME/母语者复核；定期污染检查（去重、n-gram、canary、重采）；业务/模型风险/合规共同签认。**低资源语言必须按语言分层、由母语者标注，不得用英文集翻译替代**：Global MMLU 显示机器翻译英文集引入语言偏差与文化假设（42 语种，文化敏感子集改变排名）【事实】；IrokoBench 用人工翻译的 17 种低资源非洲语言，显示高低资源差距显著【事实】。钱包场景至少覆盖 Swahili、Hausa、Yoruba、Igbo、Amharic、代码切换、低识字、功能机/离线、本地币种与舍入、代理/商户语言、本地诈骗脚本【假设】。评测集不得由模型供应商单方提供且永不更新。

**红队**：覆盖**直接注入与间接注入**（AgentDojo、InjecAgent【事实】）；工具描述投毒/README/MCP rug-pull；跨会话记忆污染；越权（LLM06）；数据外泄；无界消耗（LLM10）；向量（LLM08）。Anthropic 自报单次攻击成功率 0.1%、100 次自适应后 5%–6%【自报】——说明概率防御有非零漏检，必须叠加确定性限额、沙箱、出口控制、凭据隔离与人工批准。频率：R6 上线前、面向客户 AI 每季度、模型/提示/工具变更后、事故后。

**模型/提示/工具/知识库的变更管理**：模型版本、提示哈希、工具 schema/描述哈希、知识库快照/嵌入版本都是变更对象，须签名、变更日志、owner、回滚版本；**提示变更也是变更**，走 R6 门禁（评审、eval 回归、影子/金丝雀、回滚），禁止「prompt 热修」；工具描述固定哈希、MCP 白名单、描述变更阻断（防 rug-pull）；知识库做来源/刷新/投毒检查/访问控制。

---

**第 4、6 章一手来源（按引用键）**

| 键 | 来源 | URL |
|---|---|---|
| K1 | 肯尼亚 NPS Act 2011（CBK PDF） | https://centralbank.go.ke/wp-content/uploads/media/NATIONAL-PAYMENT-SYSTEM-ACT-No-39-of-2011-21.pdf |
| K2 | 肯尼亚 NPS Act（Kenya Law 现行版） | https://new.kenyalaw.org/akn/ke/act/2011/39/eng@2025-11-04 |
| K3 | 肯尼亚 NPS Regulations 2014（CBK PDF） | https://centralbank.go.ke/wp-content/uploads/media/NPSRegulationsNew2014-1.pdf |
| K4 | 肯尼亚 NPS Regulations（Kenya Law） | https://new.kenyalaw.org/akn/ke/act/ln/2014/109/eng@2022-12-31 |
| K5 | 肯尼亚 Data Protection Act 2019（Kenya Law） | https://new.kenyalaw.org/akn/ke/act/2019/24/eng@2022-12-31 |
| K6 | 肯尼亚 DPA (General) Regulations 2021 | https://new.kenyalaw.org/akn/ke/act/ln/2021/263/eng@2022-12-31 |
| K7 | 肯尼亚 Data Protection 立法索引 | https://new.kenyalaw.org/legislation/?q=Data+Protection+Act |
| K8 | 肯尼亚 POCAMLA 2009（FRC PDF，Revised 2023） | https://www.frc.go.ke/sites/default/files/documents/Revised-2023-Proceeds-of-Crime-and-Anti-Money-Laundering-Act-9-of-2009.pdf |
| K9 | 肯尼亚 POCAMLA Regulations 2023（LN 153/2023） | https://www.frc.go.ke/sites/default/files/documents/L.-N.-153-POCAMLA.pdf |
| K10 | 肯尼亚 National AI Strategy 2025–2030 Implementation Roadmap | https://www.ict.go.ke/sites/default/files/2025-12/Kenya%20National%20AI%20Strategy%202025-2030%20Implementation%20Roadmap.pdf |
| K11 | CBK Guideline on Cybersecurity for PSPs（2019-07） | https://centralbank.go.ke/wp-content/uploads/media/GuidelinesonCybersecurityforPSPs.pdf |
| K12 | CBK Procedures for Authorization of PSPs | https://centralbank.go.ke/wp-content/uploads/media/Procedures-for-Authorization-of-Payment-Service-Providers.pdf |
| K13 | CBK Directory of Authorized PSPs（2026-12-17） | https://centralbank.go.ke/wp-content/uploads/page/Directory-of-Authorized-Payment-Service-Providers-December-17-2026.pdf |
| G1 | GSMA Mobile Money Certification Principles（© 2019） | https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf |
| G2 | GSMA Mobile Money Certification 名单 | https://gsmamobilemoneycertification.com/certified-mmps/ |
| U1 | 美联储 SR 26-2 封面信（2026-04-17） | https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm |
| U2 | 美联储 SR 26-2 正文附件 | https://www.federalreserve.gov/supervisionreg/srletters/SR2602a1.pdf |
| E1 | EU AI Act Annex III | https://artificialintelligenceact.eu/annex/3/ |
| E2 | EU AI Act 实施时间线 | https://artificialintelligenceact.eu/implementation-timeline/ |
| C1 | EU Cyber Resilience Act（Commission） | https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act |
| C2 | EU CRA reporting（Commission） | https://digital-strategy.ec.europa.eu/en/policies/cra-reporting |
| D1 | DORA（EIOPA） | https://www.eiopa.europa.eu/digital-operational-resilience-act-dora_en |
| A1 | Anthropic：How the Claude Code team does code review（2026-10-15） | https://claude.dev/blog/solving-code-review-at-anthropic/ |
| A2 | Claude Approvals 文档 | https://docs.claude.com/en/docs/claude-code/approvals |
| S1 | Safaricom FY2026 Earnings Booklet | https://www.safaricom.co.ke/images/Downloads/FY26-Earnings-Booklet-2026-7th-May-2026.pdf |
| N1 | NIST AI RMF 1.0 | https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf |
| N2 | NIST AI 600-1 | https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf |
| M1 | METR RCT（2025-07） | https://metr.org/blog/2025-07-10-early-2025-ai-experienced-os-dev-study/ |
| I1 | IrokoBench | https://aclanthology.org/2025.naacl-long.139/ |
| I2 | Global MMLU | https://aclanthology.org/2025.acl-long.919/ |
| P1 | AgentDojo | https://arxiv.org/abs/2406.13352 |
| P2 | InjecAgent | https://arxiv.org/abs/2403.02691 |








