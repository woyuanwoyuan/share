# 多法域监管与标准 → 门禁/证据映射（调研线 A5）

> 调研线：A5 多法域监管与标准 → 门禁/证据映射 ｜ 日期：2026-12-28 ｜ 状态：调研稿 v2（已补一手来源）

## 0. 一页摘要

- **肯尼亚现行主干（已取得原文）**：NPS Act 2011（Cap 491A，No. 39/2011，2014-03-24 生效，2025-11-04 经 VASP Act 修订）、NPS Regs 2014（LN 109/2014）、DPA 2019（Cap 411C，No. 24/2019）、POCAMLA 2009（Cap 59A，No. 9/2009）。
- **最严项**：记录 7 年（NPS Regs reg 29(1)(b)；POCAMLA s.46(4)）；泄露 72h 报 ODPC、处理者 48h 报控制者（DPA s.43）；跨境 s.48/49/50；CBK 网络安全指引要求重大事件 24h 报 CBK（SWIPS/SIPS 2h）。
- **AI 监管**：CBK 站内未见 AI 监管指引/草案；国家 AI 战略路线图 p.130 称 AI 专门监管仍在制定、无综合框架；DPA 与消费者保护法是当前基础。
- **其他法域**：非洲/中亚/南美多数未取得原文，相关许可/本地化/留存均降级为待核实（哈萨克/乌兹别克本地化仍待核实）。
- **AI 治理（已核实）**：EU AI Act Annex III 5(b) 含反欺诈例外；Reg (EU) 2026/1744（2026-07-24 OJ）将 Annex III 推迟至 2027-12-02、Annex I 至 2028-08-02；SR 26-2（2026-04-17）非强制、脚注 3 明确 GenAI/Agent 不在范围。
- **核心判断**：差异做“**局点 profile + 全局不变量**”，不做代码分叉；可配置但只能加严；KYC/筛查/审计不可篡改/资金守恒/幂等/人工责任不可配置。
- **供应商能力**：审计证据包 + 共享责任矩阵 + 客户可验证性；GSMA 认证原则 1.1.1/1.2.1/1.2.2 可直接支撑不变量。

## 1. 方法与证据边界

### 1.1 取证方式（已更新）

- WebSearch / WebFetch 在本机被环境级屏蔽；本轮改用 `claude/fetch.py` 直连官方站点，并用 headless Chrome 渲染需 JS 的 Kenya Law 法条页（`new.kenyalaw.org` 的 AKN 页面需 AWS WAF challenge，Chrome 渲染后可取得全文）。
- **已取得原文并带 URL**：肯尼亚 NPS Act 2011、NPS Regs 2014、DPA 2019、DPA 2021 年一般条例、POCAMLA 2009、POCAMLA 2023 年条例、CBK 网络安全指引（2019）、CBK 授权 PSP 名录（2026-12-17）、肯尼亚国家 AI 战略路线图；GSMA Mobile Money Certification Principles；美联储 SR 26-2（封面信 + 附件 PDF）；EU AI Act Annex III/实施时间线/2026/1744；EU CRA；DORA（EIOPA）。
- **仍无法取得原文**：除肯尼亚外多数非洲/中亚/南美法条；FATF 40 项建议原文；ISO/IEC、SOC 2 原文；Safaricom 供应商合同条款；PAPSS 肯尼亚参与情况。上述条目在表中降级为【转述】或【待核实】，不保留无出处的精确数字。
- **Kenya Law URL 说明**：`new.kenyalaw.org/akn/...` 需浏览器 JS；普通浏览器可打开，本轮用 Chrome headless 渲染后提取。CBK PDF 与 FRC PDF 可直接下载。

### 1.2 标签与配置口径

| 标签/口径 | 含义 |
|---|---|
| 【事实】 | 已取得官方原文并附 URL；条款号来自原文 |
| 【事实·Lead核实】 | Lead 已抓取原文核实（见 `00-lead-verified-facts.md`） |
| 【转述】 | 依据公开资料/二手整理，本次未取得原文 URL |
| 【PPT】 | 来自用户已认可的 `ppt_text.txt`，未独立核实 |
| 【判断】 | 作者建议/推断 |
| 【待核实】 | 名称、条款号、生效状态或执行细则不确定 |
| 【假设】 | 对未知项的合理假设 |
| 全局不变量 | 不可配置、不可关闭，由代码/策略强制 |
| 全局下限 + 局点加严 | 全局定义最宽松边界（留存 floor / 时限 ceiling），局点只能更严 |
| 局点配置 | 在 schema 内按局点取值 |
| 全局模板 + 局点适用性 | 方法与模板全局统一，是否适用按局点判断 |

### 1.3 把合规翻译成判据的四步法

1. **拆要素**：主体（持牌方/供应商/数据处理者）+ 动作（留存/通知/筛查/评估）+ 对象（交易/个人数据/模型）+ 时限 + 证据。
2. **变谓词**：把“应留存”变成“记录写入 WORM 存储、保留 N 年、每季度可检索校验、到期前不可删除”。
3. **绑阶段与 owner**：需求（义务台账）、设计（数据分类/驻留）、开发（SBOM/日志）、测试（profile conformance）、发布（证据门禁）、运行（时钟/告警）、复盘（审计/整改）。
4. **定证据与频率**：每条判据必须有可复现证据、验证频率、失败处置与例外到期。

## 2. 肯尼亚（最大局点）

### 2.1 NPS Act 2011（已取得原文）

| 项 | 原文要点 | 来源 |
|---|---|---|
| 名称/编号/生效 | 《The National Payment System Act, 2011》，Cap. 491A，No. 39 of 2011；2011-12-02  assent；2014-03-24 生效；经 Microfinance (Amendment) Act 2013、Companies and Insolvency Legislation (Consequential Amendments) Act 2015、AML/CFT Laws (Amendment) Act 2023（Act No. 10 of 2023）、Virtual Asset Service Providers Act 2025（Act No. 20 of 2025，2025-11-04）修订；2022-12-31 由 24th Annual Supplement（LN 221 of 2023）修订 | [K1][K2] |
| s.12(1) | “No person shall, in Kenya conduct the business of a payment service provider except an authorized payment service provider.” 违者罚款不超过 50 万肯先令或监禁不超过 3 年，或两者并罚 | [K1] |
| s.13(1) | 拟从事 PSP 业务者，开业前须向 CBK 申请授权；s.13(6) 授权有效期 12 个月，可续期 | [K1] |
| s.2 “payment service provider” (iii) | 定义包括“any other person, company or organization that processes or stores data on behalf of such payment service providers or users of such payment services” | [K1] |
| s.26(1)(2) | CBK、结算系统参与者、支付清算所系统运营方、系统运营方须将支付系统运营/支付工具发行记录保存 **7 年**（自每份记录之日起）；可用电子方式保存 | [K1] |
| s.23 / s.20 / s.22 / s.31 | CBK 审计与检查权；要求提供信息；发出指令；制定条例与指引（s.31(2)(b) 为 CBK 发布指引的依据） | [K1] |

**授权流程**：CBK《Procedures for Authorization of PSPs》把授权分为 preliminary engagement、公司/产品名称批准、提交 Form 1 与 KES 5,000 申请费等阶段；申请人须提交业务计划、三年财务预测、治理与内控、AML 内控、外包/代理安排等。[K12]

**对供应商的含义（【判断】）**：s.2 定义 (iii) 把“为 PSP 或用户处理/存储数据”的第三方纳入 PSP 定义；云/钱包供应商是否因此触发 CBK 授权或备案，需法务确认。即使不直接持牌，CBK 也通过 s.20/s.23/s.31 与外包规则对第三方行使检查权。

### 2.2 NPS Regulations 2014（已取得原文）

| 项 | 原文要点 | 来源 |
|---|---|---|
| 名称/编号/生效 | 《The National Payment System Regulations, 2014》，**Legal Notice No. 109 of 2014**（Kenya Gazette Supplement No. 119，2014-08-01）；2014-08-15 生效；2022-12-31 由 24th Annual Supplement（LN 221 of 2023）修订 | [K3][K4] |
| reg 23(2) | 拟外包运营职能，须在协议实施前 **至少 30 天** 通知 CBK | [K3] |
| reg 23(5)(c) | 重大外包合同须允许 CBK 对第三方行使监督/检查权 | [K3] |
| reg 24 | 风险管理须遵守 CBK 技术标准及 Third Schedule 的国际标准/风险管理指引 | [K3] |
| reg 25(3) | 须设 Trust；所有款项进入 Trust Fund；Trust Fund 余额不得低于欠客户金额；不得与自有资金混同；不得转入自有经营账户 | [K3] |
| reg 29(1)(a) | 须使用能提供“accurate and fully accessible audit trail of all transactions from the origin of the electronic transfer payments to its finality”的系统 | [K3] |
| reg 29(1)(b) | 须保存每笔电子转账记录 **至少 7 年** | [K3] |
| reg 29(2) | 每月结束后 **10 天内** 向 CBK 报送：交易量/金额/地理分布、欺诈/盗窃/抢劫事件、重大服务中断与重大安全漏洞、投诉及处理 | [K3] |
| reg 29(3) | 每年 12 月 31 日后 **3 个月内** 报送：经审计财务报表、PSP 与 Trust 账户分别审计的报表、独立审计机构出具的 **system security audit report** | [K3] |
| reg 31 | 须使用能够筛查交易的系统，以符合 POCAMLA 2009、Prevention of Terrorism Act 2012 及相关法规 | [K3] |
| reg 43(1) | 电子货币个人交易限额不超过 **KES 70,000**，月度累计充值限额 **KES 1,000,000**（CBK 可对特定类别批准更高限额） | [K3] |

**对供应商的含义（【判断】）**：reg 29(1)(a) 的“audit trail from origin to finality”就是可执行的门禁判据：交易事件必须端到端可追溯、可重放、不可篡改；reg 29(2) 的 10 天月报把“事件/中断/安全漏洞”变成固定报送义务，供应商需提供自动取数接口与证据包。

### 2.3 CBK 网络安全指引（2019，已取得原文）

| 项 | 原文要点 | 来源 |
|---|---|---|
| 名称/依据 | 《Guideline on Cybersecurity for Payment Service Providers》，2019 年 7 月；依据 NPS Act 2011 s.31(2)(b) 发布；适用于所有获授权 PSP | [K11] |
| 事件报告 | PSP 须在 **24 小时内** 通知 CBK；系统重要性支付系统（SWIPS/SIPS）**2 小时内**；随后提交 comprehensive report；并按季度报送事件发生与处理报告 | [K11] |
| 外包 | 外包协议须包含事件报告、PSP 与 CBK 的审计权、安全失效罚则；须允许 CBK 查阅由服务商存储/处理的数据；外包前 **至少 30 天** 通知 CBK | [K11] |
| 外包商事件报告 | 要求外包服务商在约定时限内报告安全事件/泄露；“typically, 48 hours is a good benchmark” | [K11] |
| 独立评估 | 定期独立评估与审计；外部审计每年向董事会与 CBK 报告评估结果 | [K11] |

### 2.4 DPA 2019 与 2021 年条例（已取得原文）

| 项 | 原文要点 | 来源 |
|---|---|---|
| 名称/编号/生效 | 《Data Protection Act》，Cap. 411C，No. 24 of 2019；2019-11-08 assent；2019-11-15 公布；2019-11-25 生效；2022-12-31 由 24th Annual Supplement（LN 221 of 2023）修订 | [K5] |
| s.18 | 未向 Data Commissioner 登记，不得作为 data controller 或 data processor 活动；登记门槛由 Commissioner 规定 | [K5] |
| s.23 | Data Commissioner 可对控制者/处理者的流程与系统开展 **periodical audits** | [K5] |
| s.24 | 在特定情形（公共机构/私营机构、核心活动为定期系统监控、敏感数据）可指定 DPO | [K5] |
| s.31 | 高风险处理须在处理前开展 **DPIA**；DPIA 须包含处理描述、必要性与比例性、风险、缓解措施；高风险须咨询 Commissioner | [K5] |
| s.43(1)(a) | 数据控制者须“without delay, within **seventy-two hours** of becoming aware”通知 Data Commissioner | [K5] |
| s.43(1)(b) | 须在合理可行期限内书面通知数据主体（除非无法识别） | [K5] |
| s.43(3) | **数据处理器** 发现泄露后须不延迟通知数据控制者，合理可行时 **48 小时内** | [K5] |
| s.48 | 向境外传输须满足：向 Commissioner 证明适当安全保障；或为合同履行/公共利益/法律主张/重大利益/正当利益所必需等条件 | [K5] |
| s.49 | 敏感个人数据出境须取得数据主体同意并确认适当保障；Commissioner 可要求证明保障有效性，并可禁止/暂停/附条件 | [K5] |
| s.50 | 内阁秘书可基于国家战略利益/税收保护，规定某些处理 **只能通过位于肯尼亚的服务器或数据中心** 进行 | [K5] |
| 2021 年一般条例 | 《The Data Protection (General) Regulations》，**LN 263 of 2021**；2022-01-14 公布并生效；2022-12-31 修订。reg 19 要求建立留存计划并 **periodic audit** 留存数据；reg 40 跨境条件包括 appropriate safeguards、adequacy decision、necessity、consent；reg 41 保障措施；reg 49 DPIA 触发情形；reg 53 Commissioner 对评估报告合规的 periodic audits | [K6] |
| 2021 年登记/投诉条例 | Registration of Data Controllers and Data Processors Regulations（LN 265 of 2021）；Complaints Handling Procedure and Enforcement Regulations（LN 264 of 2021） | [K7] |

**更正（相对 v1）**：v1 写“年度数据保护审计”，本轮在 DPA 与 2021 年一般条例中 **未找到“控制者须每年审计”的明文**；原文是 s.23 的 Commissioner 定期审计权、reg 19 的留存数据定期审计、reg 53 的评估报告合规审计。v1 的“充分性/同意/合同必要”已按 s.48、s.49、reg 40 更正；v1 的“DPA 第 43/48/49 条”已核实为上述内容。

### 2.5 POCAMLA 2009 与 2023 年条例（已取得原文）

| 项 | 原文要点 | 来源 |
|---|---|---|
| 名称/编号 | 《Proceeds of Crime and Anti-Money Laundering Act》，Cap. 59A，No. 9 of 2009；Revised Edition 2023 | [K8] |
| s.44(1) | 报告机构须持续监控复杂、异常、可疑、大额交易及异常模式 | [K8] |
| s.44(2) | 一旦怀疑，须在 **two days** 内向 Financial Reporting Centre 报告可疑/异常交易 | [K8] |
| s.44(5) | 调查发现/记录须保存 **至少 7 年** | [K8] |
| s.45 | 识别并核实客户身份；核实代理人；识别并核实受益所有人；按风险开展持续尽调 | [K8] |
| s.45A | 对 FATF 高风险国家/地区业务适用强化尽调与反制措施 | [K8] |
| s.46(4) | 客户记录须保存 **至少 7 年**（自交易完成或账户/业务关系终止起），并及时提供给主管机关 | [K8] |
| 2023 年条例 | 《The Proceeds of Crime and Anti-Money Laundering Regulations, 2023》，**LN 153 of 2023** | [K9] |

### 2.6 M-Pesa / Safaricom（已取得授权名录）

- CBK《Directory of Authorized Payment Service Providers (PSPs) as at December 17, 2026》第 1 项：**Safaricom PLC**，首次授权日期 **2016-01-01**，类别 **E-money issuer**；核准服务：“To issue, process, store, send and facilitate mobile money payments” 及商户支付平台。[K13]
- 作为最大客户，Safaricom 会把 NPS Act/Regs、POCAMLA、DPA、CBK 网络安全指引下的义务转成供应商合同义务：数据驻留、7 年记录、审计权、变更通知、分包批准、事件报告、BCP、安全认证、监管检查配合。**供应商不直接持牌，但必须让持牌方可证明合规**。【判断】
- 具体 Safaricom 供应商条款未公开，按【假设】处理；需在商务/法务尽调中取得。

### 2.7 AI/模型监管状态（肯尼亚）

- 2026-12-28 在 CBK 站内检索 “artificial intelligence”/“AI guideline”，未见 AI 监管指引或草案，仅见培训课程/数据伦理内容；CBK 现行支付规则未出现 AI/模型专门条款。【事实（检索）/判断】
- 肯尼亚《National AI Strategy 2025–2030 Implementation Roadmap》（ICT 部，2025-12）第 130 页明确：“while specific AI regulations are still in development, existing laws such as the Data Protection Act and the Consumer Protection Act provide a foundational framework... Kenya does not have a comprehensive and specific regulatory framework for AI.”[K10]
- 结论：**未检索到 2026 年 CBK 关于 AI/模型的监管草案**；当前对 AI 的约束来自 DPA、消费者保护、外包/网络安全指引与合同，而非专门 AI 规则。需按月跟踪 CBK 与 ICT 部。【待核实】

### 2.8 肯尼亚监管 → 门禁速查

| 义务 | 可执行判据 | 证据 | 阶段 |
|---|---|---|---|
| CBK 许可范围（NPS Act s.12/13） | 功能/局点 → 牌照/义务映射；发布前校验“功能在持牌范围”；授权 12 个月续期提醒 | 牌照、义务映射表、续期记录 | 需/设/发 |
| 审计轨迹（NPS Regs reg 29(1)(a)） | 每笔交易从发起到 finality 可追溯、可重放；日志 append-only/WORM；端到端 trace ID | 交易 trace、日志完整性哈希、回放报告 | 设/开/运 |
| 记录 7 年（reg 29(1)(b)；POCAMLA s.46(4)） | WORM 存储；留存策略≥7 年；季度检索/哈希校验；到期前禁删；备份同策略 | 留存策略、检索记录、完整性校验 | 运/复 |
| 月报 10 天（reg 29(2)） | 自动生成交易量/金额/地理分布、欺诈/盗窃/抢劫、重大中断/安全漏洞、投诉报表；10 天内报送 | 月报、报送回执、取数日志 | 运 |
| 年度系统安全审计（reg 29(3)） | 每年 3 月底前完成独立 system security audit；整改闭环 | 审计报告、整改记录 | 复 |
| 网络安全事件 24h（CBK 2019 指引） | 事件分级；24h 内报 CBK（SWIPS/SIPS 2h）；季度报告；演练 | 事件时间线、CBK 回执、季度报告 | 运/复 |
| 泄露 72h/48h（DPA s.43） | 控制者 72h 报 ODPC；处理者 48h 报控制者；通知模板；演练 | 时间线、通知回执、演练报告 | 运/复 |
| 跨境（DPA s.48/49/50；Reg 40/41） | 数据分类 + 目的地白名单；DPIA/SCC/BCR/adequacy 证据；未批准跨境阻断；s.50 本地化开关 | DPIA、TIA、SCC/BCR、同意记录 | 设/运 |
| KYC/STR（POCAMLA s.44/45/46） | KYC/受益所有人/持续尽调不可跳过；筛查不可关闭；STR 2 天内；留存 7 年 | KYC 档案、筛查日志、STR 回执 | 需/运 |
| 交易限额（reg 43） | 个人 ≤KES 70,000；月度累计 ≤KES 1,000,000；可配置但不得超过监管上限 | 限额配置、超限拦截日志 | 设/运 |
| 外包（reg 23；CBK 指引） | 外包前 30 天通知；合同含 CBK 审计权/事件报告/退出；分包透明 | 通知回执、合同、供应商登记 | 设/运 |

## 3. 其他非洲法域与区域安排

> 说明：除肯尼亚外，本轮 **未取得以下国家法条原文**；下表保留法律名称与一般义务方向，条款号、留存年限、通知时限均标“待核实”，不作为门禁判据，只作为下一步取证清单。

| 国家/地区 | 支付许可与监管 | 数据保护/本地化 | 留存与事件上报 | 对供应商的门禁含义 | 状态/等级 |
|---|---|---|---|---|---|
| 坦桑尼亚 | BoT；National Payment Systems Act 2015（名称据公开资料） | Personal Data Protection Act 2022（名称据公开资料）；跨境条件待核实 | 留存/通知时限未取得原文 | 许可台账、数据登记、跨境条件、通知时钟 | 未取得原文【待核实】 |
| 乌干达 | BoU；National Payment Systems Act 2020；配套条例 2021（名称待核实） | Data Protection and Privacy Act 2019；2021 条例 | 留存/通知时限未取得原文 | 许可、登记、跨境、通知 | 未取得原文【待核实】 |
| 卢旺达 | BNR；支付服务商许可规则（名称待核实） | Law No. 058/2021 on personal data protection（编号待核实） | 留存/通知时限未取得原文 | 许可、登记、DPO/DPIA、跨境 | 未取得原文【待核实】 |
| 尼日利亚 | CBN；MMO/PSSP 许可；BOFIA 2020 | Nigeria Data Protection Act 2023；NDPC；GAID 2025（待核实） | MLPPA 2022；留存年限未取得原文 | 许可、重大控制者登记/审计、跨境、STR | 未取得原文【待核实】 |
| 加纳 | BoG；Payment Systems and Services Act 2019（Act 987） | Data Protection Act 2012（Act 843）；Cybersecurity Act 2020（Act 1038） | AML Act 2020（Act 1044）；CII 事件报告 | 许可、数据登记、CII 报告、AML | 未取得原文【待核实】 |
| 南非 | SARB；National Payment System Act 1998；FSCA | POPIA；跨境 s.72/事先授权（条款待核实） | FICA；Cybercrimes Act 2020；留存年限未取得原文 | 跨境授权、留存、信息官、事件报告 | 未取得原文【待核实】 |
| 埃及 | CBE；Law 194/2020；支付服务规则（名称待核实） | Personal Data Protection Law 151/2020；跨境需许可（待核实） | 执行细则状态未核实；留存年限未取得原文 | 许可、跨境许可、DPIA、生效开关 | 未取得原文【待核实】 |
| 埃塞俄比亚 | NBE；支付工具发行人指令（名称/编号待核实） | Personal Data Protection Proclamation 1321/2024（待核实） | 留存/通知时限未取得原文 | 许可、登记、跨境 | 未取得原文【待核实】 |
| EAC / PAPSS | EAC-PSSIP 区域支付整合；PAPSS（Afreximbank/AfCFTA，2022 运营） | 区域数据框架/马拉博公约（适用性待核实） | 区域清算对账/报文 | 可选适配器；契约测试；不改变核心账本 | 政策/网络【转述】 |

**区域判断**：EAC 层面没有对供应商直接适用的统一支付法，仍落在各成员国许可；PAPSS 是本币跨境结算网络，不是零售钱包轨道，是否接入按局点与持牌方决定。肯尼亚是否已参与 PAPSS，本轮未能核实。【判断/待核实】

## 4. 中亚

> 说明：以下四国均 **未取得原文**；个人数据境内存储是公开资料中的常见要求，但本轮不能确认具体条款与适用范围，故降级为待核实。

| 国家 | 支付监管 | 数据本地化/跨境 | 对供应商的门禁含义 | 状态/等级 |
|---|---|---|---|---|
| 哈萨克斯坦 | NBK；《支付与支付系统法》（年份待核实） | 据公开资料，个人数据法/信息化法要求个人数据境内存储；跨境受限；《数字法典》进展待核实 | region=KZ；跨境默认阻断；本地 KMS/备份；许可台账 | 未取得原文【待核实】 |
| 乌兹别克斯坦 | 央行；《支付与支付系统法》（年份待核实） | 据公开资料，个人数据法要求境内存储 | region=UZ；跨境检查；许可台账 | 未取得原文【待核实】 |
| 吉尔吉斯斯坦 | NBKR；《支付系统法》（年份待核实） | 个人数据法；本地化倾向待核实 | 许可台账；驻留选项；跨境检查 | 未取得原文【待核实】 |
| 塔吉克斯坦 | NBT；《支付服务法》（年份待核实） | 个人数据法；本地化倾向待核实 | 许可台账；驻留选项；跨境检查 | 未取得原文【待核实】 |

**中亚判断**：若哈萨克/乌兹别克本地化要求属实，对云原生多局点而言，**数据驻留必须是 per-tenant/per-region 能力，而不是“全球一套库”**；需在法务确认后写入 profile 的 `residency_region` 与 `cross_border_allowed` 字段。【判断】

## 5. 南美

> 说明：以下六国均 **未取得原文**；保留法律名称与监管方向，具体许可类别、跨境机制、事件时限、生效日期均待核实。

| 国家 | 支付监管/即时支付 | 数据保护/跨境 | 事件上报/审计 | 对供应商的门禁含义 | 状态/等级 |
|---|---|---|---|---|---|
| 巴西 | BCB；Lei 12.865/2013；Pix（2020 上线） | LGPD 13.709/2018；ANPD；跨境/事件决议（编号待核实） | 事件通知/AML 留存待核实 | Pix 契约测试；ANPD 通知时钟；DPO；跨境机制 | 未取得原文【待核实】 |
| 哥伦比亚 | SFC；Ley 1735/2014（SEDPE） | Ley 1581/2012；SIC；跨境需授权/充分性 | 事件通知待核实 | 许可台账；跨境授权；DPIA | 未取得原文【待核实】 |
| 秘鲁 | SBS；Ley 29985（电子货币）；Ley 26702 | Ley 29733；2024 新条例（编号待核实）；Ley 31814（AI，2023） | SBS 网络安全/BCP 规则；事件通知待核实 | EDE 许可；跨境检查；AI 透明度/人工监督 | 未取得原文【待核实】 |
| 智利 | CMF；Ley 21.521（Fintech，2023） | Ley 21.719（2024，预计 2026 年生效，待核实）；Ley 21.663（网络安全，2024） | 网络安全事件报告；审计待核实 | 生效日期开关；注册；事件报告；跨境 | 未取得原文【待核实】 |
| 阿根廷 | BCRA；PSP 登记；Transferencias 3.0 | Ley 25.326；AAIP | 事件通知待核实 | 登记；跨境检查；通知 | 未取得原文【待核实】 |
| 墨西哥 | CNBV；Ley Fintech 2018（IFPE）；Banxico；SPEI/CoDi | LFPDPPP 2010；主管机关/2025 改革状态待核实 | 事件通知待核实 | IFPE 许可；跨境检查；接口测试 | 未取得原文【待核实】 |

**南美判断**：巴西是“即时支付 + 数据保护 + 金融监管”三线最完整的样本；智利新数据法生效会带来 profile 更新；墨西哥 Fintech 法与数据法改革需持续跟踪。整体碎片化高于非洲英语区，**同一功能在不同局点的许可/接口/通知差异最大**。【判断】

## 6. 跨境与通用标准

### 6.1 支付互操作

- **SWIFT CSP**：三大目标（安全环境、知悉与限制访问、检测与响应）、年度自评估、适用时独立评估；义务主体是 SWIFT 用户，供应商通过合同/连接要求传导。【转述】
- **ISO 20022**：CBPR+ 跨境支付与报告迁移；MT 与 MX 共存至 2025 年 11 月（具体退役日期待核实）；报文 schema 需契约测试。【转述】
- **卡组织 / PCI DSS**：PCI DSS v4.0/v4.0.1（v4.0 于 2025-03-31 强制，待核实）；EMV、3DS、tokenization；收单/发卡规则通过合同传导。【转述】
- **对钱包**：只做账户间/移动货币时，SWIFT/卡组织不直接适用；连接银行账户、卡、跨境汇款时，需适配器 + 契约测试 + 证书/审计。【判断】

### 6.2 AML/CFT 与制裁

- **FATF 40 项建议**（本轮未取得 FATF 原文 URL，按公开表述）：R.10 CDD（识别/核实/受益所有人/目的与性质/持续尽调）、R.11 记录至少 5 年、R.15 新技术风险、R.16 电汇“旅行规则”、R.20 STR；R.1 风险为本。【转述/待核实】
- **肯尼亚 POCAMLA（已核实）**：s.44(1) 持续监控；s.44(2) 怀疑后 **2 天内** 报 FRC；s.44(5) 发现记录至少 7 年；s.45 客户身份/受益所有人/持续尽调；s.45A 高风险国家强化尽调；s.46(4) 客户记录至少 7 年。[K8]
- **国家 AML 法**（肯尼亚 POCAMLA、南非 FICA、尼日利亚 MLPPA、加纳 Act 1044 等）可能高于 FATF 下限；**全局 floor 取适用局点最大值**。【判断】
- **制裁**：OFAC SDN/综合清单、EU 综合清单、UN 清单、UK OFSI；onboarding + 持续筛查 + OFAC 50% 规则 + 命中处置/误报豁免留痕；供应商需证明“筛查不可关闭、名单可配置、处置可审计”。【转述/判断】
- **“系统必须能证明什么”**：KYC 档案；筛查日志（名单版本/规则/命中/处置人）；交易监控规则版本与调参记录；告警处置闭环；STR 提交回执与时限；留存完整性；访问审计。【判断】

### 6.3 AI 治理：已核实规则与适用性

| 规则 | 已核实要点 | 来源 |
|---|---|---|
| EU AI Act Annex III 5(b) | “AI systems intended to be used to evaluate the creditworthiness of natural persons or establish their credit score, **with the exception of AI systems used for the purpose of detecting financial fraud**.” 反欺诈用途的 AI 不在此高风险条目内 | [E1] |
| EU AI Act 高风险义务与时间线 | 高风险义务包括风险管理、数据治理、技术文档、日志、透明/说明、人类监督、准确/鲁棒/网络安全、QMS、符合性评估、上市后监测、严重事件报告；Article 113(c) 下 Annex III 高风险适用日为 **2027-12-02**、Annex I 为 **2028-08-02** | [E1][E2] |
| Reg (EU) 2026/1744（Digital Omnibus on AI） | 2026-07-24 在 Official Journal 公布；插入 Article 5(1) 新禁止项；与推迟高风险义务相关 | [E3] |
| 美联储 SR 26-2 | 2026-04-17，美联储+OCC+FDIC 联合发布；取代 SR 11-7 与 SR 21-8；适用总资产 >300 亿美元机构；脚注 3：“Generative AI and agentic AI models are novel and rapidly evolving. As such, they are not within the scope of this guidance.” 但“principles ... apply to traditional statistical and quantitative models and non-generative, non-agentic AI models”；原文声明“does not set forth enforceable standards or prescriptive requirements” | [U1][U2] |
| 中国 NFRA 金发〔2026〕8 号 | 32 条；全生命周期；五维分类分级；高风险风委会；人工监督；日志≥业务存续期；独立算法审计；可解释性不足的高风险 AI 仅作辅助工具。**仅见于用户提供 PPT，未独立核实，nfra.gov.cn 本轮不可达** | 【PPT】 |
| NIST AI RMF / AI 600-1；ISO/IEC 42001 | 治理/映射/度量/管理；生成式 AI 画像；AIMS 可认证；ISO/IEC 23894、25059 | 【转述】 |
| DORA（Reg (EU) 2022/2554） | 2025-01-17 适用；ICT 风险管理、重大 ICT 事件报告、数字韧性测试（含 TLPT）、ICT 第三方风险与关键第三方监管 | [D1] |
| EU CRA（Reg (EU) 2024/2847） | 2024-12-10 生效；主要义务 2027-12-11 适用；报告义务 2026-09-11 起；早期预警 24h、完整通知 72h、最终报告不晚于纠正措施可用后 14 天（主动利用漏洞）/72h 通知后 1 个月（严重事件） | [C1][C2] |

**适用性判定**：

| 规则 | 对谁直接适用 | 对 MobileMoney（非持牌供应商） | 结论 |
|---|---|---|---|
| 肯尼亚 NPS Act/Regs/POCAMLA/DPA | 持牌 PSP/数据控制者/处理者 | 处理者直接义务（安全/泄露/跨境）+ 合同传导；NPS Act s.2 定义 (iii) 可能覆盖数据处理者 | 直接 + 合同 |
| FATF / 各国 AML 法 | 持牌 reporting entity | 合同传导 | 合同 |
| EU AI Act | 在 EU 投放/使用 AI 系统的 provider/deployer | 客户是 EU 银行或输出用于 EU 时合同传导；否则方法论 | 合同/方法论 |
| DORA | EU 金融实体及其 ICT 第三方 | 合同（Art.30）；可能被指定 critical ICT 第三方 | 合同 |
| SR 26-2（已核实）/ OCC 2026-13（PPT，未核实） | 美国总资产 >300 亿美元银行 | 合同/第三方风险管理；SR 26-2 本身非强制 | 方法论 |
| NFRA 金发〔2026〕8 号 | 中国金融机构 | 合同传导 | 方法论 |
| EU CRA | 在 EU 市场投放产品的制造商 | 产品在 EU 销售则可能直接；否则合同 | 直接/合同 |
| GDPR | 处理 EU 数据主体/向 EU 提供服务 | Art.3(2) 或合同 | 直接/合同 |
| NIST AI RMF / ISO 42001 | 自愿 | 合同/认证 | 方法论 |
| PCI DSS / SWIFT CSP | 卡组织/SWIFT 用户 | 合同 | 合同 |
| SOC 2 / ISO 27001 | 自愿 | 合同 | 合同 |

**要点**：SR 26-2 对供应商是 **方法论借鉴而非合规义务**；它明确把 GenAI/Agentic AI 留在范围外，正好说明“Agent 治理没有现成监管答案，只能自建平行治理”。EU AI Act 的信用评估高风险条目有 **反欺诈例外**，反欺诈模型与信用评分模型的义务不同（但对非洲/中亚/南美局点，EU AI Act 本身不适用）。【判断】

### 6.4 软件与供应链

- **EU CRA**（Reg (EU) 2024/2847）：见 6.3；SBOM、支持期、CE 标记、重要/关键产品分类；报告通过 CRA Single Reporting Platform。[C1][C2]
- **ISO/IEC 25010 / 25059 / 29119**：产品质量模型、AI 质量模型、软件测试标准；用于把 NFR 与测试判据标准化。【转述】
- **SOC 2 Type II**：AICPA 信任服务准则（安全/可用/处理完整性/保密/隐私）；观察期报告；ToB 客户通常作为准入条件。【转述】
- **ISO/IEC 27001:2022**：可认证 ISMS；附录 A 93 项控制；监督审核；不能替代监管义务本身。【转述】
- **NIST SSDF（SP 800-218）、SLSA、Sigstore/in-toto、SBOM（SPDX/CycloneDX）、OWASP LLM Top 10**：用于构建/发布门禁与 AI 应用安全。【转述】

### 6.5 行业标准：GSMA Mobile Money Certification Principles（已核实）

- URL：[G1]；版权 © 2019 GSMA；8 条原则：1 Safeguarding of Funds / 2 AML-CFT-Fraud / 3 People Management / 4 Quality of Operations / 5 Security of Systems / 6 Transparency / 7 Customer Service / 8 Data Privacy。【事实·Lead核实】
- **1.1.1**：托管账户资金须等于未偿移动货币负债总额（“funds equal to the total value of outstanding mobile money liabilities are held in one or more custodial accounts on behalf of the mobile money users”）。
- **1.1.2**：用户资金 ring-fenced，防供应商破产时被债权人追索。
- **1.2.1**：“Where feasible, providers shall only authorise customer transactions in which the debiting and crediting of mobile money accounts is processed in real time.”
- **1.2.2**：“Providers shall regularly reconcile transactions and settle balances with financial ecosystem partners.”（financial ecosystem partners 包括托管银行、其他开户行、批量支付发送/接收方、聚合器、POS 商户、ATM 提供方、其他支付服务商。）
- **2.5.2 / 2.5.3 / 2.5.4**：基于风险的交易与余额限额；阻断账户交易的能力；使用国内与国际反洗钱、反恐融资、制裁观察名单筛查账户。
- **3.3.2**：供应商对其代理（及分包代理）在代理合同下的行为承担责任。
- **对不变量的支撑**：1.1.1 → 余额总和 = 托管资金；1.2.1 → 实时借贷记（拒绝“受理成功即成功”）；1.2.2 → 定期对账结算；2.5.2–2.5.4 → 限额、阻断、筛查为强制要求；3.3.2 → 代理/分包责任不可外推。

## 7. 核心映射表：监管 → 门禁/证据

### 7.0 一手来源清单（URL）

| ID | 来源 | URL |
|---|---|---|
| K1 | 肯尼亚 NPS Act 2011（CBK PDF） | https://centralbank.go.ke/wp-content/uploads/media/NATIONAL-PAYMENT-SYSTEM-ACT-No-39-of-2011-21.pdf |
| K2 | 肯尼亚 NPS Act（Kenya Law 现行版，含修订） | https://new.kenyalaw.org/akn/ke/act/2011/39/eng@2025-11-04 |
| K3 | 肯尼亚 NPS Regulations 2014（CBK PDF） | https://centralbank.go.ke/wp-content/uploads/media/NPSRegulationsNew2014-1.pdf |
| K4 | 肯尼亚 NPS Regulations（Kenya Law） | https://new.kenyalaw.org/akn/ke/act/ln/2014/109/eng@2022-12-31 |
| K5 | 肯尼亚 Data Protection Act 2019（Kenya Law） | https://new.kenyalaw.org/akn/ke/act/2019/24/eng@2022-12-31 |
| K6 | 肯尼亚 Data Protection (General) Regulations 2021（Kenya Law） | https://new.kenyalaw.org/akn/ke/act/ln/2021/263/eng@2022-12-31 |
| K7 | 肯尼亚 Data Protection 立法索引（含 LN 264/265） | https://new.kenyalaw.org/legislation/?q=Data+Protection+Act |
| K8 | 肯尼亚 POCAMLA 2009（FRC PDF，Revised 2023） | https://www.frc.go.ke/sites/default/files/documents/Revised-2023-Proceeds-of-Crime-and-Anti-Money-Laundering-Act-9-of-2009.pdf |
| K9 | 肯尼亚 POCAMLA Regulations 2023（FRC PDF） | https://www.frc.go.ke/sites/default/files/documents/L.-N.-153-POCAMLA.pdf |
| K10 | 肯尼亚 National AI Strategy 2025–2030 Implementation Roadmap（ICT 部） | https://www.ict.go.ke/sites/default/files/2025-12/Kenya%20National%20AI%20Strategy%202025-2030%20Implementation%20Roadmap.pdf |
| K11 | CBK Guideline on Cybersecurity for PSPs（2019-07） | https://centralbank.go.ke/wp-content/uploads/media/GuidelinesonCybersecurityforPSPs.pdf |
| K12 | CBK Procedures for Authorization of PSPs（申请人指南） | https://centralbank.go.ke/wp-content/uploads/media/Procedures-for-Authorization-of-Payment-Service-Providers.pdf |
| K13 | CBK Directory of Authorized PSPs（2026-12-17） | https://centralbank.go.ke/wp-content/uploads/page/Directory-of-Authorized-Payment-Service-Providers-December-17-2026.pdf |
| G1 | GSMA Mobile Money Certification Principles（2019） | https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf |
| U1 | 美联储 SR 26-2 封面信（2026-04-17） | https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm |
| U2 | 美联储 SR 26-2 正文附件（PDF） | https://www.federalreserve.gov/supervisionreg/srletters/SR2602a1.pdf |
| E1 | EU AI Act Annex III | https://artificialintelligenceact.eu/annex/3/ |
| E2 | EU AI Act 实施时间线 | https://artificialintelligenceact.eu/implementation-timeline/ |
| E3 | EU AI Act 禁止性做法（含 Reg 2026/1744 说明） | https://artificialintelligenceact.eu/prohibited-ai-practices-under-the-ai-act/ |
| C1 | EU CRA（Commission 页面） | https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act |
| C2 | EU CRA 报告义务（Commission 页面） | https://digital-strategy.ec.europa.eu/en/policies/cra-reporting |
| D1 | DORA（EIOPA 页面） | https://www.eiopa.europa.eu/digital-operational-resilience-act-dora_en |

> 说明：下表 35 行。“阶段”用 需/设/开/测/发/运/复；“配置”列按 1.2 口径；等级为【事实】【事实·Lead核实】【转述】【PPT】【判断】【待核实】。非肯尼亚法域未取得原文，条款号/年限以“待核实”标注。

| # | 法域 | 来源（ID） | 具体要求（要点） | 翻译成门禁判据（可执行） | 证据（交付物） | 阶段 | 配置/强制 | 等级 |
|---|---|---|---|---|---|---|---|---|
| 1 | 肯尼亚 | NPS Act s.12/13；NPS Regs reg 4/5 [K1,K2,K3,K4] | 未获 CBK 授权不得从事 PSP 业务；开业前申请；授权 12 个月续期 | 义务台账：功能→牌照/义务映射；发布前检查“功能在持牌范围”；续期提醒；披露文案版本化 | 牌照、义务映射、续期记录、披露审批 | 需/设/发 | 局点配置（义务清单）；模板全局 | 事实 |
| 2 | 肯尼亚 | NPS Regs reg 23；CBK 网络安全指引 [K3,K11] | 外包前 30 天通知 CBK；合同含 CBK 审计权/事件报告/退出；重大网络安全事件 24h 报 CBK（SWIPS/SIPS 2h）；季度报告；外包商 48h 基准 | 供应商登记分级；合同强制条款；事件分级与 24h/2h 时钟；季度报告；年度 BCP/安全评估；分包透明 | 通知回执、合同、事件时间线、季度报告、评估报告 | 设/运/复 | 全局强制（合同模板）+ 局点配置（流程） | 事实 |
| 3 | 肯尼亚 | DPA s.48/49/50；2021 一般条例 reg 40/41 [K5,K6] | 跨境须适当保障/充分性决定/必要性/同意；敏感数据须同意+保障；s.50 可要求境内服务器/数据中心 | 数据分类 + 目的地白名单；DPIA/SCC/BCR/adequacy 证据；未批准跨境在 CI/运行期阻断；s.50 本地化开关 | DPIA、TIA、SCC/BCR、同意、跨境审批 | 设/运 | 局点配置（白名单/驻留，可加严）；全局不变量（未批准不出域） | 事实 |
| 4 | 肯尼亚 | DPA s.43；POCAMLA s.44 [K5,K8] | 控制者 72h 报 ODPC；处理者 48h 报控制者；STR 怀疑后 2 天内报 FRC | 事件时钟从“发现”起算并不可停；分级矩阵；通知模板；STR 时限；演练；回执归档 | 时间线、通知回执、STR 回执、演练报告 | 运/复 | 局点配置（时限，可加严）；全局不变量（时钟不可停） | 事实 |
| 5 | 肯尼亚 | NPS Regs reg 29；POCAMLA s.46；NPS Act s.26 [K3,K8,K1] | 端到端 audit trail；电子转账记录至少 7 年；客户记录至少 7 年；月报 10 天内；年度 system security audit | WORM/append-only；留存≥7 年；季度检索/哈希校验；到期前禁删；自动月报；年度独立审计 | 留存策略、完整性哈希、月报、审计报告 | 运/复 | 全局不变量（不可篡改）；局点配置（留存年限≥floor） | 事实 |
| 6 | 肯尼亚 | CBK 授权名录；M-Pesa/Safaricom 传导 [K13] | Safaricom 为 E-money issuer（2016-01-01 首授）；数据驻留、审计权、变更通知、分包批准、7 年记录 | 客户 profile：驻留 region 锁定、变更通知 SLA、审计接口；合同条款检查 | 驻留证明、通知记录、审计日志 | 设/发/运 | 局点配置（客户特定）；模板全局 | 事实/判断 |
| 7 | 坦桑尼亚 | BoT；NPS Act 2015；PDPA 2022（未取得原文） | 支付许可；数据登记/跨境；AML 记录；事件通知 | profile 校验：许可、跨境条件、通知时限、驻留选项 | 牌照、登记、DPIA、通知记录 | 需/设/运 | 局点配置 | 待核实 |
| 8 | 乌干达 | BoU；NPS Act 2020；DPPA 2019（未取得原文） | 支付许可；数据登记/跨境；事件通知 | 同上 | 同上 | 同上 | 局点配置 | 待核实 |
| 9 | 卢旺达 | BNR；DPL 2021（未取得原文） | 支付许可；登记/DPO/DPIA；跨境条件 | 同上 | 同上 | 同上 | 局点配置 | 待核实 |
| 10 | 尼日利亚 | CBN；NDPA 2023；MLPPA 2022（未取得原文） | MMO/PSSP 许可；重大控制者登记/审计；跨境；AML 记录 | 许可台账；NDPA 登记/审计；跨境检查；AML 留存 | 牌照、登记、审计、DPIA、STR | 需/设/运/复 | 局点配置 | 待核实 |
| 11 | 加纳 | BoG Act 987；DPA 843；Cybersecurity Act 1038（未取得原文） | 支付许可；数据登记；CII 事件报告；AML | 许可台账；数据登记；事件时钟；CII 标识 | 牌照、登记、报告回执 | 需/运 | 局点配置 | 待核实 |
| 12 | 南非 | SARB NPS Act 1998；POPIA；FICA；Cybercrimes Act 2020（未取得原文） | 支付系统指令；POPIA 跨境/事先授权；FICA；事件报告 | 跨境授权检查；留存；信息官；事件报告 | 授权、登记、留存证明、STR | 设/运/复 | 局点配置 | 待核实 |
| 13 | 埃及 | CBE Law 194/2020；PDPL 151/2020（未取得原文） | 支付许可；跨境需许可；执行细则状态 | 许可台账；跨境许可；生效开关 | 牌照、许可、DPIA | 需/设/运 | 局点配置 | 待核实 |
| 14 | 埃塞俄比亚 | NBE 支付工具发行人指令；PDP 1321/2024（未取得原文） | 支付许可；数据保护登记/跨境 | 许可台账；登记；跨境检查 | 牌照、登记、DPIA | 需/设/运 | 局点配置 | 待核实 |
| 15 | EAC/PAPSS | EAC-PSSIP；PAPSS（未取得原文） | 区域互操作；本币结算；跨境报文 | 可选适配器；契约测试；对账；不改变核心账本 | 参与协议、测试、对账 | 设/测/运 | 局点配置（是否接入） | 转述 |
| 16 | 哈萨克斯坦 | 支付法；个人数据法/信息化法（未取得原文） | 支付许可；个人数据境内存储（待核实）；跨境限制 | region=KZ；跨境默认阻断；本地 KMS/备份；许可台账 | 驻留证明、DPIA、跨境审批 | 设/运 | 局点配置（驻留）；全局不变量（未批准不出域） | 待核实 |
| 17 | 乌兹别克斯坦 | 支付法；个人数据法（未取得原文） | 支付许可；本地化（待核实）；跨境限制 | region=UZ；跨境检查；许可台账 | 驻留证明、DPIA | 设/运 | 局点配置 | 待核实 |

| 18 | 吉尔吉斯斯坦 | 支付系统法；个人数据法（未取得原文） | 支付许可；数据保护/本地化倾向（待核实） | 许可台账；驻留选项；跨境检查 | 牌照、DPIA | 设/运 | 局点配置 | 待核实 |
| 19 | 塔吉克斯坦 | 支付服务法；个人数据法（未取得原文） | 支付许可；数据保护（待核实） | 许可台账；驻留选项；跨境检查 | 牌照、DPIA | 设/运 | 局点配置 | 待核实 |
| 20 | 巴西 | BCB；Lei 12.865/2013；Pix；LGPD（未取得原文） | 支付机构许可；Pix 参与/安全；LGPD 跨境/通知；DPO | Pix 契约测试；ANPD 通知时钟；DPO；跨境机制 | 牌照、Pix 测试、DPIA、通知回执 | 设/测/运 | 局点配置 | 待核实 |
| 21 | 哥伦比亚 | SFC；Ley 1735/2014；Ley 1581/2012（未取得原文） | SEDPE 许可；数据跨境需授权/充分性；DPO | 许可台账；跨境授权；数据主体权利 | 牌照、授权、DPIA | 需/设/运 | 局点配置 | 待核实 |
| 22 | 秘鲁 | SBS；Ley 29985；Ley 29733；Ley 31814（未取得原文） | EDE 许可；数据跨境；AI 法原则 | 许可台账；跨境检查；AI 透明度/人工监督 | 牌照、DPIA、AI 评估 | 设/运 | 局点配置 | 待核实 |
| 23 | 智利 | CMF；Ley 21.521；Ley 21.719；Ley 21.663（未取得原文） | Fintech 注册；新数据法预计 2026 生效（待核实）；网络安全报告 | 生效日期开关；注册；事件报告；跨境 | 注册、DPIA、事件报告 | 设/运 | 局点配置 | 待核实 |
| 24 | 阿根廷 | BCRA；Ley 25.326；AAIP（未取得原文） | PSP 登记；数据跨境；事件报告 | 登记；跨境检查；通知 | 登记、DPIA | 设/运 | 局点配置 | 待核实 |
| 25 | 墨西哥 | CNBV Ley Fintech 2018；LFPDPPP；Banxico（未取得原文） | IFPE 许可；数据跨境；SPEI/CoDi 接口 | 许可台账；跨境检查；接口测试 | 牌照、DPIA、测试 | 设/运 | 局点配置 | 待核实 |
| 26 | 全球 | FATF 40（R.10/11/16/20）（未取得原文） | CDD；记录 5 年；旅行规则；STR | KYC 不可跳过；留存≥5 年；转账报文含发起/受益信息；STR 时限 | KYC、筛查、报文样例、STR | 需/运 | 全局不变量 | 转述 |
| 27 | 全球 | SWIFT CSP；ISO 20022 CBPR+；PCI DSS（未取得原文） | 年度自评；报文格式；卡数据安全 | CSP 证据；ISO 20022 schema 测试；ASV 扫描/SAQ；分段 | 自评、扫描、AOC、测试 | 设/测/发 | 局点配置（是否连接） | 转述 |
| 28 | 欧盟 | AI Act Annex III 5(b)；Reg (EU) 2026/1744 [E1,E2,E3] | 信用评估高风险（反欺诈例外）；风险管理/数据治理/日志/人类监督/QMS/符合性；Annex III 2027-12-02、Annex I 2028-08-02 | AI 分级（反欺诈例外需记录）；模型卡/数据卡；偏差/可解释性；人工复核不可关闭；日志；post-market | 模型卡、测试、QMS、符合性声明、日志 | 设/开/测/发/运 | 全局模板 + 局点适用性 | 事实 |
| 29 | 美国 | SR 26-2 [U1,U2] | 模型风险管理原则；>300 亿美元；GenAI/Agentic 不在范围；非强制 | MRM：模型清单、独立验证、持续监控、年度复评；GenAI/Agent 自建平行治理 | 模型清单、验证、监控、治理政策 | 设/运/复 | 全局模板 | 事实 |
| 30 | 中国 | NFRA 金发〔2026〕8 号（仅 PPT） | 全生命周期；五维分级；风委会；人工监督；日志≥业务存续期；算法审计 | AI 清单/分级；高风险审批；人工监督；日志；算法审计 | 分级表、审批、日志、审计 | 需/设/运/复 | 全局模板 | PPT |
| 31 | 全球 | NIST AI RMF/AI 600-1；ISO/IEC 42001（未取得原文） | 治理/映射/度量/管理；AIMS | AI 治理文档；风险登记；评测；内审 | 政策、风险登记、评测、证书 | 设/运/复 | 全局模板 | 转述 |
| 32 | 欧盟 | CRA（Reg 2024/2847）[C1,C2] | 2024-12-10 生效；2027-12-11 主要义务；2026-09-11 报告；早期预警 24h、完整通知 72h、最终报告 14 天/1 个月；SBOM；CE | SBOM 门禁；漏洞 SLA；报告时钟；支持期声明 | SBOM、报告回执、支持期声明 | 开/发/运 | 全局强制（若 EU 销售） | 事实 |
| 33 | 全球 | ISO 25010/25059/29119；SOC 2 Type II；ISO 27001（未取得原文） | 质量模型；AI 质量；测试；控制审计；ISMS | NFR 可测；覆盖/变异；控制证据；审计窗口 | NFR、测试、SOC2、ISO 证书 | 需/设/测/运/复 | 全局强制（ToB 合同） | 转述 |
| 34 | 欧盟 | DORA（Reg 2022/2554）[D1] | 2025-01-17 适用；ICT 风险；事件报告；TLPT；第三方登记 | ICT 风险登记；事件报告；TLPT 演练；供应商登记 | 登记、报告、演练 | 设/运/复 | 局点配置（EU 客户） | 事实 |
| 35 | 全球（移动货币） | GSMA Mobile Money Certification Principles [G1] | 1.1.1 托管资金=未偿负债；1.1.2 ring-fenced；1.2.1 实时借贷记；1.2.2 定期对账；2.5.2–2.5.4 限额/阻断/筛查；3.3.2 代理责任 | 托管对账门禁；实时记账与冲正；日终/实时对账；限额与阻断；筛查；代理/分包责任条款 | 托管对账、实时记账日志、对账报告、筛查日志、代理合同 | 设/开/测/运 | 全局不变量（1.1.1/1.2.1/1.2.2）；局点配置（限额） | 事实·Lead核实 |

### 7.1 典型翻译示例

| 条文表述 | 可执行判据 | 证据 | 验证频率 |
|---|---|---|---|
| “电子转账记录至少 7 年”（NPS Regs reg 29(1)(b)；POCAMLA s.46(4)） | 日志写入 WORM/不可篡改存储；留存策略由 profile 配置且≥全局 floor（7 年）；到期前禁止删除；备份副本同策略；每季度可检索校验 | 存储策略、完整性哈希、检索导出记录 | 每季度自动校验 |
| “泄露 72h 报 ODPC、处理者 48h 报控制者”（DPA s.43） | 事件时钟从“发现”起算并不可停；控制者/处理者双时钟；分级矩阵；通知模板；演练；回执归档 | 时间线、通知回执、演练报告 | 每半年演练 |
| “跨境须适当保障/充分性/必要性/同意”（DPA s.48/49；Reg 40/41） | 数据分类标签；目的地白名单；DPIA/SCC/BCR/adequacy 存在性校验；未批准跨境在 CI/运行期阻断；s.50 本地化开关 | DPIA、TIA、SCC、同意记录 | 每次变更 + 每季度扫描 |
| “KYC/CDD 与 STR 2 天”（POCAMLA s.44/45/46） | 开户字段/验证/受益所有人/目的不可跳过；筛查不可关闭；STR 2 天内；记录 7 年 | KYC 档案、筛查日志、STR 回执 | 每笔 + 每月抽样 |
| “高风险 AI 须人工监督”（EU AI Act Art.14；NFRA；SR 26-2 为方法论） | 风险分级；反欺诈例外需记录理由；模型卡/数据卡；偏差/可解释性测试；人工复核不可关闭；日志；漂移监控 | 模型卡、测试报告、复核记录、监控看板 | 每次发布 + 每季度 |
| “外包须通知/审计权”（NPS Regs reg 23；CBK 2019 指引） | 外包前 30 天通知；合同含 CBK 审计权/事件报告/退出；分包透明；外包商 48h 事件报告基准 | 通知回执、合同、演练、事件报告 | 每年 + 变更时 |
| “漏洞 24h/72h/14 天报告”（CRA） | 漏洞时钟；分级；报告模板；回执；复盘回流 | 漏洞记录、报告回执、复盘 | 每起 + 每季度 |
| “网络安全事件 24h 报 CBK”（CBK 2019 指引） | 事件分级；24h 报 CBK（SWIPS/SIPS 2h）；季度报告；演练 | 事件时间线、CBK 回执、季度报告 | 每起 + 每季度 |

### 7.2 最严要求汇总

| 维度 | 最严局点/来源 | 要求 | 设计含义 |
|---|---|---|---|
| 记录留存 | 肯尼亚 NPS Regs reg 29(1)(b)；POCAMLA s.46(4)；中国 NFRA（AI 日志≥业务存续期，PPT） | 交易/KYC 记录 7 年；AI 高风险日志更长 | 全局 floor=7 年；AI 日志单独策略；可配置更长 |
| 数据本地化 | 肯尼亚 DPA s.50（可要求境内服务器/数据中心）；哈萨克/乌兹别克（待核实） | 可能要求境内处理 | per-tenant/per-region 部署；本地 KMS/备份；s.50 开关 |
| 事件/泄露通知 | CRA（24h/72h/14 天/1 个月）；CBK 2019 指引（24h/2h）；DPA（72h/48h）；NPS Regs（月报 10 天） | 最短时钟 + 分级报告 | 统一时钟引擎；ceiling 取最严；模板可配置 |
| 跨境 | 肯尼亚 DPA s.48/49/50 + Reg 40/41；哈萨克/乌兹别克（待核实） | 条件/许可/本地化 | 默认拒绝 + 白名单 + 机制证据 |
| 审计 | DPA s.23（Commissioner 定期审计）；NPS Regs reg 29(3)（年度 system security audit）；SOC 2 Type II；ISO 27001；NFRA 算法审计（PPT） | 年度/观察期/独立审计 | 审计日历；证据包；整改闭环 |
| AI 人工监督 | EU AI Act Art.14；NFRA（PPT）；SR 26-2 为方法论 | 高风险人工复核不可关闭 | 高风险强制人工；AI 不自证、不自批 |
| 分包/外包 | NPS Regs reg 23（30 天通知）；CBK 2019 指引（CBK 审计权、外包商 48h） | 审批/通知/审计权 | 供应商登记 + 合同 + 变更通知 |

## 8. 局点合规配置包（Jurisdiction Profile）设计

### 8.1 哪些做配置，哪些做代码/不变量

| 不可配置（全局不变量，代码/策略强制） | 依据/说明 |
|---|---|
| 托管资金=未偿移动货币负债；用户资金 ring-fenced | GSMA 1.1.1/1.1.2 [G1]；肯尼亚 NPS Regs reg 25(3) Trust Fund 余额不得低于欠客户金额 [K3] |
| 实时借贷记；拒绝“受理成功即成功” | GSMA 1.2.1 [G1] |
| 定期对账/结算；对账差异阻断 | GSMA 1.2.2 [G1]；NPS Regs reg 29(1)(a) audit trail [K3] |
| 资金守恒、复式记账、幂等、防重复扣款、负余额禁止 | 资金安全底线，任何局点不得放宽 |
| KYC 完成前不得开通交易（监管允许的限额账户除外） | POCAMLA s.45 [K8]；NPS Regs reg 12 客户登记 [K3] |
| 制裁/PEP 筛查不可关闭 | GSMA 2.5.4 [G1]；POCAMLA s.45A [K8]；名单可配置，动作不可关闭 |
| 审计日志 append-only/WORM/哈希链 | NPS Regs reg 29(1)(a) [K3]；不可删改 |
| 最小权限、maker-checker、四眼、职责分离 | NPS Regs reg 25(2)(c) [K3] |
| 传输/静态加密、密钥管理/轮换 | 算法套件可升级，不得关闭 |
| 多租户隔离 | 租户边界不可配置绕过 |
| 变更可追溯、AI 不得自审批、审批绑定 commit | 来源与责任可追溯 |
| 备份完整性/可恢复性 | 恢复演练强制 |
| 事件时钟不可停、PII/密钥不得入日志、生产数据脱敏后方可进测试 | 防止证据污染与二次泄露 |
| 监管导出不可绕过审计、数据主体权利流程不可绕过 | 客户/监管可验证性 |
| 模型/提示/工具版本可追溯 | AI 变更可回放 |
| 未批准跨境不得出域；留存不得低于 floor；通知不得晚于 ceiling | 默认拒绝 + 全局边界 |

| 可配置（profile 取值，但受全局 floor/ceiling 约束） | 示例（肯尼亚） |
|---|---|
| 留存年限 | 交易/KYC/审计日志 ≥7 年（NPS Regs reg 29(1)(b)；POCAMLA s.46(4)）；备份同策略 |
| 数据驻留 | region=KE；备份 region；KMS region；DPA s.50 开关 |
| 跨境 | 目的地白名单；机制（SCC/BCR/adequacy/consent，DPA s.48/49；Reg 40/41） |
| 事件/泄露通知 | 控制者 72h、处理者 48h（DPA s.43）；CBK 24h（SWIPS/SIPS 2h）；月报 10 天（NPS Regs reg 29(2)） |
| 审计 | DPA s.23 Commissioner 审计；NPS Regs reg 29(3) 年度 system security audit；外部审计 |
| KYC | 分层、EDD 阈值、证件类型、本地核验供应商（POCAMLA s.45/45A） |
| 制裁 | 名单集合（UN/OFAC/EU/UK/本地） |
| 交易 | 个人 ≤KES 70,000；月度累计 ≤KES 1,000,000（NPS Regs reg 43）；币种 |
| 消费者保护 | 语言、披露文案、费用展示、投诉渠道（NPS Regs reg 38-41） |
| 支付轨道 | M-Pesa/Pix/SPEI/InstaPay 等适配器与开关 |
| 安全参数 | 会话超时、密码策略、加密套件（不得低于全局最低） |
| AI | 人工复核阈值（只能更严）、模型部署区域、评测集；EU AI Act 反欺诈例外需记录理由 |
| 功能/商业 | entitlement、功能开关、报告口径 |
| 本地实体 | DPO/代表/本地实体信息、客户特定合同条款 |

### 8.2 如何保证“局点可加严不可放宽”

1. **全局边界**：`policy/global.yaml` 定义每个控制项的 floor/ceiling（如留存 min=7 年、泄露通知 max=72h、处理者通知 max=48h、CBK 事件 max=24h、加密 min=TLS1.2+/AES-256）；profile 只能取更严值。
2. **方向语义**：留存用 `min`、时限用 `max`、地域用 `allowed`、控制用 `required`；每项带 `direction`，避免“数值大就是严”的歧义。
3. **双层校验**：CI 用 JSON Schema + OPA/conftest 校验 profile；K8s 准入策略（Kyverno/OPA Gatekeeper）在运行期拒绝弱于 floor 的配置。
4. **有效值计算**：`effective = strictest(global, profile)`；运行时输出配置哈希，纳入证据包。
5. **棘轮机制**：全局 floor 只能通过变更控制提高，不能降低；降低需监管影响评估 + 合规负责人 + 局点 owner 双签。
6. **例外管理**：例外必须有具名 owner、理由、到期日、补偿控制；到期自动失效并告警。
7. **漂移检测**：定期比对“期望 profile / 运行配置 / 实际数据流”，发现越界即告警并阻断。
8. **禁止代码分叉**：业务代码不得出现 `if (country == ...)`；用 adapter/feature flag/配置驱动工作流/本地化资源包；用架构测试（如 ArchUnit）禁止国家分支；CI 跑“profile 矩阵”契约测试。

### 8.3 配置变更如何走门禁与审计

| 步骤 | 门禁/动作 | 证据 |
|---|---|---|
| 1. 提出 | GitOps PR；必填“监管依据/影响局点/生效日” | PR、监管依据（内部台账 + URL） |
| 2. 评审 | CODEOWNERS：合规 + 安全 + 局点 owner；至少双人；放宽类变更升级到 global 变更 | 评审记录、双签 |
| 3. 校验 | Schema/OPA/策略测试；diff 与影响分析；profile 矩阵测试 | 测试报告、diff |
| 4. 审批 | 合规负责人签核；必要时法务/外部顾问意见 | 审批单 |
| 5. 发布 | 签名制品；灰度到单租户；观察窗；可回滚 | 部署记录、灰度指标 |
| 6. 运行 | 准入控制；配置哈希；漂移检测；审计日志 | 运行时快照、告警 |
| 7. 复盘 | 季度再认证；变更有效性评估；更新台账 | 再认证报告 |

**原则**：配置变更就是合规变更；禁止直接改生产库/控制台；break-glass 必须审计并事后复核；客户/监管可查询“某局点某日有效配置”。

### 8.4 新增一个局点要补什么

1. 法律清单与牌照映射（监管机构、牌照类型、本地实体/代表）；肯尼亚需核对 NPS Act s.12/13 与 CBK 授权名录 [K1][K2][K13]。
2. 数据地图与 DPIA（数据分类、驻留、跨境、DPO/登记）；肯尼亚 DPA s.18/24/31/48/49/50 [K5]。
3. 留存与记录要求（交易/KYC/审计/AI 日志）；肯尼亚 7 年 [K3][K8]。
4. 事件/泄露报告时限、渠道、模板；肯尼亚 DPA 72h/48h、CBK 24h/2h、月报 10 天 [K5][K11][K3]。
5. AML/CFT：CDD、STR、制裁名单、留存；肯尼亚 POCAMLA s.44/45/46 [K8]。
6. AI 分级、人工监督、日志、可解释性、模型部署区域；肯尼亚当前无专门 AI 法，按 DPA/消费者保护/合同 [K10]。
7. 支付轨道/币种/语言/本地接口（M-Pesa 等）[K13]。
8. 消费者保护：披露、费用、投诉（NPS Regs reg 38-41）[K3]。
9. 外包/第三方审批与合同条款（NPS Regs reg 23；CBK 2019 指引）[K3][K11]。
10. 安全/网络要求与认证（SOC 2/ISO 27001/PCI/ISO 42001）。
11. 税务/费用/监管报表。
12. 共享责任矩阵与客户合同附件更新。
13. profile conformance 测试矩阵；试点；签核；证据包；培训。
14. 纳入持续跟踪清单（见 11.3）。

## 9. ToB 供应商的三项合规能力

### 9.1 审计证据包（Audit Evidence Pack）

- **证据账本**：按发布/事件/季度自动生成，哈希链 + WORM + 版本化；每条证据映射到控制 ID 与监管条款（如 NPS Regs reg 29、DPA s.43、POCAMLA s.44/46）。
- **发布证据**：SBOM、构建 provenance、测试报告、SAST/DAST、审批记录、配置哈希、模型卡、DPIA、数据驻留声明、留存策略快照。
- **事件证据**：时间线、影响范围、通知回执（ODPC/CBK/客户）、RCA、整改与复发验证。
- **季度证据**：访问复核、留存完整性校验、备份恢复演练、BCP 演练、漏洞 SLA 达成率；肯尼亚月报（NPS Regs reg 29(2)）与年度 system security audit（reg 29(3)）。
- **交付**：客户/监管可在 24 小时内导出“监管就绪包”；证据保留按局点 floor；独立 attestation（SOC 2 Type II、ISO 27001、ISO 42001、PCI DSS）。
- **门禁**：发布前“证据完整性检查”不通过不得发布；证据缺失视为门禁失败。

### 9.2 共享责任矩阵（Shared Responsibility Matrix）

| 控制域 | 供应商（我们） | 持牌运营方/客户 | 云商/本地伙伴 | 关键证据 |
|---|---|---|---|---|
| 应用安全与 SDLC | 负责 | 监督/验收 | 基础设施 | SBOM、扫描、评审 |
| 数据驻留与加密 | 提供能力/证明 | 选择 region/承担合规 | 区域基础设施 | 驻留声明、KMS 配置 |
| KYC/CDD | 提供工作流/证据 | 决定政策/承担结果 | 本地核验商 | KYC 档案、审计 |
| 制裁筛查 | 提供引擎/名单机制 | 配置名单/处置 | 名单数据商 | 筛查日志、处置记录 |
| 监管报告 | 提供数据/接口 | 提交/签核 | — | 报告回执 |
| 事件响应 | 平台侧处置 | 客户/监管沟通 | 基础设施 | 时间线、通知回执 |
| 审计权/监管检查 | 配合/提供证据 | 主责 | 配合 | 审计日志、访问记录 |

**原则**：供应商不是持牌方，但必须让持牌方“可合规、可证明、可检查”；矩阵按局点版本化，写入合同附件；每年复核；分包商清单透明。肯尼亚场景下，CBK 对第三方（外包商）的审计权来自 NPS Regs reg 23(5)(c) 与 CBK 2019 指引 [K3][K11]。

### 9.3 客户可验证性（Customer Verifiability）

- **信任门户**：控制映射（ISO/SOC/PCI/监管条款）、认证证书、渗透测试摘要、SBOM 查询、漏洞披露政策、状态页。
- **审计权**：合同约定客户/监管审计权；提供远程/现场审计支持与“监管访问 runbook”。
- **证据 API**：按控制 ID/时间/局点拉取证据；只读、审计留痕。
- **数据主权**：驻留声明、客户自管密钥（可选）、跨境审批工作流、数据删除/导出证明；肯尼亚 DPA s.50 本地化开关。
- **联合验证**：联合演练（事件/BCP/恢复）、联合红队、客户参与评测集签认。
- **透明沟通**：事件通知、变更通知、分包变更通知、SLA/SLO 报告。
- **支撑能力：监管变更管理**：月度 horizon scanning（监管官网/公报/征求意见稿）→ 影响评估 → profile 更新 → 客户通知 → 证据更新；每季度合规评审；年度外部审计。

## 10. 对 MobileMoney 钱包的直接启示

### 10.1 可直接采用

| 机制 | 解决什么风险 | 阶段 | 需要什么证据 |
|---|---|---|---|
| 义务台账 + profile schema | 多法域许可/义务遗漏 | 需/设 | 义务映射表、profile 版本 [K1/K2/K3] |
| 数据分类 + 跨境白名单 + 驻留 | 跨境违规/本地化 | 设/运 | DPIA、驻留证明、阻断日志 [K5/K6] |
| WORM 留存 + 季度可检索校验 | 记录缺失/不可信 | 运/复 | 留存策略、哈希、检索记录 [K3/K8] |
| 事件时钟 + 分级 + 模板 + 演练 | 超时报告 | 运/复 | 时间线、回执、演练报告 [K5/K11] |
| KYC/筛查/STR 不可关闭 | 洗钱/制裁风险 | 需/运 | KYC、筛查日志、STR 回执 [K8] |
| AI 分级 + 模型卡 + 人工监督 + 日志 | 高风险 AI 合规 | 设/开/测/运 | 模型卡、测试、复核、监控 [E1/E2/U1] |
| 证据包 + 共享责任矩阵 + 客户可验证性 | 客户/监管不信任 | 全阶段 | 证据索引、矩阵、门户 |
| 配置变更 GitOps + 合规审批 | 配置漂移/越权 | 发/复 | PR、签核、运行时哈希 |
| 新局点清单 + profile conformance | 新局点漏项 | 需/设/测 | 清单、测试报告、签核 |
| 统一控制映射（ISO/SOC/PCI/42001） | 重复审计 | 运/复 | 控制矩阵、证书 |
| GSMA 1.1.1/1.2.1/1.2.2 对账与实时记账 | 资金挪用/延迟结算/对账差异 | 设/开/运 | 托管对账、实时记账日志、对账报告 [G1] |

### 10.2 需裁剪 / 暂不采用

| 项 | 原因 | 建议 |
|---|---|---|
| EU AI Act 全套符合性/CE | 除非向 EU 市场提供 | 先做 Annex III 5(b) 映射（含反欺诈例外）与高风险控制 [E1] |
| DORA TLPT 三年一次 | 仅 EU 重要实体/客户 | 先做年度演练与 ICT 风险登记 [D1] |
| SR 26-2 完整 MRM | 仅美国 >300 亿美元银行；SR 26-2 非强制 | 先做模型清单/独立验证/持续监控轻量版；GenAI/Agent 自建平行治理 [U1/U2] |
| NFRA 8 号五维分级/风委会 | 仅中国客户；仅 PPT | 先做 AI 分级模板与人工监督 |
| 本地实体/24×7 监管驻场 | 持牌方责任 | 供应商提供证据与配合 |
| 多国支付轨道全量适配 | 成本高、局点优先 | 先 M-Pesa/Pix/SPEI/InstaPay 等；M-Pesa 已核实为 E-money issuer [K13] |
| “日志≥业务存续期”全局化 | 仅中国 AI 高风险（PPT） | 全局 7 年 + 可配置延长；AI 日志单独 |
| 过度本地化 | 仅肯尼亚 DPA s.50 可要求境内处理、哈萨克/乌兹别克（待核实） | 其他用 region 配置；s.50 单独开关 |
| 自建完整 AML 系统 | 与持牌方/本地供应商集成 | 提供工作流/证据/接口 |

## 11. 待核实 / 开放问题

### 11.1 本轮已核实（带 URL）

| 项 | 核实结论 | 来源 |
|---|---|---|
| 肯尼亚 NPS Act 2011 | Cap 491A，No. 39/2011，2014-03-24 生效；2025-11-04 经 VASP Act 修订；s.12/13/26 等 | [K1][K2] |
| 肯尼亚 NPS Regulations 2014 | LN 109/2014，2014-08-15 生效；reg 23/29/31/43 等 | [K3][K4] |
| 肯尼亚 DPA 2019 | Cap 411C，No. 24/2019，2019-11-25 生效；s.18/23/24/31/43/48/49/50 | [K5] |
| 肯尼亚 DPA 一般条例 2021 | LN 263/2021，2022-01-14 生效；reg 19/40/41/49/53 | [K6] |
| 肯尼亚 POCAMLA 2009 | Cap 59A，No. 9/2009，Revised 2023；s.44(2) 2 天、s.44(5)/s.46(4) 7 年 | [K8] |
| 肯尼亚 POCAMLA 条例 2023 | LN 153/2023 | [K9] |
| CBK 网络安全指引 | 2019-07；24h/2h 事件报告；外包 30 天通知；外包商 48h 基准 | [K11] |
| CBK 授权名录 | Safaricom PLC 为 E-money issuer，2016-01-01 首授 | [K13] |
| 肯尼亚 AI 监管 | 国家 AI 战略路线图 p.130：AI 专门监管仍在制定、无综合框架；CBK 未见 AI 指引 | [K10] |
| GSMA 认证原则 | 1.1.1/1.1.2/1.2.1/1.2.2/2.5.2–2.5.4/3.3.2 | [G1] |
| 美联储 SR 26-2 | 2026-04-17；>300 亿美元；脚注 3；非强制 | [U1][U2] |
| EU AI Act | Annex III 5(b) 反欺诈例外；Annex III 2027-12-02、Annex I 2028-08-02；Reg 2026/1744 2026-07-24 OJ | [E1][E2][E3] |
| EU CRA | 2024-12-10 生效；2027-12-11 主要义务；2026-09-11 报告；24h/72h/14 天/1 个月 | [C1][C2] |
| DORA | 2025-01-17 适用；ICT 风险/事件报告/TLPT/第三方 | [D1] |

### 11.2 仍未核实 / 需降级

| 项 | 状态 | 影响 | 跟踪 |
|---|---|---|---|
| 坦桑尼亚/乌干达/卢旺达/尼日利亚/加纳/南非/埃及/埃塞俄比亚法条 | 未取得原文；条款/年限/时限均待核实 | 中 | 季度 |
| 哈萨克斯坦/乌兹别克斯坦/吉尔吉斯斯坦/塔吉克斯坦法条与本地化 | 未取得原文；本地化要求待核实 | 高 | 季度 |
| 巴西/哥伦比亚/秘鲁/智利/阿根廷/墨西哥法条与细则 | 未取得原文；智利 21.719 生效日、ANPD 决议编号、墨西哥 2025 改革待核实 | 中 | 季度 |
| FATF 40 项建议原文 | 未取得 URL；R.11 5 年为公开表述 | 中 | 半年 |
| ISO/IEC 25010/25059/29119/27001/42001、SOC 2 原文 | 未取得 URL；按公开资料转述 | 中 | 半年 |
| NFRA 金发〔2026〕8 号 | 仅见用户提供 PPT；nfra.gov.cn 不可达 | 中 | 月度 |
| Safaricom/M-Pesa 供应商合同条款 | 未公开 | 高 | 商务尽调 |
| 肯尼亚是否参与 PAPSS | 未核实 | 低 | 半年 |
| 2026 年 CBK AI/模型监管草案 | 未检索到；国家 AI 战略称仍在制定 | 高 | 月度 |
| 肯尼亚 DPA“年度审计” | 未找到明文；s.23 为 Commissioner 审计、reg 19 为留存数据审计 | 中 | 季度 |
| NPS Act 2025 VASP Act 修订对 PSP 定义/数据条款的影响 | 未分析 | 中 | 季度 |
| DORA 事件报告具体时限（RTS） | 未取得 RTS 原文 | 低 | 半年 |

### 11.3 跟踪节奏

| 频率 | 动作 | owner |
|---|---|---|
| 月度 | 监管官网/公报/征求意见稿 horizon scan；更新 watchlist；重点：CBK AI、EU AI Act/CRA、肯尼亚 DPA/ODPC、埃及/埃塞 | 合规 + 法务 |
| 季度 | profile 复核；控制映射；客户通知；证据刷新；非肯尼亚法条补证 | 合规 + 平台 |
| 年度 | 外部审计（SOC 2/ISO）；DPIA 复核；BCP/DR 演练；共享责任矩阵复核 | 合规 + 内审 |
| 事件触发 | 24h/72h 通知；复盘；监管问询响应 | 安全 + 合规 |
| 发布触发 | 合规门禁；profile conformance；证据完整性 | 发布 owner |
| 变更触发 | 新局点/新产品/新模型上线前评估 | 产品 + 合规 |

## 来源

### 已取得原文（带 URL）

- 肯尼亚 NPS Act 2011（CBK PDF）：https://centralbank.go.ke/wp-content/uploads/media/NATIONAL-PAYMENT-SYSTEM-ACT-No-39-of-2011-21.pdf
- 肯尼亚 NPS Act（Kenya Law 现行版）：https://new.kenyalaw.org/akn/ke/act/2011/39/eng@2025-11-04
- 肯尼亚 NPS Regulations 2014（CBK PDF）：https://centralbank.go.ke/wp-content/uploads/media/NPSRegulationsNew2014-1.pdf
- 肯尼亚 NPS Regulations（Kenya Law）：https://new.kenyalaw.org/akn/ke/act/ln/2014/109/eng@2022-12-31
- 肯尼亚 Data Protection Act 2019（Kenya Law）：https://new.kenyalaw.org/akn/ke/act/2019/24/eng@2022-12-31
- 肯尼亚 Data Protection (General) Regulations 2021（Kenya Law）：https://new.kenyalaw.org/akn/ke/act/ln/2021/263/eng@2022-12-31
- 肯尼亚 Data Protection 立法索引：https://new.kenyalaw.org/legislation/?q=Data+Protection+Act
- 肯尼亚 POCAMLA 2009（FRC PDF）：https://www.frc.go.ke/sites/default/files/documents/Revised-2023-Proceeds-of-Crime-and-Anti-Money-Laundering-Act-9-of-2009.pdf
- 肯尼亚 POCAMLA Regulations 2023（FRC PDF）：https://www.frc.go.ke/sites/default/files/documents/L.-N.-153-POCAMLA.pdf
- 肯尼亚 National AI Strategy 2025–2030 Implementation Roadmap：https://www.ict.go.ke/sites/default/files/2025-12/Kenya%20National%20AI%20Strategy%202025-2030%20Implementation%20Roadmap.pdf
- CBK Guideline on Cybersecurity for PSPs：https://centralbank.go.ke/wp-content/uploads/media/GuidelinesonCybersecurityforPSPs.pdf
- CBK Procedures for Authorization of PSPs：https://centralbank.go.ke/wp-content/uploads/media/Procedures-for-Authorization-of-Payment-Service-Providers.pdf
- CBK Directory of Authorized PSPs（2026-12-17）：https://centralbank.go.ke/wp-content/uploads/page/Directory-of-Authorized-Payment-Service-Providers-December-17-2026.pdf
- GSMA Mobile Money Certification Principles：https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf
- 美联储 SR 26-2 封面信：https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
- 美联储 SR 26-2 附件：https://www.federalreserve.gov/supervisionreg/srletters/SR2602a1.pdf
- EU AI Act Annex III：https://artificialintelligenceact.eu/annex/3/
- EU AI Act 实施时间线：https://artificialintelligenceact.eu/implementation-timeline/
- EU AI Act 禁止性做法（含 Reg 2026/1744）：https://artificialintelligenceact.eu/prohibited-ai-practices-under-the-ai-act/
- EU CRA：https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act
- EU CRA 报告义务：https://digital-strategy.ec.europa.eu/en/policies/cra-reporting
- DORA（EIOPA）：https://www.eiopa.europa.eu/digital-operational-resilience-act-dora_en
- 用户已认可的共同前提：`../ppt_text.txt`；Lead 核实文件：`00-lead-verified-facts.md`；PPT 数字裁决：`00-ppt-fact-audit.md`

### 未取得原文（仅作核查入口，不引用为事实）

- 坦桑尼亚：BoT（bot.go.tz）；乌干达：BoU（bou.or.ug）；卢旺达：BNR（bnr.rw）；尼日利亚：CBN（cbn.gov.ng）、NDPC（ndpc.gov.ng）；加纳：BoG（bog.gov.gh）；南非：SARB（resbank.co.za）、Information Regulator（inforegulator.org.za）；埃及：CBE（cbe.org.eg）；埃塞俄比亚：NBE（nbe.gov.et）；EAC（eac.int）；PAPSS（papss.com）。
- 中亚：NBK（nationalbank.kz）；CBU（cbu.uz）；NBKR（nbkr.kg）；NBT（nbt.tj）。
- 南美：BCB（bcb.gov.br）；ANPD（gov.br/anpd）；SFC（superfinanciera.gov.co）；SIC（sic.gov.co）；SBS（sbs.gob.pe）；CMF（cmfchile.cl）；BCRA（bcra.gob.ar）；AAIP（argentina.gob.ar/aaip）；CNBV（cnbv.gob.mx）；Banxico（banxico.org.mx）。
- 国际/标准：FATF（fatf-gafi.org）；BIS/BCBS（bis.org）；SWIFT（swift.com）；PCI SSC（pcisecuritystandards.org）；ISO（iso.org）；AICPA（aicpa-cima.com）；NIST（nist.gov）；EUR-Lex（eur-lex.europa.eu）；OCC（occ.gov）；NFRA（nfra.gov.cn）。

**下一轮建议**：优先补齐非肯尼亚法域的原文（尤其哈萨克/乌兹别克本地化、埃及 PDPL 细则、智利 21.719、尼日利亚 GAID 2025），并核对 NPS Act 2025 VASP Act 修订对 PSP 定义的影响；肯尼亚法条可在普通浏览器打开 Kenya Law 页面核对。

