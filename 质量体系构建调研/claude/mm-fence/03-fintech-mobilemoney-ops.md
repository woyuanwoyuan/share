# 金融机构、支付机构与移动货币运营商的质量看护实践

> 调研线：A3（金融机构、支付机构与移动货币运营商） ｜ 日期：2026-12-28 ｜ 状态：调研稿
>
> 证据标注：【事实】公开可查且带 URL；【转述】二手来源；【自报】企业自报；【归纳】对公开案例归纳；【判断】作者建议；【假设】未知项假设。表格中 [S#] 对应文末来源 URL；无 [S#] 的机制建议为【判断】。

## 0. 一页摘要

1. **M-Pesa 的代际演进靠“计划停机 + 迁移演练”完成**：2015 年 G2 迁移（服务器由德国迁回肯尼亚，450→900 TPS，50 名工程师、24 个月准备）；2017 年三阶段升级；2025 年 Fintech 2.0（官方称提升稳定性、容量与反欺诈；转述称 active-active、6,000 TPS）。【事实/转述】
2. **M-Pesa 的故障主线是数据库退化、流量出口接连失效、PayBill 间歇失败**：2017 年约 6 小时、2018 年约 6 小时、2024 年 PayBill 超过 12 小时；监管明确不接受超过 1 小时的中断，2026 年拟要求网络事件即时报告。【事实】
3. **GSMA 认证 8 原则给出钱包质量底线**：1.1.1 托管资金覆盖流通中电子货币负债、1.2.1 实时借贷记、1.2.2 定期对账、2.5 限额/阻断/制裁筛查、3.3.2 代理担责。【事实】
4. **行业事故根因高度集中**：半完成交易/回调丢失、重复入账与冲正失败、SIM swap/内部欺诈、代理浮存、汇率与费用披露、第三方 API 依赖、QoS 漂移。【归纳】
5. **可核实的金融 AI 质量实践**：DBS 2,000+ 模型/430+ 场景、85%+ 回归自动化、部署时间 -25%；HSBC AI CoE 与人工监督；JPM LLM Suite 20 万用户；Stripe/PayPal/Square 幂等键与版本化。【事实/自报】
6. **判断**：ToB 供应商不持牌，但必须让持牌运营商“能履行责任”——交付可验证的控制、可导出的证据、可审计的变更；机制骨架可迁移，效果承诺不可迁移。【判断】

## 1. M-Pesa：系统演进、工程实践与故障史

### 1.1 平台演进时间线

| 时间 | 事件 | 关键事实 | 来源 |
|---|---|---|---|
| 2007 | M-Pesa 上线 | 最初为 P2P 转账，后扩展至支付、储蓄、信贷、保险、汇款 | [S1][S2] |
| 2015-04 | G2（第二代）迁移 | 服务器由德国迁回肯尼亚；50 名 Vodafone/IBM/Huawei 工程师、24 个月准备；200 名 Huawei 专家参与；容量 450→900 TPS；计划 4 月 18 日 23:00 至 19 日 12:00 停机，实际 11:30 恢复；动机是海底光缆中断导致的可用性问题 | [S3][S4][S5] |
| 2017-06/07 | 三阶段升级 | 6 月 30 日 2 小时、7 月 4 日 3 小时、7 月 16 日 4 小时（原计划 11 小时）；新合作伙伴接入从“数周”缩短到“数小时”；M-Shwari/KCB M-Pesa 接入 App | [S8][S9] |
| 2021–2023 | 无停机发布能力 | 平台更新后可“无需停机”推出新功能；目标 99.99% 可用性（全年 <53 分钟）；新增 Store Number 校验，防止代理取现错付 | [S16] |
| 2023-08 | 限额提升 | 日交易限额与钱包余额上限提升至 Sh500,000（此前余额上限 Sh300,000），获 CBK 批准；监管关注洗钱风险 | [S28] |
| 2025-09 | Fintech 2.0 | 官方：提升稳定性、容量与反欺诈，并为“AI 驱动对账”打基础；转述：4,500→6,000 TPS（可扩至 12,000）、active-active 多数据中心、AI 欺诈检测/实时监控/自愈；9 月 22 日 00:30–03:30 三小时计划窗口，影响 50M+ 非洲客户 | [S2][S13][S14] |
| 2025-11 | Daraja 3.0 | 云原生 API 平台；支持 Mini Apps、IoT API；改进沙箱与测试环境 | [S15] |
| 2026-12 | 跨境商户支付 | Safaricom 与 Airtel 通过 TerraPay 连接六国商户，钱包可直接跨境支付 | [S30] |

### 1.2 故障史

| 日期 | 事件与根因 | 影响 | 处置/监管 |
|---|---|---|---|
| 2009-08-01 | 系统故障，交易不完整；代理已收款但用户钱包未入账、余额显示为零 | 客户聚集客服点，警方到场 | Safaricom 称正在清理未完成交易 [S20] |
| 2010-08-23/24 | 常规流程故障；修复后次日复发 | 全部 M-Pesa 服务，含注册与话费充值 | CEO 道歉，称“资金安全” [S21] |
| 2013-07-12 | 技术故障持续 4 小时以上 | 1,700 万用户；转账、充值、缴费、M-Shwari | 恢复后仍有延迟；称“资金安全” [S22] |
| 2017-04-24 | 09:40–16:30 约 6 小时；两个流量出口接连失效 | 2,770 万用户；语音、数据、M-Pesa 中断 | 切换冗余设备；赠送 24 小时免费转账；CA 威胁处罚；财政部列为财政风险；后续法庭出现“系统被黑”说法，CA 报告未公开 [S6][S7][S38] |
| 2018-12-08 | 约 18:30 起，持续至 23:00 后；Safaricom 称“数据库退化（database degradation）” | 约 4.5–6 小时；缴费、购物、汇款、博彩受阻；估计损失数十亿先令 | ICT 部长令 CA 与 CBK 调查并提交补救措施；CA 不接受超过 1 小时中断；部长提醒用户保留冗余、强调移动货币互操作已可用 [S10][S11][S12] |
| 2019-10 | Airtel Kenya 网络中断约 27 小时 | 1,283 万用户；语音、短信、数据、移动金融服务 | CA 调查并可能处罚 [S34] |
| 2024-01-09 | 技术故障约 3 小时 | STK 与 App 均受影响 | 恢复；未公布根因 [S17] |
| 2024-01-22/23 | PayBill 间歇性失败；官方称“部分 PayBill 支付反复间歇”；未公布根因 | 超过 5 小时，次日仍未完全恢复（>12 小时）；部分交易未完成；Kenya Power 购电、NCBA Loop 受影响 | Safaricom 先称已解决，随后承认反复；CA 记录的端到端 QoS 从 95.68%（2020/21）降至 95%（2021/22）、87.60%（2023） [S18][S19] |
| 2025-09-22 | Fintech 2.0 计划升级窗口 | 00:30–03:30，全部 M-Pesa 服务不可用 | 数据迁移、实时系统测试、峰值前恢复 [S14] |

### 1.3 架构与治理要点

- **资金托管与负债**：M-PESA Holding Co. Limited（MPHCL）是 M-Pesa 账户持有人资金的 corporate trustee；信托资金“due to customers and agents”，对应“尚未赎回的 M-PESA units”，以现金、存款、国库券存放于 Trust accounts；Safaricom 对“整个支付服务系统（含信托运营）”负总体责任；移动金融存款计入受限制账户，并确认对客户的流动负债。[S1]
- **实时制裁与 AML**：所有国际汇款（IMT）交易均做实时制裁筛查；已部署机器学习模型用于可疑 IMT 交易检测与调查；对数据库做过 OFAC 名单复核。[S1]
- **API 与生态**：M-Pesa API 与 Super App/Mini App 构成生态平台；M-PESA Africa 是 Safaricom 与 Vodacom 的合资公司，按 M-Pesa 交易收入的 2% 收取管理服务费；2024 年报道称 API 生态有 70,000+ 开发者；2018 年有 130,000 个代理、50,000 个受理点。[S1][S19][S32]
- **灾备与切换**：2017 年故障时切换到冗余设备；2025 年 Fintech 2.0 采用 active-active 多数据中心（转述）；升级采用“计划窗口 + 数据迁移 + 实时测试 + 峰值前恢复”；2023 年起支持无停机功能发布。证据=切换记录、演练报告、计划窗口公告。[S6][S13][S14][S16]
- **规模**：FY2026 月活 40.99M、交易量 46.41Bn 笔、交易额 KShs 41.68Trn、收入 KShs 182.7Bn；折算约 1,472 笔/秒；1 bp 的对账差异在 41.68Trn 上即 KShs 41.68 亿。【归纳，基于 S2】
- **认证**：2018 年 4 月获 GSMA 认证；当前有效证书为 MMC10020240806001，2024-08-06 签发、2027-08-05 到期。[S32][S41]

## 2. 其他移动货币运营商、标准与认证

### 2.1 其他运营商（可核实部分）

| 运营商/市场 | 可核实事实 | 质量/事故启示 | 来源 |
|---|---|---|---|
| MTN MoMo（非洲多国） | 2025-09 自报 283M 活跃账户；称撒哈拉以南非洲 33% 成年人使用移动货币、年交易额超 $1.1Trn；2026-06 与 Ant International 合作升级 Super App、Mini App 与反欺诈；乌干达、加纳、喀麦隆等 MoMo 实体持有 GSMA 有效证书 | 大型运营商同样走“Super App + 生态 + 反欺诈”路线；认证按实体/国别分别持有 | [S46][S47][S41] |
| Airtel Money（肯尼亚等） | 2018-01-20 至 01-22 系统宕机，用户称影响长达三周；合作产品 M-Fanisi 客户无法还款但罚息仍计；2019-10 网络中断 27 小时；2025-02 COMESA 竞争委员会立案调查“展示费用与实际扣费不一致、跨境汇率未披露” | 平台故障会穿透到合作金融产品；计费/汇率披露是竞争与消费者保护问题 | [S31][S34][S29] |
| Tigo Pesa / Vodacom / Orange Money | 2014 年坦桑尼亚 Airtel/Tigo/Zantel 实现非洲首个跨网移动货币互操作；2018 年 4 月 GSMA 认证名单含 Orange 科特迪瓦、Easypaisa、Tigo 坦桑尼亚、Vodacom 坦桑尼亚；Vodacom 坦桑尼亚、Mixx by Yas 2025 年持有效证书；Orange Money 科特迪瓦/刚果（金）/几内亚证书已过期 | 互操作与认证都是“持续合规”，不是一次性项目；过期证书说明需复评 | [S33][S32][S41] |
| Easypaisa（巴基斯坦） | 2018-04-11 获 GSMA 认证，2021-04 到期 | 南亚代表；认证有 3 年周期 | [S41] |
| Nequi（哥伦比亚） | 官网称“覆盖超过 2,500 万哥伦比亚人”；支持 Bre-B 即时支付、商户 API 与收款链接 | 南美钱包以“账户 + 即时支付 rail + API”组合；本轮未取得可用性/故障数据 | [S48] |
| Click / Kaspi.kz（中亚） | Click（乌兹别克斯坦）官网称 20,000,000 用户，SuperApp，提供身份识别/验证/反欺诈（Click-Безопасность）；Kaspi.kz 自称哈萨克斯坦“№1 超级应用”，支持 Kaspi Gold、Kaspi Pay、10,000+ 服务缴费与转账 | 中亚钱包以“超级应用 + 支付/银行/电商”组合；安全能力以身份识别、验证、反欺诈为卖点；本轮未取得可用性/故障数据 | [S60][S61] |
| Pix（巴西） | 巴西央行（BCB）主导的即时支付系统（定性）；本轮 BCB Olinda 统计接口可达但查询返回 500/超时，未取得可引用数字 | 作为“央行主导的即时支付 rail”参照；统计缺口待补 | [S59] |
| bKash / OPay / PalmPay | 本轮未取得一手架构、可用性或故障材料；GSMA 当前/过期认证名单中未见这三家（不代表未认证） | 列入待核实，不用 PPT 或二手数字替代 | [S41] |

### 2.2 GSMA Mobile Money Certification Principles

GSMA 认证由 8 条原则组成（2019 版权，16 页 PDF）；对钱包质量围栏最直接的是 Principle 1、2、3、4、5：[S39]

| 原则 | 关键条款（原文要点） | 对钱包的含义 |
|---|---|---|
| 1 Safeguarding of Funds | 1.1.1 托管账户资金 = 流通中移动货币负债总额；1.1.2 用户资金 ring-fenced，破产时不被债权人追索；1.2.1 可行时仅授权“借记与贷记实时处理”的交易；1.2.2 定期与金融生态伙伴对账、结算 | 托管覆盖、破产隔离、实时借贷记、定期对账是四条硬约束 |
| 2 AML/CFT/Fraud | 2.4 交易监控系统；2.5.2 基于 KYC 强度的交易/余额限额；2.5.3 阻断账户交易能力；2.5.4 制裁名单筛查；2.7 基于风险的反欺诈政策 | 限额、阻断、筛查是“可执行的控制”，不是政策口号 |
| 3 People Management | 3.1 员工/代理/外包尽职调查；3.3.2 供应商对代理（及次级代理）行为担责；3.4 持续监督 | 代理网络是质量边界的一部分，不能只做技术围栏 |
| 4 Quality of Operations | 4.2 服务水平管理与报告；4.3 容量管理（预测/监控/测试）；4.4 事件与问题管理（含根因）；4.5 变更与配置管理；4.6 企业风险管理；4.7 业务连续性 | 与七阶段中的“测试/发布/运行/复盘”直接对应 |
| 5 Security of Systems | 5.2.2 系统与应用“安全设计、充分测试”；5.3.6 交易与用户活动留审计轨迹；5.3.7 定期测试安全系统与流程 | 安全测试、审计日志、定期复测是认证证据 |
| 6–8 Transparency / Customer Service / Data Privacy | 费用与条款透明、投诉与冲正政策（7.1.3）、争议外部救济、个人数据保护 | 冲正/投诉/隐私是消费者保护三件套 |

行业规模：认证原则 PDF 自身给出的基线是 2018-12 的 866M 注册账户、日处理超 13 亿美元；GSMA《State of the Industry Report on Mobile Money 2026》（第 14 版）称 2025 年交易额 $2.1Trn、注册账户 2.3Bn、30 天活跃账户 593M、30 天活跃率 25.7%。[S39][S40] 认证名单显示证书有效期约 3 年（如 Safaricom 2024-08-06 至 2027-08-05），且大量证书已过期，说明认证是周期性的。[S41]

### 2.3 PCI DSS / PCI SSF / PCI PIN 与 ISO 20022 的适用边界

- **PCI DSS**：适用于“存储、处理或传输持卡人数据（CHD）/敏感认证数据（SAD），或可能影响持卡人数据环境（CDE）安全”的实体，包括商户、处理方、收单方、发卡方与服务商。[S43] 对钱包的含义：**纯电子货币/账户到账户钱包不自动进入 PCI DSS 范围；一旦涉及卡收单、发卡、存储 PAN 或代扣卡，即进入范围。**
- **PCI SSF**：对支付软件做安全评估（Secure Software / Secure SLC），合规计划由支付品牌管理。[S44] 对 ToB 供应商的含义：客户（银行/收单方）可能要求软件供应商提供 SSF 评估；它不是“钱包牌照”，而是软件安全能力证明。
- **PCI PIN**：针对 PIN 安全，评估由支付品牌/收单方决定是否要求。[S45] 仅当钱包涉及 PIN 受理/转接时才适用。
- **ISO 20022**：本轮 iso20022.org 与 swift.com 均返回 403，未取得原文。按公开标准常识（【判断】），ISO 20022 约束的是跨行/跨境支付报文与对账字段，不直接约束钱包内部账本；钱包通过银行/清算网络收发款项时，连接器需支持 pacs.008/pacs.002/camt.053 等报文，并保证端到端 ID 与对账字段可映射。待 A5 线核实。

## 3. 金融机构与支付公司的 AI 质量实践

### 3.1 可核实实践

| 机构 | 做法 | 可核实数据/口径 | 对钱包的启示 | 来源 |
|---|---|---|---|---|
| DBS | AI 规模化与韧性同表管理；CI/CD；Gen AI 工作流平台含治理护栏 | 2025 年报：2,000+ 模型、430+ 用例；多数生产部署走 CI/CD，85%+ 回归测试自动化；代码部署时间 -25%；模型部署周期 7–10 周；Predict/Prevent/Detect/Recover 韧性框架；2025 年 scam saves +35%、信用卡绑定钱包的时间限定控制使相关诈骗案件 -98%、零售银行 AI/ML 监控使不良行为者识别 +175% | 模型/用例/回归/部署/韧性/反欺诈放在同一治理表；AI 指标与工程效能、风险同表 | [S49] |
| HSBC | AI CoE + 人工监督 + 大模型合作 | 新加坡全球 AI CoE，计划新增 100+ AI 专家，设 Chief AI Officer；强调“human judgement, decision-making and accountability at the core”；与 Google Cloud 合作监控每月近 10 亿笔交易、风险干预速度提升 2 倍；与 Mistral 合作 | 大型银行的 AI 治理核心是“人负责 + 可干预 + 数据主权” | [S50][S51][S52] |
| JPMorgan | LLM Suite 内部生成式 AI 平台 | 2024 年夏上线；8 个月内 20 万用户；安全环境内做想法生成与内容起草 | 内部平台化 + 准入控制是 AI 规模化的前提 | [S53] |
| Stripe | 幂等键 + API 版本化 | 幂等键：客户端生成、建议 V4 UUID、最长 255 字符；API v1 保留 24 小时；参数不一致报错；500 错误也返回已保存结果；API 每月非破坏性发布、每年两次主版本；当前 2026-12-16.endive；开放枚举需安全兜底 | 把“重试不重复扣款”和“升级不破坏集成”写成产品契约 | [S54][S55] |
| Adyen / PayPal / Square | 幂等/重试契约 | Adyen：超时重试只执行一次；PayPal：PayPal-Request-Id，可重试超时/5xx，未带则可能重复；Square：幂等键防止意外重复请求 | 主流支付机构都把幂等作为 API 默认语义，而非应用层可选 | [S56][S57][S58] |

### 3.2 证据强度与未核实项

- **JPMorgan ARC-V**（PPT：84 张 Jira 工单/13 团队、79% 逃逸缺陷提前发现、价值陈述 +8.5、验收标准 +4）：本轮在 JPMorgan 官网与 AI Research 出版物 BibTeX 中未找到 ARC-V 原文；lead 裁决为“口径不清/自报”。只作【转述·PPT】，不作设计依据。[S53]
- **HSBC 代码数字孪生/TDD/40 个代码仓幂等独立实现率 >90%**：未在 HSBC 官网找到原文；lead 裁决为“沙丘社区摘要转述”。只作【转述】。[S50]
- **蚂蚁 HOP/Finova/60 万行巨石应用差分验真**：未找到一手原文；只作【转述·PPT】。
- **国内银行（工行、建行/建信金科、招行、微众、四川银行）**：PPT 所列数字在本轮可访问的公开一手来源中未核实；lead 裁决建行 MRM 数字“未找到原文”。建议只保留机制（MRM、灰度、双跑/逐笔对账、回滚），不引用未核实数字。
- **Citi / Bank of America / Wells Fargo / Barclays**：本轮未取得可引用的一手 AI 治理/质量工程材料；招聘信息只能证明“在建”，不能证明“已落地”。美国三大行受 SR 26-2（>$30B 机构）等框架约束，但 GenAI/Agent 明确不在 SR 26-2 范围内，需自建平行治理；Barclays 受英国监管框架约束，本轮未核实。[S62]
- **总判断**：**机制骨架可迁移，效果承诺不可迁移**。DBS 年报是自报但可核对；Stripe/Adyen/PayPal/Square 文档是产品契约（对 API 行为强，对“降低事故”弱）；JPM ARC-V、HSBC 40 仓、蚂蚁、国内银行数字均不足以支撑效果承诺。

## 4. 事故 → 本可拦截的围栏

| 公开事故/故障 | 根因 | 影响 | 本可拦截的围栏（阶段/门禁/证据） |
|---|---|---|---|
| M-Pesa 2018-12 数据库退化 | 数据库退化导致服务丢失；容量/高可用不足 | 约 4.5–6 小时；缴费、购物、汇款受阻；监管调查 | **运行/测试**：DB 故障注入与主备切换演练；SLO/错误预算；容量与连接池压测；证据=演练报告、RTO/RPO、告警时间线 |
| M-Pesa 2017-04 两个流量出口接连失效 | 冗余单元接连失效；故障域未隔离 | 约 6 小时；2,770 万用户；语音/数据/M-Pesa 全断 | **设计/运行**：N-1 冗余设计评审、故障域隔离、切换演练；证据=架构评审、故障注入报告、切换记录 |
| M-Pesa 2015 G2 / 2017 升级 / 2025 Fintech 2.0 | 计划性迁移/升级；数据迁移、停机窗口、回滚 | 计划停机 3–13 小时不等；2025 年影响 50M+ 客户 | **发布**：迁移 dry-run、双跑/逐笔对账、回滚演练、cutover checklist、峰值前恢复验收；证据=迁移演练报告、对账差异=0、回滚记录 |
| M-Pesa 2009 未完成交易；2024 PayBill 半完成 | 事务未原子完成；回调/通知丢失；状态不一致 | 用户未入账/余额为零；部分交易未完成；第三方依赖方受影响 | **开发/测试/运行**：幂等键、状态机、outbox/重试、日终对账、异常队列；证据=幂等契约测试、回调丢失故障注入、对账差异=0 |
| M-Pesa 2024-01/02 重复入账 Sh392,000 且冲正失败 | 银行操作员重复提交；收款方余额已被转走；冲正条件不满足 | 资金无法追回，进入刑事/民事程序 | **需求/设计**：幂等键、冲正/召回规则、收款方余额校验、限额、maker-checker；证据=冲正策略、审批记录、限额配置、异常处置 SLA |
| M-Pesa SIM swap / 内部欺诈（2018 逮捕、2023 开除 33 人） | 身份冒用、内部人员与外部勾结、代理/网点管理漏洞 | 账户接管、资金盗取；品牌与监管风险 | **设计/运行**：SIM swap 风控、step-up 认证、最小权限、四眼原则、异常检测、举报热线；证据=威胁模型、风控规则、访问日志、案件记录 |
| Airtel Kenya 2018 M-Fanisi 宕机 | 平台 downtime；合作金融产品依赖单一平台 | 用户无法还款但罚息仍计；用户称影响长达三周 | **发布/运行**：第三方依赖清单、SLA、熔断/降级、故障期间罚息暂停/补偿；证据=依赖图、SLA、降级演练、补偿记录 |
| Airtel Money 2025 COMESA 调查 | 展示费用与实际扣费不一致；跨境汇率未披露 | 消费者信任/竞争合规风险 | **需求/设计**：费用/汇率披露、汇率来源与锁定、计费正确性测试；证据=费率表、汇率审计、披露测试 |
| M-Pesa 2020–2023 QoS 连续下降（2024 报道） | 容量/体验/故障叠加；QoS 监测与整改不足 | 端到端 QoS 95.68%→95%→87.60% | **运行/复盘**：QoS/SLO 看板、容量规划、根因复盘、门禁更新；证据=QoS 报告、容量预测、复盘行动项 |
| 2026 肯尼亚拟议网络事件报告规则 | 事件报告不及时/不完整 | 监管罚款（最高 Sh1m）或吊销许可 | **运行/复盘**：事件分级、监管报告时限、证据保全；证据=事件时间线、报告记录、审计日志 |

## 5. 行业事故根因模式（归纳）

1. **变更/迁移风险**：M-Pesa 2015、2017、2025 三次大升级都伴随计划停机；迁移/升级是“高风险变更”，不是普通发布。
2. **数据库/容量/依赖单点**：2018 数据库退化、2017 两个流量出口接连失效、2024 PayBill 反复间歇，均指向容量、冗余与依赖治理。
3. **半完成交易/回调丢失**：2009 未完成交易、2024 PayBill 部分交易未完成、Airtel M-Fanisi 宕机，说明“受理成功 ≠ 记账成功”，必须有状态机与对账。
4. **重复扣款/重复入账与冲正失败**：2024 双倍浮存、CBK 2013 年“收款方收到后不可撤销”规则，说明幂等、冲正窗口与不可逆边界要前置设计；重试/回调重放是重复扣款的常见触发。
5. **身份与内部欺诈**：SIM swap、社会工程（冒充客服/骗取 PIN 与验证码）、内部员工与外部勾结、代理/网点漏洞；技术围栏必须与人员/代理管理（GSMA Principle 3）联动。
6. **代理浮存与流动性**：代理需通过银行购买 float（Stanbic 平台单笔 Sh5,000–400,000、费率 0.05%、最低 Sh50），代理资金链断裂会直接变成客户无法取现。
7. **定价/汇率/披露**：COMESA 对 Airtel 的调查说明“显示价 ≠ 实际扣费”是监管红线。
8. **第三方/API 生态**：70,000+ 开发者、Kenya Power/NCBA Loop 等第三方依赖，使平台故障迅速外溢；需要依赖分级与降级。
9. **QoS 漂移**：CA 记录的 QoS 连续三年下降，说明“没有外部视角的 QoS 指标，内部 SLO 会自我感觉良好”。

## 6. 对 MobileMoney 钱包的直接启示

### 6.1 可直接采用

| 机制 | 解决什么风险 | 七阶段落点 | 需要什么证据 |
|---|---|---|---|
| 实时借贷记 + 双式记账 + 幂等键（GSMA 1.2.1；Stripe/PayPal/Square） | 半完成、重复扣款、重试重复 | 开发/测试 | 幂等契约测试、账本不变量测试、回调丢失故障注入 |
| 日终对账 + 异常队列（GSMA 1.2.2） | 错账、漏账、伙伴结算差异 | 运行 | 对账报告、差异=0、差异处置记录 |
| 托管/信托账户 + 负债覆盖率报表（GSMA 1.1.1/1.1.2；MPHCL） | 资金挪用、破产风险 | 设计/运行 | 信托账户对账、负债覆盖率、独立审计 |
| 限额/阻断/制裁筛查（GSMA 2.5.2–2.5.4；Safaricom 实时筛查） | AML/CFT、欺诈、制裁风险 | 需求/设计/运行 | 限额配置、筛查日志、阻断演练 |
| 冲正/召回 + maker-checker（M-Pesa 短信冲正 2 小时确认；CBK 第三业务日入账） | 错转、纠纷、不可逆误付 | 需求/运行 | 冲正策略、审批记录、SLA |
| 计划变更窗口 + 双跑 + 回滚（M-Pesa 2015/2017/2025） | 迁移/升级失败 | 发布 | 迁移演练、对账报告、回滚演练、cutover checklist |
| 多活/主备 + 故障注入（M-Pesa 2025 active-active；2017 冗余切换） | 单点故障、机房/数据库故障 | 设计/运行 | 多活演练、RTO/RPO、故障注入报告 |
| 事件分级 + 监管报告 + 补偿（肯尼亚 2026 拟议；CA 2020 草案；M-Pesa 24h 免费） | 监管处罚、声誉、客户流失 | 运行/复盘 | 事件时间线、报告记录、补偿记录 |
| AI 模型清单 + 人工监督 + 护栏（HSBC；DBS；SR 26-2） | 模型漂移、幻觉、越权 | 需求/设计/运行 | 模型卡、eval 集、人工签核、漂移监控 [S49][S50][S62] |
| CI/CD + 回归自动化（DBS 85%+） | 变更回归、发布质量 | 开发/测试 | 流水线记录、回归报告、变更失败率 |
| API 版本化 + 沙箱（Stripe；Daraja 3.0） | 集成破坏、合作伙伴回归 | 需求/发布 | 版本策略、兼容性测试、沙箱用例 |

### 6.2 需裁剪 / 暂不采用

| 机制 | 原因 |
|---|---|
| 全域 active-active 多活 | 10–30 个局点、弱网/离线、成本差异大；采用“中心多活 + 边缘主备 + store-and-forward”，按局点分级 |
| GSMA 全量认证 | 资源有限；用作自评清单，优先 Principle 1/2/4/5；认证 3 年一复评，不能当一次性项目 |
| PCI DSS 全覆盖 | 仅在处理卡数据时适用；纯钱包/账户到账户不自动适用，先做边界界定 |
| SR 26-2 / EU AI Act 合规承诺 | 客户主要位于非洲/中亚/南美（【假设】非美/欧持牌主体）；作为方法论参照，不写合规承诺；注意 EU AI Act 反欺诈例外 [S62][S63] |
| 统一 99.99% 可用性目标 | 离线/低流量局点不经济；采用分级 SLO（中心/边缘/离线），避免“指标好看、体验没变” |
| AI 自动对账/自愈写操作 | 暂不采用；先 read-only + 人工审批 + dry-run；AI 对账需可解释、可回滚 |
| 把供应商认证当质量证明 | 认证是周期性、范围有限的；需持续证据与复评 |

### 6.3 作为 ToB 供应商，质量责任边界在哪里？

**监管责任在持牌运营商**（CBK/CA 监管对象、GSMA 认证对象都是运营商）；**供应商的责任是让运营商“能履行责任”**：交付可验证的控制、可导出的证据、可审计的变更。可用一句话概括：**“我们不持牌，但我们持有证据（we don't hold the license, we hold the evidence）。”** 具体五条：

1. **控制可配置**：限额、费用、汇率、冲正窗口、KYC/AML 规则按法域/运营商配置；每次配置变更留痕、可回滚。
2. **证据可导出**：对账报告、审计日志、模型卡、测试报告、DR 演练报告、事件时间线，按监管/审计格式导出；证据随版本归档。
3. **变更可审计**：版本、配置、模型、提示、工具调用全链路 trace；每次发布生成“证据包（evidence pack）”。
4. **故障可隔离**：多租户隔离、局点隔离、离线 store-and-forward、降级不丢账；一个局点/伙伴故障不扩散。
5. **责任可界定**：合同明确 SLA/RTO/RPO、事件通知时限、审计权、数据驻留、退出/可移植性；运营商负责监管申报，供应商负责证据与修复。

## 7. 待核实 / 开放问题

- JPMorgan ARC-V 原文与分母定义；HSBC 代码数字孪生/TDD/40 仓；蚂蚁 HOP/Finova/60 万行差分验真；国内银行（工行/建行/招行/微众/四川银行）PPT 数字。
- bKash、OPay、PalmPay、Pix、Nequi 的可用性/故障/架构一手材料；Pix 的 BCB 统计接口本轮 500/超时。
- ISO 20022 原文（iso20022.org/swift.com 403）；GSMA SOTIR 2026 报告 PDF 的国别明细。
- M-Pesa 2018 年 CA/CBK 调查报告未公开；2024 PayBill 故障根因未公布；2025 Fintech 2.0 的 6,000 TPS/active-active 仅有转述，官方口径仅确认“稳定性、容量、反欺诈、AI 驱动对账”。
- 肯尼亚 2026 年网络事件报告规则仍为拟议（proposed），需跟踪最终生效文本与时限。

## 来源

- [S1] Safaricom FY2025 Annual Report and Financial Statements（PDF）—— 公司年报。https://www.safaricom.co.ke/annualreport_2025/wp-content/uploads/2025/08/safaricom-financial-statements.pdf
- [S2] Safaricom FY2026 Earnings Booklet（PDF）—— 公司业绩册。https://www.safaricom.co.ke/images/Downloads/FY26-Earnings-Booklet-2026-7th-May-2026.pdf
- [S3] Business Daily, “Safaricom says migration of M-Pesa successful”, 2015-04-19 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-says-migration-of-m-pesa-successful-6058828
- [S4] Business Daily, “Safaricom to switch M-Pesa off to test major upgrade”, 2015-04-15 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-to-switch-m-pesa-off-to-test-major-upgrade-6058932
- [S5] Business Daily, “Safaricom limits key M-Pesa services ahead of upgrade”, 2015-04-15 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-limits-key-m-pesa-services-ahead-of-upgrade-6058786
- [S6] Business Daily, “Safaricom network failure paralyses millions”, 2017-04-24 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-network-failure-paralyses-millions--6053148
- [S7] Business Daily, “Safaricom customers given free M-Pesa deal”, 2017-04-25 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-customers-given-free-m-pesa-deal-6053048
- [S8] Business Daily, “M-Pesa upgrade to cause 11-hour service outage next Saturday”, 2017-07-09 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/m-pesa-upgrade-to-cause-11-hour-service-outage-next-saturday--6112932
- [S9] Business Daily, “Saturday M-Pesa upgrade outage to last four hours”, 2017-07-13 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/saturday-m-pesa-upgrade-outage-to-last-four-hours-6112666
- [S10] Business Daily, “Safaricom probed over costly M-Pesa outage”, 2018-12-09 —— 媒体。https://www.businessdailyafrica.com/bd/news/safaricom-probed-over-costly-m-pesa-outage-6505310
- [S11] Business Daily, “Safaricom CEO Bob Collymore apologises for recent M-Pesa outage”, 2018-12-20 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-ceo-bob-collymore-apologises-for-recent-m-pesa-outage-6079274
- [S12] Techweez, “M-PESA is Down… Again”, 2018-12-10 —— 媒体。https://techweez.com/2018/12/10/mpesa-loss-of-service/
- [S13] Techweez, “Safaricom Upgrades M-PESA To Handle 6000 Transactions Per Second”, 2025-09-20 —— 媒体。https://techweez.com/2025/09/19/m-pesa-upgrades-to-6000-transactions-per-second/
- [S14] Techweez, “Reminder: M-Pesa Will Be Unavailable Tonight”, 2025-09 —— 媒体。https://techweez.com/2025/09/21/m-pesa-system-outage/
- [S15] Techweez, “Safaricom Launches Daraja 3.0 as New Platform for Developers”, 2025-11-25 —— 媒体。https://techweez.com/2025/11/25/safaricom-daraja-3-fintech-platform-launch/
- [S16] Techweez, “Safaricom Details Why M-PESA Has Been ‘Operating’ Itself”, 2023-02-07 —— 媒体。https://techweez.com/2023/02/07/safaricom-details-why-m-pesa-has-been-operating-itself/
- [S17] Techweez, “M-PESA Services are Currently Down”, 2024-01-09 —— 媒体。https://techweez.com/2024/01/09/m-pesa-services-are-currently-down/
- [S18] Techweez, “M-Pesa Outage Leaves Tokenless Kenyans in Darkness”, 2024-01-23 —— 媒体。https://techweez.com/2024/01/22/mpesa-token-delay/
- [S19] Techweez, “M-Pesa Paybill ‘Technical Issue’ Persists 12 Hours later”, 2024-01 —— 媒体。https://techweez.com/2024/01/23/m-pesa-paybill-unavailable/
- [S20] Business Daily, “M-pesa technical hitch causes panic among customers”, 2009-08-03 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/m-pesa-technical-hitch-causes-panic-among-customers-6031194
- [S21] Business Daily, “Technical hitch halts M-Pesa”, 2010-08-24 —— 媒体。https://www.businessdailyafrica.com/bd/markets/technical-hitch-halts-m-pesa-6224482
- [S22] Business Daily, “Safaricom restores M-Pesa service after outage”, 2013-07-12 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/technology/safaricom-restores-m-pesa-service-after-outage-6138008
- [S23] Business Daily, “M-Pesa users to reverse wrong transactions on SMS”, 2017-10-04 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/m-pesa-users-to-reverse-wrong-transactions-on-sms-6111894
- [S24] Business Daily, “M-Pesa agent charged with withholding Sh392,000 mistakenly sent to her”, 2024-02-07 —— 媒体。https://www.businessdailyafrica.com/bd/news/m-pesa-agent-withholding-sh392-000-mistakenly-sent-to-her-6494888
- [S25] Business Daily, “Safaricom staff, Jkuat student arrested over SIM card fraud”, 2018-07-21 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-staff-jkuat-student-arrested-over-sim-card-fraud-6085504
- [S26] Business Daily, “Safaricom sends home 33 employees as fraud war escalates”, 2023-07-11 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-sends-home-33-employees-as-fraud-war-escalates--6105646
- [S27] Business Daily, “M-Pesa agents to buy ‘float’ from machines”, 2017-12-22 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/m-pesa-agents-to-buy-float-from-machines-6114976
- [S28] Business Daily, “Safaricom triples daily M-Pesa limits to Sh500,000”, 2023-08-15 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-triples-daily-m-pesa-limits-to-sh500-000--6102026
- [S29] Business Daily, “Comesa watchdog probes Airtel Money hidden charges”, 2025-02-01 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/comesa-watchdog-probes-airtel-money-hidden-charges-6077262
- [S30] Business Daily, “What Safaricom, Airtel cross-border payment deal means”, 2026-12-21 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/technology/what-safaricom-airtel-cross-border-payment-deal-means-11256980
- [S31] Business Daily, “Airtel users affected as mobile money outage hits lender”, 2018-02-05 —— 媒体。https://www.businessdailyafrica.com/bd/markets/market-news/airtel-users-affected-as-mobile-money-outage-hits-lender-6214718
- [S32] Business Daily, “M-Pesa gets GSMA global certification for safe payments”, 2018-04-12 —— 媒体。https://www.businessdailyafrica.com/bd/markets/market-news/m-pesa-gets-gsma-global-certification-for-safe-payments--6214270
- [S33] Business Daily, “Tanzania telcos in Africa’s first ‘interoperable’ mobile money pact”, 2014-06-04 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/technology/tanzania-telcos-in-africa-s-first-interoperable-mobile-money-pact-6139746
- [S34] Business Daily, “Airtel restores service after outage lasting 27 hours”, 2019-10-17 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/airtel-restores-service-after-outage-lasting-27-hours-6092234
- [S35] Business Daily, “Safaricom, Airtel to pay users for outages in law change”, 2020-09-10 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-airtel-to-pay-users-for-outages-in-law-change-6108906
- [S36] Business Daily, “Mobile money users risk losses under new rules”, 2013-04-16 —— 媒体。https://www.businessdailyafrica.com/bd/markets/mobile-money-users-risk-losses-under-new-rules--6237896
- [S37] Business Daily, “M-Pesa, Airtel Money must report all mobile cash theft to CBK”, 2026-10-04 —— 媒体。https://www.businessdailyafrica.com/bd/corporate/companies/m-pesa-airtel-money-must-report-all-mobile-cash-theft-to-cbk-11165168
- [S38] Business Daily, “Court orders probe into Safaricom system hack claim”, 2017-05-26 —— 媒体。https://www.businessdailyafrica.com/bd/economy/court-orders-probe-into-safaricom-system-hack-claim--6344396
- [S39] GSMA, Mobile Money Certification Principles（PDF）—— 标准原文。https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf
- [S40] GSMA, State of the Industry Report on Mobile Money 2026 —— 行业报告。https://www.gsma.com/sotir/
- [S41] GSMA Mobile Money Certification, Certified Mobile Money Providers —— 官方名单。https://gsmamobilemoneycertification.com/certified-mmps/
- [S42] GSMA, GSMA Mobile Money Certification —— 官方页面。https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/mobile-money/certification/
- [S43] PCI SSC, PCI Data Security Standard —— 标准原文。https://www.pcisecuritystandards.org/standards/pci-dss
- [S44] PCI SSC, Secure Software —— 标准原文。https://www.pcisecuritystandards.org/standards/secure-software/
- [S45] PCI SSC, PIN Security —— 标准原文。https://www.pcisecuritystandards.org/standards/pin-security/
- [S46] MTN, “MTN Group Fintech Summit 2025” —— 公司新闻。https://www.mtn.com/mtn-group-fintech-summit-2025-shaping-the-future-of-africas-digital-financial-ecosystem/
- [S47] MTN, “MTN Group Fintech advances digital transformation through strategic technology partnership”, 2026-06-09 —— 公司新闻。https://www.mtn.com/mtn-group-fintech-advances-digital-transformation-through-strategic-technology-partnership/
- [S48] Nequi, Sala de prensa —— 公司官网。https://www.nequi.com.co/conocenos/sala-de-prensa
- [S49] DBS, Annual Report 2025（PDF）—— 公司年报。https://www.dbs.com/iwov-resources/images/investors/annual-report/dbs-annual-report-2025.pdf
- [S50] HSBC, “HSBC to establish Global AI Centre of Excellence in Singapore” —— 公司新闻。https://www.hsbc.com/news-and-views/news/hsbc-news-archive/hsbc-to-establish-global-ai-centre-of-excellence-in-singapore
- [S51] HSBC, “HSBC and Google Cloud announce transformative AI banking partnership” —— 公司新闻。https://www.hsbc.com/news-and-views/news/hsbc-news-archive/hsbc-and-google-cloud-announce-transformative-ai-banking-partnership
- [S52] HSBC, “We’re partnering with AI powerhouse Mistral” —— 公司新闻。https://www.hsbc.com/news-and-views/news/hsbc-news-archive/we-re-partnering-with-ai-powerhouse-mistral
- [S53] JPMorganChase, “LLM Suite named 2025 ‘Innovation of the Year’ by American Banker”, 2025-06-03 —— 公司博客。https://www.jpmorgan.com/technology/news/llmsuite-ab-award
- [S54] Stripe, Idempotent requests —— 官方文档。https://docs.stripe.com/api/idempotent_requests
- [S55] Stripe, Versioning —— 官方文档。https://docs.stripe.com/api/versioning
- [S56] Adyen, API idempotency —— 官方文档。https://docs.adyen.com/development-resources/api-idempotency
- [S57] PayPal, Idempotency —— 官方文档。https://developer.paypal.com/api/rest/reference/idempotency/
- [S58] Square, Idempotency —— 官方文档。https://developer.squareup.com/docs/build-basics/common-api-patterns/idempotency
- [S59] Banco Central do Brasil, Pix Dados Abertos（Olinda API）—— 官方开放数据接口（本轮查询 500/超时）。https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/
- [S60] Click（乌兹别克斯坦）官网 —— 公司官网。https://click.uz
- [S61] Kaspi.kz（哈萨克斯坦）官网 —— 公司官网。https://kaspi.kz
- [S62] Federal Reserve, SR 26-2 “Revised Guidance on Model Risk Management”, 2026-04-17 —— 监管原文。https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
- [S63] EU AI Act, Annex III（高风险清单，含 5(b) 信用评估与反欺诈例外）—— 监管原文。https://artificialintelligenceact.eu/annex/3/
