# MM-04 多国监管与标准到门禁的映射：非洲、中亚、南美与支付行业专项标准

> 调研线：MM-04 多国监管与标准到门禁的映射 ｜ 日期：2026-12-28 ｜ 状态：调研稿

> 范围说明：中国、美国、欧盟的监管与通用 AI 标准已由主报告 4.1/7.2/7.4 与 `research/04-standards-governance.md` 覆盖，本文不复述；本文聚焦非洲（肯尼亚为重点）、中亚、南美，以及移动货币/支付行业专项标准。公开资料截至 2026-12-28。

## 0. 一页摘要

1. **肯尼亚正处在“新旧规则切换窗口”。** 现行有效的是《国家支付系统法》2011 及其 2014 年条例、CBK/PG/16 外包指引（2013）、2017 年银行网络安全指引与 2019 年 PSP 网络安全指引；2026-09-10 CBK 一次性发布 27 份修订版审慎指引及《人工智能》《网络安全》《第三方技术服务提供者》三份指引草案，草案注明 2027-01-01 生效，意见已于 2026-11-07 截止，**截至本文日期未核实是否已定稿**（待核实 #1）。
2. **“移动金融服务渠道或技术”在肯尼亚被明示列为“重大外包”示例**，持牌方须事先取得 CBK 批准；2026 草案进一步要求关键技术服务安排签约前获批、合同必备条款（SLA、审计与监管访问、数据所有权、分包、事件通知、退出）、年度独立渗透测试与云专项要求（数据位置、集中度、共享责任矩阵、退出策略）。钱包供应商必须能“被审计、被访问、可退出”。
3. **数据本地化呈“东非宽、西非严”的梯度。** 肯尼亚 CBK 外包指引未设本地化规则，跨境取决于《数据保护法》第 48 条与 ODPC 跨境传输指引；坦桑尼亚要求数据中心建在境内、境外主数据中心不得外包；尼日利亚 CBN 2026-06-15 通函要求支付交易数据在境内存储和管理，2027-01-01 起执行；哈萨克斯坦、乌兹别克斯坦有个人数据本地存储立法。产品必须把“数据驻留”做成可按局点配置的门禁，而非一次性架构决策。
4. **审计日志与留痕是最普遍的硬要求。** 肯尼亚 NPS 条例要求“从发起到完成的准确、可完全访问的交易审计轨迹”、交易记录至少保存 7 年、每月向 CBK 报告欺诈与重大中断、每年提交独立系统安全审计报告；埃及要求银行与支付服务商之间的数据交换经加密专线/VPN；巴西要求 Pix 参与者 24×7 SOC 与半年一次渗透测试。
5. **业务连续性要求以“年度演练 + 24 小时报告”为共同模式。** 肯尼亚 2026 草案要求年度 BIA 明确 RTO/RPO、至少年度测试、重大事件 24 小时内报告；坦桑、巴西、墨西哥均有年度测试与事件报告要求。RTO/RPO 演练证据应作为发布与运行阶段的固定产物。
6. **行业专项标准以 GSMA 移动货币认证（MMC）为“公共底线”。** 8 项原则、近 300 项准则、独立评估师评估；其中“人员与合作伙伴管理”“系统安全”“数据隐私”三项与供应商直接相关。PCI DSS v4.0.1 是钱包涉及卡数据时的强制基线（原“未来生效”条款已于 2025-03-31 起全部强制）。
7. **AI 治理在目标市场“规则未定、方向已明”。** 肯尼亚 CBK 草案把智能体 AI 定为高风险、要求部署前批准与人工复核权；ODPC 2026-07 AI 指引要求高风险 AI 强制 DPIA 与定期算法审计；非盟《大陆 AI 战略》（2024-07）与肯尼亚《AI 战略 2025–2030》为政策层；巴西 AI 法案仍待审议。【判断】现阶段应以“证据先行”策略建设 AI 清单、模型卡、人工复核与审计日志，等待规则落地后直接复用。

## 1. 阅读说明

- **证据分级**：【原文】= 本次直接抓取到法规/标准文本或官方页面检索片段；【转述】= 二手来源（律所、咨询、媒体）引用原文，未直接核对全文；【建议】= 作者判断，不是监管强制。
- **阶段**：对应章程七阶段——需求 / 设计 / 开发 / 测试 / 发布 / 运行 / 复盘。
- **落地方式**：**产品内建** = 写进钱包产品的代码、配置、流水线或运维能力，可随版本交付到每个局点；**项目侧** = 由持牌方或交付项目通过流程、合同、组织与文档补齐，供应商提供输入与证据。
- **适用范围提醒**：多数银行类指引（PG、CBK/PG/16、2026 草案）直接约束的是《银行法》下持牌机构；M-Pesa 类移动货币运营商依《国家支付系统法》持牌，其自身义务来自 NPS 条例与 PSP 网络安全指引，但银行合作伙伴、托管银行与监管实践会把银行类要求传导到同一套系统上。【判断】

## 2. 肯尼亚（重点）

### 2.1 现行有效框架

| 文件 | 性质 | 与钱包系统直接相关的要点 | 证据 |
|---|---|---|---|
| 《国家支付系统法》2011（Cap 491A）[NPS Act](http://kenyalaw.org:8181/exist/rest//db/kenyalex/Kenya/Legislation/English/Acts%20and%20Regulations/N/National%20Payment%20System%20Act%20-%20No.%2039%20of%202011/docs/NationalPaymentSystemAct39of2011.pdf) | 法律 | 未经 CBK 授权不得经营支付服务；PSP 授权须证明系统与治理“有效、可问责、透明” | 【原文】片段 |
| 《国家支付系统条例》2014（LN 109）[NPS Regs 2014](https://new.kenyalaw.org/akn/ke/act/ln/2014/109/eng@2022-12-31) | 法规 | 第 27 条：保障服务安全、稳健与运行可靠的操作安排与应急安排；第 29 条：系统须提供“从发起到完成的准确、可完全访问的交易审计轨迹”，交易记录至少保存 7 年，每月向 CBK 报告欺诈、重大服务中断与重大安全事件，每年提交独立审计机构的系统安全审计报告；第 54 条：对指定支付系统的“重大变更或增强”须提前 30 天报 CBK 批准 | 【转述】（[Ostorlab 引文](https://ostorlab.co/solutions/banking-regulations/kenya-cbk)、[条例全文 PDF](https://dfsobservatory.com/sites/default/files/NPSRegulations2014.pdf)） |
| CBK《支付服务商网络安全指引》2019-07 [PSP Cybersecurity Guideline](https://www.centralbank.go.ke/2019/07/05/cybersecurity-guideline-for-payment-service-providers/) | 监管指引（依 NPS 法第 31(2)(b) 条） | 第 3.2.5 节：无有效持续监控时，对所有关键网络资产进行季度漏洞扫描、年度渗透测试、半年一次漏洞评估 | 【原文】官方页 +【转述】条款编号 |
| CBK《银行网络安全指引》2017-08 | 监管指引 | 至少每年一次独立网络威胁测试；外部审计把威胁与漏洞评估、全面渗透测试纳入 IT 审计范围并向董事会与 CBK 年报；重大事件 24 小时内通知 CBK 并提交季度报告；第三方须符合法律法规，外包须尽职调查、书面协议、持续监控与含安全/可用性/罚则的 SLA | 【转述】（Ostorlab 引文） |
| CBK/PG/16 外包指引（2013） | 审慎指引 | 不得外包核心管理职能；“重大活动”外包须事先获 CBK 批准，其中包括信息系统管理与维护；**提供移动金融服务渠道或技术被列为重大外包示例** | 【转述】（[Chambers Fintech 2025](https://chambers.com/downloads/gpg/964/fintech-2025.pdf)、Ostorlab 引 PG/16 第 4.1.4、4.5 节） |
| CBK《风险管理指引》2013-01 | 审慎指引 | 董事会监督的 ICT 风险管理框架、ICT 风险政策、信息安全计划；漏洞扫描与渗透测试为点名的两类工具 | 【转述】 |
| 《数据保护法》2019（Cap 411C）[DPA 文本](http://libraryir.parliament.go.ke/server/api/core/bitstreams/edb5bbb9-20e9-4528-bd30-c8091cf595f5/content) | 法律 | 第 25 条：默认数据保护（data protection by design and by default）；第 41–42 条：技术与组织安全措施（假名化、加密、事件后恢复可用性、验证措施有效性）；第 48 条：跨境传输须满足充分性认定、适当保障或必要性之一 | 【原文】片段 |
| ODPC《跨境数据传输指引》[2026-04 版](https://www.odpc.go.ke/wp-content/uploads/2026/04/Guidance-Note-on-Cross-border-Data-Transfers.pdf) | 监管指引 | 传输依据：充分性认定、适当保障（含有约束力的公司规则 BCR）、必要性（合同履行等）；无上述依据时须取得数据主体明示同意 | 【原文】片段（2026-09 另有更新版，待核实 #3） |
| ODPC《人工智能指引》2026-07 [AI Guidance Note](https://www.odpc.go.ke/wp-content/uploads/2026/07/AI-Guidance-Note.July-2026.pdf) | 监管指引 | 适用于 AI 开发者、部署者与“以服务形式采购 AI”的组织；高风险 AI（含信用评分与金融决策）最低要求：强制 DPIA、DPO 参与、对自动化决策的有意义人工复核、定期算法审计；确认数据主体不受纯自动化决策的权利 | 【原文】片段 |

**勘误**：任务说明中的“CBK Payment Service Provider Regulations（2023）”在 Kenya Law、CBK 官网及多家律所 2025–2026 年解读中均未检索到；上述来源一致以 NPS 条例 2014 为现行条例（待核实 #2）。

### 2.2 2026-09-10 CBK 草案包（拟 2027-01-01 生效）

2026-09-10 CBK 发布[征求意见公告](https://www.centralbank.go.ke/wp-content/uploads/2026/09/Public-Notice-Invitation-for-Comments-from-the-Public-on-the-Draft-Revised-Prudential-Guidelines-Risk-Management-Guidelines-Guidance-Notes-and-the-Domestic-Systemically-Important-Banks-.pdf)，一次性修订 27 份审慎指引（PG）、风险管理指引（RMG），并新增三份指引草案；意见截止 2026-11-07，多数草案注明 2027-01-01 生效并取代 2013 年版（[Bowmans 解读](https://bowmanslaw.com/insights/kenya-central-banks-draft-prudential-guidelines-and-related-banking-frameworks/)）。与钱包系统相关的部分：

| 草案 | 要点（据 Bowmans/TLY 转述） | 对供应商的含义【建议】 |
|---|---|---|
| PG16《第三方服务提供者》 | 数据中心、云（IaaS/PaaS/SaaS）、网络安全服务等“重大安排”须事先书面批准；非重大安排提前 14 天通知；不得外包核心管理职能；分包须通知；第三方登记册与年度报告（每年 1 月 5 日前）；**现有合同无 grandfathering，须自评** | 交付物中应含可供持牌方提交 CBK 的“第三方尽职调查包” |
| 《第三方技术服务提供者指引》（2026-08） | 董事会责任、尽职调查、合同必备条款（SLA、审计与监管访问、数据所有权、分包、事件通知、退出）、数据处理协议、跨境传输告知客户、对 TSP 安排的年度独立渗透测试；云专项：数据位置、集中度、共享责任矩阵、退出策略；**关键 TSP 安排签约前须获 CBK 批准**；年度 TSP 登记册 | 钱包供应商即 TSP：需提供审计报告、渗透测试报告、共享责任矩阵、退出方案 |
| 《网络安全指引》（2026-08，更新 2017 版） | 董事会批准的网络安全战略与年度复核；CISO 进入高级管理层；VA/PT 与年度独立网络威胁测试；红队；MFA 与最小权限；所有外包协议视为关键基础设施；重大事件 24 小时通知、季度事件报告 | 产品需支持 MFA、最小权限、日志导出与事件时间线 |
| 《人工智能指引》（2026-08） | 适用银行、小额信贷机构、征信局、汇款机构、非吸存放贷机构与 NOHC；董事会批准的 AI 战略/政策/风险框架；智能体 AI 定为高风险并须强化治理与独立审查；**部署 AI 系统前须获 CBK 批准**（第 4.7(d) 条）；客户披露、事先同意、每次 AI 系统更新通知、按请求解释、人工复核权；AI 登记册、24 小时事件通知、年度内外部审计；生成式 AI 与模型风险管理多用 “should”（[TLY 逐条解读](https://www.theleveragedyears.com/ai-regulation-news/kenya-cbk-draft-ai-guidance-note-banking-human-review-2026)） | 任何 AI 功能（风控、反欺诈、客服）须进入持牌方 AI 登记册；保留决策日志与人工复核入口 |
| PG14《业务连续性管理》 | 年度 BIA 并明确 RTO/RPO；IT 灾备与网络韧性；至少年度测试；BCP 启动 24 小时内报告 CBK | 演练记录须可交付 |
| PG27《运营风险与运营韧性》 | 重要业务服务与关键运营映射、影响容忍度、ICT/网络与第三方依赖管理、情景与反向压力测试、参与行业演练、重大事件 24 小时报告 | 提供“重要业务服务—依赖”映射数据 |

**另有一项在途立法**：《2026 国家支付系统法案》草案于 2026-09-21 起公开征求意见（至 10-09），拟废止 2011 年法案、引入十类牌照、罚款上限 2000 万肯先令，牌照审查标准明确包含“数据处理能力是否充分”与“系统的完整性与韧性”（[草案文本](https://www.treasury.go.ke/sites/default/files/Notices/21092026%20-%20DRAFT%20NATIONAL%20PAYMENT%20SYSTEM%20BILL%202026%20-%20FOR%20PUBLIC%20PARTICIPATION.pdf)、[Legal500 解读](https://www.legal500.com/intelligence/kenya/finance-and-banking/a-new-era-for-payments-kenyas-draft-national-payment-system-bill-2026)）。截至本文日期尚未提交议会表决（待核实 #1）。

## 3. 其他非洲市场（要点）

| 国家 / 监管机构 | 关键文件 | 数据本地化 | RTO/RPO 与连续性 | 外包 / 第三方 | 证据 |
|---|---|---|---|---|---|
| 坦桑尼亚 BoT | [BCM 指引 2021](https://www.bot.go.tz/Publications/Acts,%20Regulations,%20Circulars,%20Guidelines/Guidelines/en/2021063015270799.pdf)；外包指引 2021；[云计算指引 2023](https://www.bot.go.tz/Publications/Acts,%20Regulations,%20Circulars,%20Guidelines/Guidelines/en/2023122922132970.pdf)（2025 修订稿仍为草案） | **强**：主数据中心须设在坦桑尼亚（BCM 第 20 条）；境外主数据中心不得外包；云服务商基础设施在境外的不得承载关键任务系统 | 恢复站点须“足够远离”主站并自备发电；《支付系统（许可与批准）条例》2015 第 42 条要求 PSP 主数据中心在境内 | 云与非关键系统上云须事前批准；合同须经 BoT 批准 | 【转述】[CloudSpinx 逐条解读](https://cloudspinx.co.ke/blog/bank-of-tanzania-cloud-guidelines/)（含原文链接） |
| 乌干达 BoU | [《网络与技术风险管理指引》2024](https://www.bou.or.ug/bouwebsite/bouwebsitecontent/Supervision/Supervision-Guidelines-and-Circulars/2024/BOU-Guidance-Note-on-Cyber-and-Technology-Risk-Management-DECEMBER-2024.pdf)（2024-12-01 生效） | 未在检索片段中出现硬性本地化条款（待核实 #5） | 第 3.9 节“响应与恢复”；事件即时报告（附件 I）与季度报告（附件 II） | 第 3.3 节外包、第 3.4 节云计算；可要求服务商提供“信誉良好的独立审计师出具的鉴证报告”；第 3.6 节安全软件开发生命周期 | 【原文】目录与片段 |
| 尼日利亚 CBN / NDPC / NCC | [CBN 通函 2026-06-15](https://www.cbn.gov.ng/Out/2026/CCD/CIRCULAR%20ON%20INTRODUCTION%20OF%20MARKET%20STRUCTURE%20REQUIREMENTS,%20DATA%20LOCALISATION,%20ULTIMATE%20BENEFICIAL%20OWNERSHIP%20DISCLOSURE,%20AND%20SYSTEMIC%20OVERSIGHT%20MEASURES%20IN%20THE%20NIGERIA%20PAYMENTS%20SYSTEM.pdf)；[CBN 风险为本网络安全框架 2024](https://www.cbn.gov.ng/Out/2024/BSD/CBN%20Risk-Based%20Cybersecurity%20Framework%20for%20DMBs%20and%20PSBs_2024.pdf)；[NDPC GAID 2025](https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf) | **强**：在尼日利亚产生的支付交易数据须在尼日利亚存储和管理，2027-01-01 起执行（含移动货币运营商、转接机构、支付方案服务提供者、超级代理）；FAQ 进一步说明备份、灾备、归档、副本库不得位于境外，第三方远程支持须 CBN 批准（转述） | 网络安全框架：重大变更时开展漏洞评估；年度网络安全监管审查 | 外包不转移法律责任；跨境个人数据传输依 GAID 可用标准合同条款、BCR、充分性认定；“重大重要性”数据控制者每年 3-31 前提交合规审计回报 | 通函【原文】；其余【转述】（[Archer Protect](https://www.archerprotect.com/library/countries/nigeria/)） |
| 加纳 BoG | [外包指引 2024（11 月）](https://www.bog.gov.gh/wp-content/uploads/2024/11/Explanatory-Notes-to-Outsourcing-Directive.pdf)；[网络与信息安全指令 2018](https://www.bog.gov.gh/wp-content/uploads/2019/09/CYBER-AND-INFORMATION-SECURITY-DIRECTIVE.pdf)；2025-09 修订版仍为征求意见稿 | 未检索到硬性本地化条款（待核实 #5） | 合同须含尽快解决安全事件的承诺；须能监控云服务相关安全事件 | 不得外包至保密法妨碍 BoG 或外部审计访问的法域；合同须保证 BoG 直接、不受限的现场检查权（含分包商与集团内）；退出/过渡计划与数据返还/销毁；外包风险登记册定期报送；技术转移协议须在 GIPC 登记 | 【原文】片段 +【转述】（[Archer Protect](https://www.archerprotect.com/library/countries/ghana/)） |
| 赞比亚 BoZ | [《网络与信息风险管理指引》2023](https://www.boz.zm/BankofZambiaCyberandInformationRiskManagementGuidelinesGazetted31May2023.pdf)（2023-05-19 公报） | — | NIST CSF 五职能对齐 | 远程访问多因素认证；第三方访问须授权、监督与监控并保留审计轨迹；“适用或解释”（apply-or-explain）机制 | 【原文】片段 |
| 埃及 CBE | [支付系统运营商许可与登记规则](https://www.cbe.org.eg/-/media/project/cbe/page-content/rich-text/payment-system/payment-systems-and-services-oversight/rules-for-licensing-and-registration-of-payment-system-operators.pdf)；银行互联网服务规则 | 支付服务商使用营业场所外基础设施的，银行须先获 CBE 批准 | — | 银行与支付服务商之间的数据交换须加密并经专线或 VPN；银行系统接入互联网须 CBE 批准；2026-11 发布银行业网络安全框架第二版（转述） | 【原文】阿拉伯语片段 |
| 莫桑比克 BdM | 数据处理与存储规则（[2026-08-31 公报](https://gazettes.africa/akn/mz/officialGazette/government-gazette-series-i/2026-08-31/166/por@2026-08-31)）；《云计算条例》（Decree 72/2025） | 对信贷机构的数据中心与云服务设定处理与存储地点要求；全球性服务商提供的系统须事前获 BdM 授权 | — | 云服务合同须遵守 Aviso 与其他适用法规 | 【原文】葡语片段（细则待核实 #6） |

补充：尼日利亚 USSD 计费自 NCC 2025-03-13 裁定后转向终端用户计费（[NCC 裁定](https://ncc.gov.ng/sites/default/files/2025-04/USSD-DETERMINATION-2025.pdf)、[BusinessDay 2026-07 报道](https://businessday.ng/technology/article/why-your-bank-balance-no-longer-guarantees-ussd-success/)）；CBN 2026-03-10 发布自动化 AML/CFT/CPF 解决方案基线标准，要求年度独立模型验证与公平性审计（转述：[Nairametrics](https://nairametrics.com/2026/03/30/nigerias-new-anti-money-laundering-rules-are-among-the-worlds-best/)）。

## 4. 中亚与南美（要点）

| 国家 / 监管机构 | 关键文件 | 要点 | 证据 |
|---|---|---|---|
| 哈萨克斯坦 NBK / AIS | [《个人数据及其保护法》](https://www.gov.kz/uploads/2021/6/23/35431257090b0f168f624d97177b0477_original.230934.pdf) 第 12 条；[NBK 理事会 2016-01-28 第 34 号决议](https://adilet.zan.kz/rus/docs/V1600013256/compare)（含 [2025-02-20 第 6 号修订](https://nb.gov.kz/file/download/108502)） | **强本地化**：个人数据的存储须在位于哈萨克斯坦境内的数据库中；银行与从事部分银行业务的组织的信息系统须满足“安全与不间断运行要求”；支付组织须建立信息安全管理体系与独立于开发运维的信息安全部门 | 【原文】俄语片段 |
| 乌兹别克斯坦 CBU | [《个人数据法》2026-03-26 修订（ZRU-1125）](https://lex.uz/uz/docs/8104580)；[CBU 理事会 2024-04-24 第 13/1 号决定](https://lex.uz/en/acts/6933268) | 明确“须在乌兹别克斯坦境内存储”的个人数据清单，个人数据库须在国家登记册登记；支付系统运营商与支付服务提供者须保护支付信息与个人数据的机密性、完整性，限制接触人员数量 | 【原文】乌兹别克语/英语片段 |
| 吉尔吉斯斯坦 NBKR | NBKR 理事会 2021-12-22 第 2021-П-20/72-8（НПА）号决议；《数字法典》2026-02-06 起施行；《网络安全法》2024-07-17 第 121 号 | 银行信息安全要求覆盖软件全生命周期、漏洞管理与跨境数据传输 | 【转述】[AST Cyber Lab](https://astlab.kz/en/blog/kyrgyzstan-security-requirements) |
| 巴西 BCB / CMN / ANPD | [Res. BCB 85/2021](https://normativos.bcb.gov.br/Votos/BCB/202174/Voto_do_BC_74_2021.pdf)（含 [Res. BCB 448/2025](https://www.legisweb.com.br/legislacao/?id=488304) 修订）；[Res. CMN 4.893/2021](https://www.legisweb.com.br/legislacao/?id=455252)；[Res. BCB 498/2025](https://www.in.gov.br/en/web/dou/-/resolucao-bcb-n-498-de-5-de-setembro-de-2025-653545359)；[《SFN 安全手册 卷 II：Pix 安全》v6.01](https://www.bcb.gov.br/content/estabilidadefinanceira/cedsfn/Manual%20de%20Seguran%C3%A7a%20do%20SFN%20-%20Vol.II%20-%20v6.01.pdf)；[ANPD Res. 19/2024](https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd/resolucao-cd-anpd-no-19-de-23-de-agosto-de-2024) | 支付机构须建立网络安全政策并遵守数据处理/存储/云服务外包要求；相关服务外包须向 BCB 报备（CMN 4.873/2021 第 15 条）；**IT 服务提供者（PSTI）接入 RSFN 须在 BCB 注册**——直接约束 ToB 供应商；Pix 参与者须 HSM 密钥管理、24×7 SOC、半年一次渗透测试与事件演练；跨境个人数据传输自 2025-08-23 起适用 ANPD 标准合同条款 | 【原文】片段 |
| 秘鲁 SBS / MINJUSDH | [SBS Res. 3057-2022](https://busquedas.elperuano.pe/dispositivo/NL/1929393-1)；[D.S. 016-2024-JUS](https://lpderecho.pe/reglamento-ley-proteccion-datos-personales-decreto-supremo-016-2024-jus/) | IT 管理、信息安全管理或数据处理外包须评估威胁与脆弱性、确保合同安排使企业能履行条例义务；跨境数据流动以“充分保护水平”或“适当保障”为前提 | 【原文】片段 |
| 墨西哥 CNBV / Banxico | Circular Única de Bancos 网络安全条款；Fintech 法 | 每半年至少一次漏洞扫描与独立渗透测试；移动渠道认证、会话超时与锁定规则；上线前安全测试与代码分析 | 【转述】[Ostorlab](https://ostorlab.co/solutions/banking-regulations/mexico-cnbv) |
| 哥伦比亚 SIC | Ley 1581/2012；[SIC 2025 技术转移通告](https://sedeelectronica.sic.gov.co/sites/default/files/normativa/Circular%20Transferencia%20de%20Tecnologi%CC%81a%20v.7.pdf)；[SIC 2025 金融科技通告](https://sedeelectronica.sic.gov.co/sites/default/files/normativa/Circular%20Fintech%202025.pdf) | 涉及个人数据处理的技术转移（含 AI 方案）须事先评估风险；金融科技服务中的个人数据处理须遵守 Ley 1581 | 【原文】片段 |

## 5. 行业专项标准与 AI 治理动态

| 标准 / 框架 | 状态与要点 | 与钱包系统的关系【建议】 |
|---|---|---|
| GSMA 移动货币认证（Mobile Money Certification, MMC） | 2018 年启动；[8 项原则](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf)：资金保障、AML/CFT/反欺诈、人员管理、运营质量、系统安全、透明度、客户服务、数据隐私；[工具包](https://gsmamobilemoneycertification.com/mobile-money-certification-toolkit/)近 300 项准则（法文页称 600+ 指标，口径不一，待核实 #7）；由认证评估师独立评估，[政策与流程 v2.1（2021-06）](https://gsmamobilemoneycertification.com/wp-content/uploads/2021/12/MobileMoneyServiceCertificationPolicyandProcesses_FINAL_2.1_2021112339.pdf)；[2024 指引](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2024/04/Mobile_Money_Certification_Guidance.pdf)含“人员、代理与外包服务实体的管理” | 持牌客户若为 MMC 认证方，其“系统安全”“外包实体管理”评估会直接审到供应商；按原则建立证据可一次生产、多客户复用 |
| GSMA 移动货币 API 安全设计与实施指南；[FS.69 运营商 API 欺诈与安全指南 v1.0（2026-12）](https://www.gsma.com/solutions-and-impact/technologies/security/wp-content/uploads/2026/12/FS.69-Fraud-and-Security-Guidelines-for-Mobile-Operator-APIs-v1.0.pdf) | API 客户端认证（OAuth 2.0 bearer token / API key）、令牌校验、范围控制；运营商 API 的令牌劫持、权限提升、拒绝服务等风险 | 作为 API 网关与集成层设计的门禁基线 |
| PCI DSS v4.0.1 | 2024-06 发布的有限修订；v4.0 于 2024-12-31 退役，原“未来生效”条款自 2025-03-31 起全部强制（[PCI SSC](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1)） | 钱包若存储、处理或传输卡数据即适用；作为服务提供者需出具 AOC |
| ISO/IEC 27001:2022、ISO 22301:2019、ISO/IEC 42001:2023、ISO/IEC 23894:2023、NIST AI RMF 1.0 及其生成式 AI Profile | 自愿性管理体系/框架；内容见 `research/04-standards-governance.md` | 作为“组织级证据”对外供客户与监管引用；不替代本地法规 |
| 非盟《大陆人工智能战略》（2024-07 通过，2025–2030 实施） | 政策层，非约束性（[AU](https://au.int/en/pressreleases/20250517/africa-declares-ai-strategic-priority-investment-inclusion-and-innovation)） | 方向：包容、伦理、能力建设；无直接合规义务 |
| 肯尼亚《国家 AI 战略 2025–2030》 | 2025-03-27 发布，三大支柱：AI 数字基础设施、数据生态、本地化 AI 研究与创新，横跨伦理、技能、投资与治理（[UNESCO G20 技术政策案例库](https://g20techpolicy.unesco.org/en/casestudies/kenya)） | 与 CBK/ODPC 指引叠加构成“政策 + 监管”双层 |
| 巴西 AI 法案（PL 2338/2024） | 参议院 2025-01-31 通过文本，仍在众议院审议，2026-12 有新文本讨论（[Cescon Barrieu 对照](https://cesconbarrieu.com.br/comparativo-novo-texto-do-pl-2338/)）；尼日利亚《国家 AI 战略》2025-09 正式发布（转述） | 均未形成可执行义务；高风险 AI 义务（算法影响评估、人工复核、审计）大概率保留 |

## 6. 核心映射表：监管/标准条款 → 门禁 → 证据

说明：每行“性质”标明要求来源；门禁与证据两列为**作者建议**的翻译方式，阶段为该门禁在七阶段中的位置。

| # | 条款（URL） | 性质 | 要求要点 | 翻译成的门禁（阶段） | 需留存的证据 | 落地方式 |
|---|---|---|---|---|---|---|
| 1 | 肯尼亚 NPS 条例 2014 第 29 条（审计轨迹） | 转述 | 交易从发起到完成的准确、可完全访问的审计轨迹 | 审计日志写入不可篡改存储；审计字段完整性校验（开发、测试） | 日志 schema、WORM 存储配置、抽样回放记录 | 产品内建 |
| 2 | 同上（记录保存） | 转述 | 交易记录至少保存 7 年 | 归档策略与保留期策略即代码；保留期合规检查（设计、运行） | 保留策略文件、归档任务运行记录 | 产品内建 |
| 3 | 同上（事件报告） | 转述 | 每月报告欺诈、重大中断与安全事件 | 事件分类与月度报告自动生成（运行） | 月报模板与生成记录、事件时间线 | 产品内建 + 项目侧 |
| 4 | 同上（年度审计） | 转述 | 每年提交独立系统安全审计报告 | 年度审计日程与证据包就绪门禁（复盘） | 独立审计报告、整改闭环记录 | 项目侧（供应商供证据） |
| 5 | NPS 条例第 54 条 | 原文 | 重大变更须提前 30 天获 CBK 批准 | 变更分级：标记“需监管批准”的变更在发布门禁强制拦截直至批准文件录入（发布） | 变更分级清单、批准文件、发布记录 | 产品内建（流水线）+ 项目侧 |
| 6 | CBK PSP 网络安全指引 3.2.5 | 原文 | 季度漏洞扫描、年度渗透测试、半年漏洞评估 | 扫描/渗透测试排期合规检查；高危漏洞阻断发布（测试） | 扫描报告、渗透测试报告、修复记录 | 产品内建 |
| 7 | CBK 银行网络安全指引 2017 | 转述 | 年度独立网络威胁测试；24 小时事件通知 | 事件严重度分级与 24 小时通知计时器（运行） | 事件工单、通知回执 | 产品内建 + 项目侧 |
| 8 | CBK/PG/16（移动金融渠道/技术属重大外包） | 转述 | 重大外包事前获 CBK 批准 | 交付准入门禁：无持牌方外包批准文件不得进入生产（发布） | 尽职调查包、批准函、合同 | 项目侧 |
| 9 | CBK 2026 草案《TSP 指引》合同必备条款 | 转述 | SLA、审计与监管访问、数据所有权、分包、事件通知、退出 | 合同模板与产品能力对照检查（需求） | 合同、共享责任矩阵、分包商清单 | 项目侧 |
| 10 | 同上（云专项） | 转述 | 数据位置、集中度、共享责任矩阵、退出策略 | 部署拓扑声明白名单；区域/可用区合规校验（设计、发布） | 部署清单、共享责任矩阵、退出演练记录 | 产品内建 + 项目侧 |
| 11 | 同上（年度独立渗透测试） | 转述 | 对 TSP 安排年度独立渗透测试 | 年度渗透测试证据门禁（复盘） | 独立渗透测试报告 | 项目侧 |
| 12 | CBK 2026 草案 PG14 | 转述 | 年度 BIA、RTO/RPO、至少年度测试、BCP 启动 24 小时报告 | RTO/RPO 配置化并纳入灾备演练测试用例（测试、运行） | BIA 文档、演练报告（实测 RTO/RPO） | 产品内建 + 项目侧 |
| 13 | CBK 2026 草案《网络安全指引》 | 转述 | MFA、最小权限、所有外包视为关键基础设施 | 管理面强制 MFA；RBAC 与最小权限策略校验（开发、测试） | 策略配置、权限矩阵评审 | 产品内建 |
| 14 | CBK 2026 草案《AI 指引》4.7(d)、4.11 | 转述 | 部署 AI 前获 CBK 批准；智能体 AI 高风险 | AI 功能登记册与“监管批准”字段作为发布前置（需求、发布） | AI 登记册、批准函、风险评估 | 产品内建 + 项目侧 |
| 15 | 同上 4.15.2 | 转述 | 客户对重大不利 AI 决策有人工复核权 | 决策日志（输入数据点、模型版本、结论）+ 人工复核工作流（设计、运行） | 决策日志、复核工单 | 产品内建 |
| 16 | 肯尼亚 DPA 2019 第 25、41–42 条 | 原文 | 默认数据保护；技术与组织安全措施 | 隐私影响评估作为需求入口；加密/假名化/最小化设计检查（需求、设计） | DPIA、数据流图、加密配置 | 项目侧 + 产品内建 |
| 17 | DPA 第 48 条 + ODPC 跨境指引 | 原文 | 跨境传输须有合法依据 | 跨境数据流识别与传输依据绑定；无依据的跨境流阻断（设计） | 数据流清单、SCC/BCR/同意记录 | 项目侧 + 产品内建 |
| 18 | ODPC AI 指引 2026-07 | 原文 | 高风险 AI 强制 DPIA、DPO 参与、定期算法审计 | AI 用例分级；高风险用例无 DPIA 不得发布（需求、发布） | DPIA、算法审计报告 | 项目侧 |
| 19 | 坦桑尼亚 BCM 指引第 20 条 | 转述 | 主数据中心在境内 | 部署区域白名单（坦桑局点仅允许境内区域）（设计、发布） | 部署清单、云区域配置 | 产品内建 |
| 20 | 坦桑尼亚云计算指引 2023 | 转述 | 云合同事前经 BoT 批准 | 合同批准前置门禁（发布） | BoT 批准文件 | 项目侧 |
| 21 | 乌干达 BoU 指引 2024 第 3.3、3.6 节 | 原文 | 服务商鉴证报告；安全 SDLC | 交付包内置 ISO 27001/SOC 2 类鉴证报告；流水线安全检查（开发） | 鉴证报告、SDLC 控制证据 | 项目侧 + 产品内建 |
| 22 | 尼日利亚 CBN 通函 2026-06-15 第 2 条 | 原文 | 支付交易数据在尼日利亚存储和管理（2027-01-01 起） | 尼日利亚局点数据驻留策略：主库、备份、日志、灾备全部境内；跨境流阻断（设计、运行） | 数据驻留证明、备份位置清单、日志位置配置 | 产品内建 |
| 23 | CBN 网络安全框架 2024 | 原文 | 重大变更时漏洞评估 | “重大变更”标记触发强制漏洞评估（测试） | 评估报告、变更记录 | 产品内建 |
| 24 | 尼日利亚 GAID 2025 | 原文 | 跨境传输机制；年度合规审计回报 | 传输机制记录；年度回报数据导出（运行、复盘） | SCC/BCR 文件、CAR 回报 | 项目侧 |
| 25 | 加纳 BoG 外包指引 2024 | 转述 | 监管检查权、退出计划、数据返还/销毁 | 合同条款检查；数据导出与销毁流程演练（复盘） | 合同、退出演练记录、销毁证明 | 项目侧 + 产品内建 |
| 26 | 赞比亚 BoZ 指引 2023 | 原文 | 第三方访问须授权、监督、留审计轨迹 | 第三方账号全量审计日志（开发、运行） | 访问日志、审计报告 | 产品内建 |
| 27 | 埃及 CBE 支付系统规则 | 原文 | 银行与支付服务商数据交换须加密专线/VPN；场所外基础设施须批准 | 集成层强制 mTLS；网络拓扑合规检查（设计、测试） | 配置证明、渗透测试报告 | 产品内建 |
| 28 | 哈萨克斯坦个人数据法第 12 条 | 原文 | 个人数据存储于境内数据库 | 境内部署区域强制；跨境流阻断（设计） | 部署证明、数据流图 | 产品内建 |
| 29 | 哈萨克斯坦 NBK 第 34 号决议 | 原文 | 信息系统安全与不间断运行；独立安全部门 | 灾备与可用性设计评审；组织要求由持牌方满足（设计） | 可用性测试报告、架构评审记录 | 产品内建 + 项目侧 |
| 30 | 乌兹别克斯坦 ZRU-1125 | 原文 | 特定个人数据境内存储；数据库登记 | 境内部署；数据清单映射到须本地存储类别（需求、设计） | 数据类别映射表、登记记录 | 项目侧 + 产品内建 |
| 31 | 巴西 Res. BCB 85/2021 + CMN 4.873 第 15 条 | 原文 | 云/数据处理外包须向 BCB 报备；网络安全政策最低控制 | 报备清单维护；控制项对照（设计、发布） | 报备回执、控制矩阵 | 项目侧 |
| 32 | 巴西 Res. BCB 498/2025（PSTI） | 原文 | IT 服务提供者接入 RSFN 须注册 | 供应商准入门禁：巴西局点检查 PSTI 注册（需求） | 注册证明 | 项目侧 |
| 33 | 巴西 Pix 安全手册 v6.01 | 原文 | HSM、24×7 SOC、半年渗透测试与事件演练 | 密钥管理模块强制；演练排期（设计、测试） | HSM 配置、演练报告 | 产品内建 + 项目侧 |
| 34 | 巴西 ANPD Res. 19/2024 | 原文 | 跨境传输用标准合同条款等机制 | 同 #17（巴西局点） | SCC 文件 | 项目侧 |
| 35 | 秘鲁 SBS Res. 3057-2022 第 22 条 | 原文 | 外包须评估威胁并确保合同使企业履责 | 合同与产品能力对照（需求） | 风险评估、合同 | 项目侧 |
| 36 | GSMA MMC 原则 3/5/8 | 原文 | 外包实体管理、系统安全、数据隐私 | 供应商控制项映射到 MMC 准则；证据包按准则组织（全阶段） | MMC 自评映射表、控制证据 | 产品内建 + 项目侧 |
| 37 | PCI DSS v4.0.1 | 原文 | 卡数据环境全部条款强制 | 涉卡功能的 CDE 隔离检查；AOC 作为发布前置（设计、发布） | AOC、SAQ、RoC | 项目侧 |
| 38 | ISO/IEC 27001、22301、42001 | 原文 | 自愿管理体系 | 组织级认证作为客户准入证据（需求） | 证书、SoA、BCM 演练记录 | 项目侧 |

## 7. 国家对照表

| 国家 | 监管机构 | 数据本地化 | RTO/RPO 与事件报告 | 外包 / 第三方 | AI 治理 | 差异摘要 |
|---|---|---|---|---|---|---|
| 肯尼亚 | CBK、ODPC | 无法规级硬性要求；跨境依 DPA 第 48 条 | 2026 草案：年度 BIA、RTO/RPO、年度测试、24 小时报告 | PG/16：重大外包事前批准；草案：关键 TSP 签约前批准、合同必备条款 | 草案：AI 部署前批准、智能体高风险；ODPC：高风险 AI 强制 DPIA | 监管最密集、规则更新最快；供应商需“可审计、可退出” |
| 坦桑尼亚 | BoT | 强：主数据中心境内 | 恢复站点远离主站 | 云与境外安排事前批准 | 未见专门规则 | 架构自由度最低 |
| 乌干达 | BoU | 待核实 | 事件即时 + 季度报告 | 可要求服务商鉴证报告 | 未见专门规则 | 与国际惯例接近 |
| 尼日利亚 | CBN、NDPC、NCC | 强：支付数据境内（2027-01-01） | 重大变更触发漏洞评估 | 外包不转移责任 | 自动化 AML 方案须模型验证与公平性审计 | 执法力度强、罚款明确 |
| 加纳 | BoG | 待核实 | 合同含事件响应承诺 | 监管检查权、退出与数据销毁 | 未见专门规则 | 外包合同条款导向 |
| 赞比亚 | BoZ | — | NIST CSF 对齐 | 第三方访问审计 | 未见专门规则 | “适用或解释”灵活机制 |
| 埃及 | CBE | 场所外基础设施须批准 | — | 数据交换加密专线 | 网络安全框架第二版（2026-11） | 以银行-服务商连接方式为监管抓手 |
| 莫桑比克 | BdM | 云与数据中心有地点要求 | — | 云合同受专门规则 | 数据保护法仍为草案 | 细则待核实 |
| 哈萨克斯坦 | NBK、AIS | 强：个人数据库境内 | 系统不间断运行要求 | — | 未见专门规则 | 数据本地化 + 信息系统安全双重要求 |
| 乌兹别克斯坦 | CBU | 强：特定数据境内 + 登记 | — | — | 未见专门规则 | 2026 年新修订 |
| 吉尔吉斯斯坦 | NBKR | 跨境传输受限（转述） | — | — | — | 资料最少 |
| 巴西 | BCB、ANPD | 无硬性本地化；跨境用 SCC | 24×7 SOC、半年渗透测试 | 外包报备；PSTI 注册 | AI 法案在审 | 对 ToB 供应商有直接注册要求 |
| 秘鲁 | SBS、MINJUSDH | 无硬性本地化；跨境需充分性或保障 | — | 外包风险评估 | — | — |
| 墨西哥 | CNBV、Banxico | — | 半年渗透测试 | — | — | — |
| 哥伦比亚 | SIC | — | — | — | 技术转移与金融科技通告 | 以个人数据法为主线 |

## 8. 对 MobileMoney 钱包的直接启示

### 8.1 可直接借鉴的机制

| 机制 | 解决什么风险 | 阶段 | 需要的证据 |
|---|---|---|---|
| **“局点合规配置包”（jurisdiction profile）**：把数据驻留区域、保留期、事件报告时限、审计字段、审批要求做成按局点选择的配置 | 多国差异导致“一套代码、多种规则”的遗漏 | 需求、设计、发布 | 配置包版本、每局点对照表（本文第 7 节） |
| **不可篡改审计轨迹 + 7 年保留策略即代码** | 肯尼亚 NPS 条例、赞比亚第三方访问审计、CBK AI 决策日志 | 开发、测试、运行 | 日志 schema、WORM 配置、保留策略、回放记录 |
| **变更分级 + “需监管批准”拦截** | 肯尼亚第 54 条 30 天前置批准、CBN 重大变更漏洞评估 | 发布 | 变更分级清单、批准文件、发布记录 |
| **供应商证据包（Evidence Pack）**：审计报告、渗透测试报告、SBOM、共享责任矩阵、退出方案、鉴证报告 | 客户须向监管证明第三方合规（CBK TSP 指引、BoU 鉴证报告、BoG 检查权） | 复盘（年度刷新） | 证据包版本与交付记录 |
| **RTO/RPO 演练即测试用例** | 年度测试要求（肯尼亚、坦桑、巴西、墨西哥） | 测试、运行 | 演练报告（实测 vs 目标） |
| **AI 功能登记册 + 决策日志 + 人工复核入口** | CBK AI 草案、ODPC AI 指引 | 需求、发布、运行 | 登记册、DPIA、决策日志、复核工单 |
| **安全 SDLC 与扫描/渗透测试排期合规检查** | 季度扫描、年度渗透（肯尼亚）、半年渗透（墨西哥、巴西） | 开发、测试 | 扫描报告、排期记录 |

### 8.2 不适用 / 需裁剪的部分

- **银行类审慎指引的适用范围**：肯尼亚 PG 与 2026 草案直接约束银行类机构，移动货币运营商本身依 NPS 法持牌；应按“客户类型”裁剪合规模板，而非全盘套用。【判断】
- **欧盟式独立第三方认证（DORA 式 TLPT、协调标准）**：目标市场多以监管检查与年度独立审计替代统一认证，不宜为认证而认证。
- **统一区域云架构**：坦桑尼亚、尼日利亚、哈萨克斯坦的本地化要求意味着不能以“东非单区域”覆盖全部局点；需接受多区域部署与更高的运维成本。
- **AI 专项合规的提前投入**：多数 AI 规则仍在草案或政策层，建议以“登记册 + 日志 + 人工复核”三项低成本机制先行，避免按未定稿条款重建流程。

## 9. 待核实 / 开放问题

1. CBK 2026-09-10 草案包是否已于 2026-11-07 后定稿并确认 2027-01-01 生效；《2026 国家支付系统法案》是否已提交议会。
2. 任务说明中的“Payment Service Provider Regulations（2023）”是否存在；若存在需补充其对 PSP 的 ICT/外包条款。
3. ODPC 跨境数据传输指引的最新版本（检索到 2026-04 与 2026-09 两版）及两版差异。
4. CBK 2026 草案《AI 指引》《网络安全指引》是否适用于依 NPS 法持牌的 PSP（草案适用范围列明的是银行法、小额信贷法等机构）。
5. 乌干达、加纳现行规则中是否有数据本地化条款；加纳网络与信息安全指令 2025 修订版是否已定稿。
6. 莫桑比克数据处理与存储规则（2026-08-31 公报）与《云计算条例》的具体地点与审批要求。
7. GSMA MMC 工具包准则数量的官方口径（英文页“近 300”与法文页“600+ 指标”）及最新版本号。
8. CBN 现行《外包指引》的版本与对 MMO/PSSP 的适用性；CBN 自动化 AML 基线标准原文。
9. 巴西 AI 法案（PL 2338/2024）截至 2026-12 的审议状态；墨西哥 CNBV 网络安全条款的最新修订日期；哥伦比亚 SIC 是否已发布 AI 专项通告。
10. OECD AI 原则在肯尼亚、尼日利亚、巴西、哈萨克斯坦等国的正式采纳情况。
11. PCI DSS 在 2026-12 之后是否有新版本发布计划。
12. 【假设】委托方客户以运营商/持牌 PSP 为主、部分为银行；若客户类型分布不同，第 6 节映射表的适用行需调整。

## 来源

**肯尼亚**
- [National Payment System Act 2011（Kenya Law 文本）](http://kenyalaw.org:8181/exist/rest//db/kenyalex/Kenya/Legislation/English/Acts%20and%20Regulations/N/National%20Payment%20System%20Act%20-%20No.%2039%20of%202011/docs/NationalPaymentSystemAct39of2011.pdf) —— 法律
- [National Payment System Regulations 2014（Kenya Law）](https://new.kenyalaw.org/akn/ke/act/ln/2014/109/eng@2022-12-31)；[全文 PDF（DFS Observatory）](https://dfsobservatory.com/sites/default/files/NPSRegulations2014.pdf) —— 法规
- [CBK：Cybersecurity Guideline for Payment Service Providers（2019-07）](https://www.centralbank.go.ke/2019/07/05/cybersecurity-guideline-for-payment-service-providers/) —— 监管指引
- [CBK 公告：就修订版审慎指引、风险管理指引、指引及 D-SIB 框架征求意见（2026-09-10）](https://www.centralbank.go.ke/wp-content/uploads/2026/09/Public-Notice-Invitation-for-Comments-from-the-Public-on-the-Draft-Revised-Prudential-Guidelines-Risk-Management-Guidelines-Guidance-Notes-and-the-Domestic-Systemically-Important-Banks-.pdf) —— 监管原文
- [Bowmans：Kenya — Central Bank proposes major overhaul of banking regulation（2026-10-29）](https://bowmanslaw.com/insights/kenya-central-banks-draft-prudential-guidelines-and-related-banking-frameworks/) —— 律所解读
- [The Leveraged Years：CBK Drafts AI Rulebook for Kenyan Banks（2026-09-12）](https://www.theleveragedyears.com/ai-regulation-news/kenya-cbk-draft-ai-guidance-note-banking-human-review-2026) —— 解读
- [Ostorlab：CBK 网络安全指引条文整理](https://ostorlab.co/solutions/banking-regulations/kenya-cbk) —— 厂商整理（引原文）
- [CloudSpinx：CBK Outsourcing Approval for Cloud and Disaster Recovery](https://cloudspinx.co.ke/blog/cbk-outsourcing-approval-cloud/) —— 厂商整理
- [Chambers Fintech 2025 — Kenya（CBK/PG/16）](https://chambers.com/downloads/gpg/964/fintech-2025.pdf) —— 律所解读
- [Data Protection Act 2019 文本](http://libraryir.parliament.go.ke/server/api/core/bitstreams/edb5bbb9-20e9-4528-bd30-c8091cf595f5/content) —— 法律
- [ODPC Guidance Note on Cross-border Data Transfers（2026-04）](https://www.odpc.go.ke/wp-content/uploads/2026/04/Guidance-Note-on-Cross-border-Data-Transfers.pdf) —— 监管指引
- [ODPC Guidance Note on Artificial Intelligence（2026-07）](https://www.odpc.go.ke/wp-content/uploads/2026/07/AI-Guidance-Note.July-2026.pdf) —— 监管指引
- [Draft National Payment System Bill 2026（National Treasury）](https://www.treasury.go.ke/sites/default/files/Notices/21092026%20-%20DRAFT%20NATIONAL%20PAYMENT%20SYSTEM%20BILL%202026%20-%20FOR%20PUBLIC%20PARTICIPATION.pdf) —— 法案草案
- [Legal500：A New Era for Payments — Kenya's draft NPS Bill 2026（2026-12-08）](https://www.legal500.com/intelligence/kenya/finance-and-banking/a-new-era-for-payments-kenyas-draft-national-payment-system-bill-2026) —— 解读
- [Chambers Cloud Computing 2026 — Kenya](https://chambers.com/practice-guides/guides/cloud-computing/kenya/trends-and-developments) —— 律所解读
- [Kenya AI Strategy 2025–2030（UNESCO G20 技术政策案例库）](https://g20techpolicy.unesco.org/en/casestudies/kenya) —— 国际组织整理

**其他非洲**
- [BoT：Business Continuity Management Guidelines 2021](https://www.bot.go.tz/Publications/Acts,%20Regulations,%20Circulars,%20Guidelines/Guidelines/en/2021063015270799.pdf)；[Cloud Computing Guidelines 2023](https://www.bot.go.tz/Publications/Acts,%20Regulations,%20Circulars,%20Guidelines/Guidelines/en/2023122922132970.pdf)；[CloudSpinx 解读](https://cloudspinx.co.ke/blog/bank-of-tanzania-cloud-guidelines/) —— 监管原文 / 厂商整理
- [BoU：Guidance Note on Cyber and Technology Risk Management（2024-12）](https://www.bou.or.ug/bouwebsite/bouwebsitecontent/Supervision/Supervision-Guidelines-and-Circulars/2024/BOU-Guidance-Note-on-Cyber-and-Technology-Risk-Management-DECEMBER-2024.pdf) —— 监管指引
- [CBN 通函：市场结构、数据本地化、UBO 披露与系统性监督（2026-06-15）](https://www.cbn.gov.ng/Out/2026/CCD/CIRCULAR%20ON%20INTRODUCTION%20OF%20MARKET%20STRUCTURE%20REQUIREMENTS,%20DATA%20LOCALISATION,%20ULTIMATE%20BENEFICIAL%20OWNERSHIP%20DISCLOSURE,%20AND%20SYSTEMIC%20OVERSIGHT%20MEASURES%20IN%20THE%20NIGERIA%20PAYMENTS%20SYSTEM.pdf) —— 监管原文
- [CBN：Risk-Based Cybersecurity Framework for DMBs and PSBs（2024-05-31）](https://www.cbn.gov.ng/Out/2024/BSD/CBN%20Risk-Based%20Cybersecurity%20Framework%20for%20DMBs%20and%20PSBs_2024.pdf) —— 监管指引
- [NDPC：NDP Act GAID 2025](https://ndpc.gov.ng/wp-content/uploads/2025/07/NDP-ACT-GAID-2025-MARCH-20TH.pdf) —— 监管指引
- [Archer Protect：Nigeria AML & Fraud Compliance Guide](https://www.archerprotect.com/library/countries/nigeria/)；[Ghana](https://www.archerprotect.com/library/countries/ghana/) —— 二手整理
- [NCC：Determination of USSD Pricing and Services（2025-03-13）](https://ncc.gov.ng/sites/default/files/2025-04/USSD-DETERMINATION-2025.pdf)；[BusinessDay 报道](https://businessday.ng/technology/article/why-your-bank-balance-no-longer-guarantees-ussd-success/) —— 监管原文 / 媒体
- [Nairametrics：CBN 自动化 AML 基线标准](https://nairametrics.com/2026/03/30/nigerias-new-anti-money-laundering-rules-are-among-the-worlds-best/) —— 媒体
- [BoG：Explanatory Notes to the Revised Outsourcing Directive（2024-11）](https://www.bog.gov.gh/wp-content/uploads/2024/11/Explanatory-Notes-to-Outsourcing-Directive.pdf)；[Cyber and Information Security Directive（2018）](https://www.bog.gov.gh/wp-content/uploads/2019/09/CYBER-AND-INFORMATION-SECURITY-DIRECTIVE.pdf)；[CISD Exposure Draft（2025-09）](https://www.bog.gov.gh/wp-content/uploads/2025/09/CISD-Exposure-Draft.pdf) —— 监管原文
- [BoZ：Cyber and Information Risk Management Guidelines 2023](https://www.boz.zm/BankofZambiaCyberandInformationRiskManagementGuidelinesGazetted31May2023.pdf) —— 监管原文
- [CBE：Rules for Licensing and Registration of Payment System Operators](https://www.cbe.org.eg/-/media/project/cbe/page-content/rich-text/payment-system/payment-systems-and-services-oversight/rules-for-licensing-and-registration-of-payment-system-operators.pdf) —— 监管原文；[Febanks：埃及银行业网络安全框架第二版](https://febanks.com/1357280/) —— 媒体
- [Banco de Moçambique：数据处理与存储规则公报（2026-08-31）](https://gazettes.africa/akn/mz/officialGazette/government-gazette-series-i/2026-08-31/166/por@2026-08-31) —— 监管原文

**中亚与南美**
- [哈萨克斯坦《个人数据及其保护法》](https://www.gov.kz/uploads/2021/6/23/35431257090b0f168f624d97177b0477_original.230934.pdf)；[NBK 第 34 号决议](https://adilet.zan.kz/rus/docs/V1600013256/compare)；[第 6 号修订（2025-02-20）](https://nb.gov.kz/file/download/108502) —— 法律 / 监管原文
- [乌兹别克斯坦 ZRU-1125（2026-03-26）](https://lex.uz/uz/docs/8104580)；[CBU 第 13/1 号决定](https://lex.uz/en/acts/6933268) —— 法律 / 监管原文
- [AST Cyber Lab：Kyrgyzstan Information Security Requirements for Banks](https://astlab.kz/en/blog/kyrgyzstan-security-requirements) —— 二手整理
- [BCB：Res. BCB 85/2021 立法说明](https://normativos.bcb.gov.br/Votos/BCB/202174/Voto_do_BC_74_2021.pdf)；[Res. BCB 448/2025](https://www.legisweb.com.br/legislacao/?id=488304)；[Res. CMN 4.893/2021](https://www.legisweb.com.br/legislacao/?id=455252)；[Res. BCB 498/2025](https://www.in.gov.br/en/web/dou/-/resolucao-bcb-n-498-de-5-de-setembro-de-2025-653545359) —— 监管原文
- [BCB：Manual de Segurança do SFN Vol. II — Segurança do Pix v6.01（2026-11-09）](https://www.bcb.gov.br/content/estabilidadefinanceira/cedsfn/Manual%20de%20Seguran%C3%A7a%20do%20SFN%20-%20Vol.II%20-%20v6.01.pdf) —— 监管原文
- [ANPD：Res. CD/ANPD nº 19/2024](https://www.gov.br/anpd/pt-br/acesso-a-informacao/institucional/atos-normativos/regulamentacoes_anpd/resolucao-cd-anpd-no-19-de-23-de-agosto-de-2024) —— 监管原文
- [Cescon Barrieu：PL 2338 新旧文本对照（2026-12）](https://cesconbarrieu.com.br/comparativo-novo-texto-do-pl-2338/) —— 律所解读
- [SBS Perú：Res. 3057-2022](https://busquedas.elperuano.pe/dispositivo/NL/1929393-1)；[D.S. 016-2024-JUS](https://lpderecho.pe/reglamento-ley-proteccion-datos-personales-decreto-supremo-016-2024-jus/) —— 监管原文 / 整理
- [Ostorlab：CNBV CUB and Banxico SPEI](https://ostorlab.co/solutions/banking-regulations/mexico-cnbv) —— 厂商整理
- [SIC：Circular Externa 2025 — Transferencia de Tecnología](https://sedeelectronica.sic.gov.co/sites/default/files/normativa/Circular%20Transferencia%20de%20Tecnologi%CC%81a%20v.7.pdf)；[Circular Fintech 2025](https://sedeelectronica.sic.gov.co/sites/default/files/normativa/Circular%20Fintech%202025.pdf) —— 监管原文

**行业标准与 AI 治理**
- [GSMA Mobile Money Certification Principles](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf)；[Certification Toolkit](https://gsmamobilemoneycertification.com/mobile-money-certification-toolkit/)；[Policy and Processes v2.1](https://gsmamobilemoneycertification.com/wp-content/uploads/2021/12/MobileMoneyServiceCertificationPolicyandProcesses_FINAL_2.1_2021112339.pdf)；[Certification Guidance（2024-04）](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2024/04/Mobile_Money_Certification_Guidance.pdf) —— 行业标准
- [GSMA Mobile Money API Security Design and Implementation Guidelines](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2022/03/GSMA-Mobile-Money-API-Security-Design-and-Implementation-Guidelines1.8.pdf)；[FS.69 Fraud and Security Guidelines for Mobile Operator APIs v1.0](https://www.gsma.com/solutions-and-impact/technologies/security/wp-content/uploads/2026/12/FS.69-Fraud-and-Security-Guidelines-for-Mobile-Operator-APIs-v1.0.pdf) —— 行业指南
- [PCI SSC：Just Published — PCI DSS v4.0.1](https://blog.pcisecuritystandards.org/just-published-pci-dss-v4-0-1) —— 标准组织博客
- [ISO/IEC 27001](https://www.iso.org/standard/27001)；[ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html)；[NIST AI RMF](https://www.nist.gov/itl/ai-risk-management-framework) —— 标准（其余 ISO 条目见 `research/04-standards-governance.md`）
- [African Union：Africa Declares AI a Strategic Priority（2025-05-17）](https://au.int/en/pressreleases/20250517/africa-declares-ai-strategic-priority-investment-inclusion-and-innovation) —— 国际组织
- [OECD.AI Policy Navigator — Continental Artificial Intelligence Strategy](https://oecd.ai/en/dashboards/policy-initiatives/continental-artificial-intelligence-strategy) —— 国际组织
