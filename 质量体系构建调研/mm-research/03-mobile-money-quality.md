# MM-03 MobileMoney 行业质量风险与看护：从事故到“资金安全不变量”
> 调研线：MM-03 行业质量风险与看护 ｜ 日期：2026-12-28 ｜ 状态：调研稿

**证据标注约定**：本文沿用章程第 4 节规范。【事实】= 公开事实（带 URL）；【归纳】= 对公开案例的归纳；【判断】= 作者判断/建议；【假设】= 对未知项的合理假设；【转述】= 未能核实一手来源、仅据二手资料。厂商自报的可用性/TPS 数字均标注“自报”。

## 0. 一页摘要

1. **M-Pesa 的架构史就是两次“高风险迁移”史。** 2015 年 G1→G2 把平台从德国迁回肯尼亚（320 人、8 轮测试演练、约 12.5 小时切换窗）【事实】；2025-09-22 切换到云原生 Fintech 2.0（自报 6,000 TPS）【事实】。两次都靠“多轮演练 + 退出方案”过关——这就是发布阶段门禁的行业原型。
2. **停机在肯尼亚已是监管事件。** 2018-12-08 停机超 5 小时，Safaricom 称因“数据库退化”；ICT 部长责令 CA 与 CBK 联合调查【事实】。2023 年 CBK 行长公开称 M-Pesa 停机对经济构成“风险”【转述】。
3. **欺诈主战场在“人”不在“技术”。** GSMA 2024 年 34 国调研：身份欺诈 90.38%、社会工程 88.46%、内鬼 86.54%、SIM swap 78.85%【转述，原 PDF 未抓取】。质量围栏必须覆盖代理、客服等“人在环”环节。
4. **行业已有可对标的看护标尺。** GSMA Mobile Money Certification 八原则、近 300 条准则；原则 1 要求“托管账户资金 = 流通中电子货币负债总额”【事实】——这本身就是一条行业级不变量。
5. **弱网重试导致的“重复扣款/半完成交易”是头号账务风险。** GCash 官方把“系统停机时重复扣款”列为退款情形【事实】；2024-01 M-Pesa Paybill 间歇性故障导致“部分交易未完成”【事实】；肯尼亚判例显示错误转账只能追回尚未被取走的部分【事实】。
6. **本文提出 18 条资金安全不变量**，按验证强度分四层（属性/形式化 → 对账 → 生产校验 → 人工抽检），并映射到七阶段门禁。
7. **多局点 ToB 交付的核心矛盾：** 同一核心要在监管强度差异极大的局点运行（肯尼亚 CA+CBK 双监管、乌干达 24 小时事件报告、坦桑尼亚强制互操作）。【判断】不变量是跨局点不变的“宪法”，门禁强度可按局点裁剪。

## 1. 业务模型与技术特征

### 1.1 账户体系与资金流

| 对象 | 说明 | 质量含义 |
|---|---|---|
| 用户钱包（customer wallet） | 挂在手机号上的电子货币（e-money）余额；GSMA 认证 1.1.1 要求托管账户资金等于流通中电子货币负债总额【事实：[GSMA 原则](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf)】 | 【判断】余额之和 = 托管余额，是所有不变量之母 |
| 代理浮存（agent float / e-float） | 代理用现金换入电子浮存再为客户 cash-in/out；城市代理缺 e-float、农村代理缺现金【事实：[World Bank/IFC 流动性工具包](https://openknowledge.worldbank.org/bitstream/handle/10986/28407/117459-WP-Tool-10-5-Liquidity-Management-Series-IFC-mobile-money-toolkit-PUBLIC.pdf?sequence=1&isAllowed=y)】 | 【判断】浮存首先是流动性风险，但浮存账户与现金账户之间的错账会同时引发账务风险 |
| 商户 / Paybill / Till | 商户收款与账单支付；2024-01 Paybill 故障导致 KPLC 购电受阻【事实：[Citizen Digital](https://www.citizen.digital/article/safaricom-confirms-m-pesa-paybill-service-is-down-n335308)】 | 【判断】商户对账涉及第三方多方核对，差错处理要有 SLA |
| 佣金（commission） | 代理/商户按交易分账；“佣金欺诈”在 GSMA 调研中占 55.77%【转述】 | 【判断】分账守恒：佣金 + 商户净额 + 平台收入 = 手续费 |
| 互操作（interoperability） | 坦桑尼亚 2014–2016 年率先实现运营商间互操作【事实：[CGAP](https://www.cgap.org/sites/default/files/publications/slidedeck/2018_05-Slidedeck-Interoperability-in-East-Africa-Dispatches-from-the-Home-of-Mobile-Money.pdf)】；M-Pesa 接入 PesaLink 于 2025-01 向 CBK 提案【转述：[移动支付网](https://m.mpaypass.com.cn/news/202501/26114442.html)】 | 【判断】互操作放大“半完成交易”：双方各记一笔，必须对平 |

### 1.2 架构演进时间线

| 时间 | 事件 | 证据等级 |
|---|---|---|
| 2007 | Safaricom 与 Vodafone 推出 M-Pesa；后端最初由 Sagentia 开发，2009 年转交 IBM | 【事实：[Taylor & Francis](https://www.tandfonline.com/doi/full/10.1080/01972243.2023.2259895)】 |
| 2015-04 | G1（托管于德国 Rackspace，受光纤中断困扰）→ G2（迁回肯尼亚）；320 名顾问、8 轮测试；切换窗 4 月 17 日 23:00 至 19 日 11:30 | 【事实：[CIO](https://www.cio.de/article/3681075/safaricom-to-open-m-pesa-apis-completes-data-center-migration.html)、[JKUAT](https://www.jkuat.ac.ke/school/scit/?p=17487)】 |
| 2016-05 | Bloomberg 报道迁移后容量由 320 TPS 提升至 900 TPS | 【事实：[Bloomberg](https://www.bloomberg.com/news/articles/2016-05-09/vodafone-mobile-money-volumes-boosted-by-sports-betting-in-kenya)】 |
| 2024 | GSMA：全球 21 亿注册账户、5.14 亿月活、年交易额 1.68 万亿美元 | 【事实：[GSMA SOTIR 2025](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2025/10/SOTIR-2025-Global-Deep-Dive_r.pdf)】 |
| 2025-09-22 | 切换到 Fintech 2.0（云原生，自报 6,000 TPS）；210 名本地工程师 + 100 名海外专家，3 小时窗口 | 【事实：[Safaricom 新闻稿](https://www.safaricom.co.ke/media-center-landing/press-releases/safaricom-announces-largest-m-pesa-upgrade-yet-ushering-in-the-next-generation-of-innovation)、[itWeb](https://itweb.africa/article/safaricom-announces-upgrade-of-m-pesa-platform/dgp45MaBp5JqX9l8)、[TechCabal](https://techcabal.com/2025/09/22/m-pesa-core-upgrade-complete/)】 |
| FY2026 | M-Pesa 处理 464 亿笔、KShs 41.68 万亿；自报可用性 99.999% | 【自报：[Safaricom FY26 投资要点](https://www.safaricom.co.ke/annualreport_2026/introduction/the-strategic-drivers-for-our-investment-case/)】 |

### 1.3 多通道及其质量特征

| 渠道 | 特征 | 典型风险 | 【判断】对测试设计的要求 |
|---|---|---|---|
| USSD（Unstructured Supplementary Service Data） | 非结构化补充业务数据，功能机可用、会话有超时 | 会话中断后状态丢失；菜单版本碎片化 | 会话超时/重入的契约测试；各局点 USSD 网关版本矩阵 |
| STK（SIM Toolkit） | SIM 卡应用菜单，M-Pesa 2018 与 2024 停机均同时影响 STK 与 App【事实：[Kenya Times](https://thekenyatimes.com/breaking-news/safaricom-mpesa-down-kenyans-experience-challenges/)】 | 与 USSD 共享核心，核心故障即全渠道瘫痪 | 渠道降级演练：核心不可用时的只读/排队策略 |
| 智能机 App / MySafaricom | 依赖数据网络 | 弱网重试、重复提交 | 幂等键（idempotency key）端到端验证 |
| 代理 App | 代理为客户端操作，涉及浮存 | 代理欺诈、浮存不足 | 代理侧限额与“四眼”复核测试 |
| 商户 API（GSMA Mobile Money API） | REST/JSON，统一所有常见用例【事实：[GSMA API 门户](https://developer.mobilemoneyapi.io/api-versions-1.0/)】 | 回调丢失、超时后状态不明 | 回调重放、状态查询补偿（“先查再重试”） |
| 银行互操作（PesaLink 等） | 跨机构结算 | 双方记账不一致、结算延迟 | 双边对账文件互验 |

### 1.4 行业标准与监管基线

| 标准/监管 | 要点 | 证据 |
|---|---|---|
| GSMA Mobile Money Certification | 八原则：资金保护、AML/CFT/反欺诈、人员管理（员工/代理/第三方）、运营质量、系统安全、透明度、客户服务、数据隐私；近 300 条准则，需全部符合【事实：[Toolkit](https://gsmamobilemoneycertification.com/mobile-money-certification-toolkit/)、[Quick Guide](https://www.gsma.com/mobilefordevelopment/wp-content/uploads/2018/12/GSMA-Mobile-Money-Certification-Quick-Guide-English.pdf)】 | 独立第三方评估；代理管理要求现场走访与神秘顾客【事实：[Certification Guidance](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2024/04/Mobile_Money_Certification_Guidance.pdf)】 |
| GSMA Mobile Money API | 统一 REST/JSON 接口，定义商户支付、转账等对象 | 【事实，同上】 |
| ISO 20022 camt.053/054 | 银行对账单与借贷记通知报文，是对账文件的标准载体【事实：[SWIFT 实施指南](https://www2.swift.com/knowledgecentre/rest/v1/publications/s_corp_stdsmx_msg_impl_guid/1.0/s_corp_stdsmx_msg_impl_guid.pdf)】 | 【判断】与银行/互操作方的对账文件优先采用 ISO 20022 |
| PCI DSS v4.0.1 要求 10 | 日志每日自动审查（10.4.1.1，2025-03-31 起生效）、保留 12 个月 | 【转述：[Ampcus 解读](https://www.ampcuscyber.com/blogs/pci-dss-requirement-10/)】 |
| CPMI-IOSCO PFMI 原则 8 | 结算最终性：最迟于价值日终完成最终结算，宜日内或实时【事实：[BIS](https://www.bis.org/pfmi/generate/pdf.htm?jurisdiction=Australia)】 | 【判断】“交易终态”定义需与结算最终性对齐 |
| 乌干达 BoU | 支付运营商须 24 小时内报告欺诈、安全事件与重大服务中断 | 【转述：[Monitor](https://www.monitor.co.ug/uganda/business/finance/mobile-money-operators-must-notify-bou-of-fraud-theft-cases--6709474)】 |
| 肯尼亚 | 2018 年 CA+CBK 联合调查 M-Pesa 停机；2026 年 CA 就《KICA 合规与执法条例》征求意见，拟对服务质量不达标处以最高 0.2% 营收罚款 | 【事实：[Business Daily 2018](https://www.businessdailyafrica.com/bd/news/safaricom-probed-over-costly-m-pesa-outage-6505310)；草案：[ICT 部征求意见稿](https://ict.go.ke/sites/default/files/2026-08/19-08-26%20Kenya%20Information%20and%20Communication%20%28Compliance%20and%20Enforcement%29%20Regulations%202026.pdf)、[Business Daily 2026](https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-airtel-to-pay-users-for-outages-in-law-change-6108906)】 |

## 2. 重大事故与教训

### 2.1 事故案例表

| 事故案例 | 时间/影响 | 根因（公开信息） | 若有怎样的围栏可以避免/缩短 | 证据 |
|---|---|---|---|---|
| M-Pesa 全面停机（肯尼亚） | 2018-12-08，超 5 小时；餐饮、购物受阻 | Safaricom 称“数据库退化” | 运行阶段：数据库退化指标的领先告警 + 自动切换只读副本；发布阶段：容量/退化混沌演练；复盘阶段：监管联合调查后形成整改清单 | 【事实：[The Star](https://www.the-star.co.ke/sports/basketball/2018-12-08-kenyans-outraged-as-safaricom-apologises-for-crashed-system)、[Xinhua](http://www.xinhuanet.com/english/2018-12/09/c_137661763.htm)、[BD](https://www.businessdailyafrica.com/bd/news/safaricom-probed-over-costly-m-pesa-outage-6505310)】 |
| M-Pesa 全国性延迟 | 2024-01-09，数小时；STK 与 App 均受影响 | 对外称“例行维护”，具体原因未公开 | 发布阶段：维护窗口与真实故障的区分要有可审计的变更记录；运行阶段：维护期间的全渠道探活 | 【事实：[Pulse](https://www.pulse.co.ke/story/safaricom-addresses-nationwide-mpesa-delays-following-customer-complaints-on-x-2024072915224589276)】 |
| M-Pesa Paybill 间歇性故障 | 2024-01-22/23；“部分交易未完成”，KPLC 购电受阻 | 未公开；周一称已解决，周二复发 | 运行阶段：半完成交易自动识别与 T+0 补单/冲正；发布阶段：修复后需延长观察期，不得“宣布解决”即撤守 | 【事实：[Citizen Digital](https://www.citizen.digital/article/safaricom-confirms-m-pesa-paybill-service-is-down-n335308)、[AllAfrica](https://allafrica.com/stories/202401230312.html)】 |
| M-Pesa G1 时代服务延迟 | 2015 年前 | 平台托管于德国，受光纤中断与传输运营商问题影响，故障需回报德国处理，最长 30 分钟 | 设计阶段：数据驻留与就近运维本身就是韧性设计；运行阶段：本地化告警与处置权限 | 【事实：[CIO](https://www.cio.de/article/3681075/safaricom-to-open-m-pesa-apis-completes-data-center-migration.html)】 |
| SIM swap 导致 M-Pesa 与银行账户被盗刷 | 2022 年起多起诉讼；2026 年上诉案 | 运营商称 SIM swap 通过了地理位置核验与个性化安全问题；用户 M-Pesa 资金未损，损失在银行侧 | 设计阶段：SIM swap 后冷静期 + 高风险交易二次验证；测试阶段：SIM swap 场景的跨机构契约测试 | 【事实：[KEHC 9771/2026](https://new.kenyalaw.org/akn/ke/judgment/kehc/2026/9771/eng@2026-06-18/source.pdf)、[DTB v Ahuja](https://new.kenyalaw.org/akn/ke/judgment/kehc/2026/15717/eng@2026-10-08/source)】 |
| 错误转账追回不完整 | 2024-03 交易，2026 判决 | 收款号码输错一位；12,000 KShs 仅追回 483 KShs，其余已被取走 | 设计阶段：收款人姓名确认（M-Pesa 现已支持）；运行阶段：错误转账的快速冻结流程与 SLA | 【事实：[KEHC E1441/2026](https://new.kenyalaw.org/akn/ke/judgment/kehc/2026/12609/eng@2026-07-30/source.pdf)】 |
| Fuliza 透支欺诈案 | 2025-07 开庭，8 名被告，涉案超 5 亿 KShs（指控，未定罪） | 据报为针对透支额度的欺诈 | 运行阶段：额度类产品的速率/模式异常检测；测试阶段：边界与并发透支测试 | 【转述：[The Star](https://www.the-star.co.ke/news/2025-07-02-hearing-of-sh500m-fuliza-fraud-case-set-for-july-17)】 |
| MTN Ghana 数据泄露 | 2025-04-24 确认；约 5,700 名加纳客户个人信息可能受影响，公司称无证据表明 MoMo 钱包被直接访问 | 未授权访问客户个人信息 | 运行阶段：数据访问审计与异常导出告警；设计阶段：PII 最小化与脱敏 | 【转述：[GhanaWeb 专栏](https://www.ghanaweb.com/mobile/GhanaHomePage/features/Cybersecurity-and-the-cost-of-ignoring-early-warnings-in-Ghana-s-financial-sector-2064746)】 |
| pawaPay 聚合层 MTN MoMo 多国降级 | 2025-07-14，约 12 小时；喀麦隆、刚果（布）、加纳、尼日利亚、卢旺达、乌干达、赞比亚 | 聚合商向运营商升级，原因未在状态页说明 | 设计阶段：多运营商路由与熔断；运行阶段：按运营商的成功率分段监控 | 【事实：[pawaPay 状态页](https://status.pawapay.io/incidents/w8vx4k9k7kq1)】 |
| 巴西 Pix 多行接入故障 | 2025-02-07 | 央行称 SFN 网络不稳定，部分参与机构访问央行系统受阻； contingency network 已启动 | 设计阶段：双网络接入（尼日利亚 CBN 2026-01 起对 POS 强制双连接【事实：[Detail Solicitors 解读](https://www.detailsolicitors.com/wp-content/uploads/2026/01/Analysis-of-CBNs-New-Regulations-on-Cash-Management-and-Dual-Connectivity-of-Payment-Terminals.pdf)】） | 【事实：[Estadão](https://www.estadao.com.br/einvestidor/cenarios-e-mercado/pix-esta-fora-do-ar-banco-central-se-explica/)】 |
| 代理浮存侵占 | 2014-05 Migori 案：代理店员盗取 99,646 KShs 浮存，被判盗窃罪 | 内部人员经手浮存 | 运行阶段：代理账日终对账 + 例外报告；设计阶段：职责分离（经手现金者不记浮存账） | 【事实：[KEHC 6749/2017](https://new.kenyalaw.org/akn/ke/judgment/kehc/2017/6749/eng@2017-01-31/source.pdf)】 |

### 2.2 从事故中归纳的四条教训

- 【归纳】**核心平台是单点。** 2018、2024 两次停机均同时影响 STK、App、Paybill，并外溢到银行、电力等依赖方。核心不可用时的“降级模式”比“可用性数字”更重要。
- 【归纳】**“宣布恢复”早于“真正恢复”。** 2024-01 Paybill 故障周一宣布解决、周二复发。恢复公告应有数据支撑（成功率回到基线并持续 N 分钟）。
- 【归纳】**半完成交易是常态而非异常。** 几乎每次故障都伴随“部分交易未完成”。系统设计必须把“状态未知”当作一等公民。
- 【归纳】**欺诈损失多发生在“信任链”而非“加密链”。** SIM swap、社会工程、代理侵占都不需要攻破系统。

## 3. 质量风险清单（按严重度排序）

严重度 = 资金损失可能性 × 影响面 × 恢复难度。【判断】

| # | 风险 | 可能后果 | 严重度 | 行业证据 |
|---|---|---|---|---|
| R1 | 账务一致性破坏（复式记账不平、分布式事务半提交） | 用户资金凭空增减；托管余额与负债不符，触发监管 | 极高 | GSMA 认证原则 1 |
| R2 | 弱网/超时重试导致重复扣款或重复入账 | 直接资金损失、客户投诉、退款成本 | 极高 | GCash 退款政策；2024 Paybill“交易未完成” |
| R3 | 交易状态不确定（半完成、回调丢失） | 对账挂账、人工处理积压 | 高 | 同上 |
| R4 | 内鬼/代理欺诈 | 浮存与佣金损失；GSMA 调研内鬼 86.54% | 高 | 【转述】GSMA 2024；Migori 判例 |
| R5 | SIM swap / 账户接管 | 账户被盗刷；跨机构责任争议 | 高 | 肯尼亚多起上诉案 |
| R6 | 代理浮存与流动性失衡 | 代理无法 cash-out，服务“名义可用、实际不可用” | 高 | IFC 工具包 |
| R7 | 核心停机（单点） | 全国性经济影响、监管调查 | 高 | 2018、2024 停机 |
| R8 | 峰值容量不足（发薪日、节假日、促销、体育博彩） | 延迟、超时进而引发 R2 | 中高 | Bloomberg 2016：博彩推动交易量 |
| R9 | 汇率与多货币换算差错 | 跨境汇款（M-Pesa Global FY26 6,475 亿 KShs）差错 | 中高 | Safaricom FY26 自报 |
| R10 | 第三方依赖故障（银行、电信网关、电力、互操作交换） | 连锁不可用 | 中 | Pix 2025；pawaPay 2025 |
| R11 | 监管合规偏差（AML/KYC、事件报告时限） | 处罚、牌照风险 | 中 | BoU 24 小时报告；肯尼亚罚款草案 |
| R12 | 低识字率用户的 UX 安全 | 误转账、被诱导授权 | 中 | 错误转账判例 |
| R13 | 数据驻留与 PII 泄露 | 合规与信任损失 | 中 | MTN Ghana 2025；G1→G2 数据本地化 |
| R14 | 多渠道行为不一致 | 同一交易在不同渠道状态不同 | 中 | 【判断】 |
| R15 | 可用性自报数字与实际体验脱节 | 错误预算失真 | 低中 | 自报 99.999% vs 第三方“每季一两次停机”的描述【转述】 |

## 4. “资金安全不变量”清单（18 条）

验证方式缩写：**PT** 属性测试（property-based testing）；**FV** 形式化验证（如 TLA+）；**UT** 单元测试；**RE** 对账（T+0 实时/T+1 日终）；**PC** 生产校验（在线断言）；**HC** 人工抽检/审计。阶段：需求 / 设计 / 开发 / 测试 / 发布 / 运行 / 复盘。

### 4.1 A 类：账务守恒（Invariant of Conservation）

| ID | 不变量 | 验证方式 | 阶段 | 门禁证据 |
|---|---|---|---|---|
| I-01 | 任何时刻 Σ(所有账户余额) = 托管账户资金 + 在途资金 | RE（T+0 分钟级 + T+1 日终）；PC；HC 季度审计 | 运行、复盘 | 对账报告、差异为零或全部进入挂账队列的记录 |
| I-02 | 每笔交易的借贷分录金额相等且不少于两条（复式记账） | UT；PT；FV（状态机） | 开发、测试 | 分录平衡断言通过；PT 生成 N 万笔随机交易 |
| I-03 | 账户余额只能通过成对分录变动，不存在“裸更新” | 静态分析规则；代码评审；PC | 开发、运行 | 静态扫描零告警；数据库触发器/审计日志 |
| I-04 | 佣金分账守恒：佣金 + 商户净额 + 平台收入 + 税费 = 手续费 | UT；PT（随机分账比例）；RE | 测试、运行 | 分账舍入规则版本化；分账对账 |
| I-05 | 代理浮存账户：e-float 变动 = 现金变动的镜像，净头寸可追溯 | RE（T+1）；HC（现场走访/神秘顾客，GSMA 认证要求） | 运行 | 浮存对账；代理例外报告 |

### 4.2 B 类：交易状态唯一性（Uniqueness & Finality）

| ID | 不变量 | 验证方式 | 阶段 | 门禁证据 |
|---|---|---|---|---|
| I-06 | 同一幂等键（idempotency key）至多产生一次资金变动 | UT；PT（并发重放）；混沌（注入超时） | 开发、测试 | 并发测试报告；混沌实验记录 |
| I-07 | 一笔交易在任一时刻只有一个状态；状态只能沿合法路径单向迁移（不可逆） | FV（TLA+ 状态机）；UT；PC | 设计、测试、运行 | 状态机模型检查通过；生产非法迁移计数为零 |
| I-08 | 交易终态唯一且不可变：到达终态后任何重试/回调均不改变资金 | PT；RE | 测试、运行 | 回调重放测试；终态后变动告警 |
| I-09 | “状态未知”是显式状态：超时后系统必须先查询再决定，不得盲目重试 | 架构规则（设计评审）；契约测试；混沌 | 设计、测试 | API 契约含状态查询端点；故障注入测试报告 |
| I-10 | 冲正（reversal）与原交易一一对应，冲正总额 ≤ 原交易金额 | UT；RE；HC | 测试、运行 | 冲正对账；孤儿冲正告警 |

### 4.3 C 类：外部一致性与边界

| ID | 不变量 | 验证方式 | 阶段 | 门禁证据 |
|---|---|---|---|---|
| I-11 | 汇率换算双向一致：正向换算再逆向，误差 ≤ 声明舍入界 | PT；UT | 开发、测试 | PT 报告；汇率版本快照 |
| I-12 | 任何账户余额不得为负，除非产品显式允许（透支类）且有额度上限 | PT；PC；FV | 测试、运行 | 并发透支测试；负余额告警 |
| I-13 | 限额（单笔/日/代理/KYC 层级）在并发下不被突破 | PT（并发）；混沌 | 测试 | 并发限额测试报告 |
| I-14 | 互操作交易：本方记账与对方对账文件逐笔一致，差异全部进入差错队列 | RE（T+1 双边）；契约测试 | 测试、运行 | 双边对账报告；差错队列 SLA |
| I-15 | 托管资金与平台运营资金隔离（ring-fencing），任何自动化流程不得在两者间划转 | 架构规则；PC；HC 审计 | 设计、运行、复盘 | 账户权限矩阵；审计报告 |
| I-16 | 所有资金变动均有不可篡改的审计日志（谁/何时/何渠道/何幂等键） | UT；PC；HC | 开发、运行 | 日志完整性校验；PCI 10.3.4 类要求 |

### 4.4 D 类：韧性与可恢复性

| ID | 不变量 | 验证方式 | 阶段 | 门禁证据 |
|---|---|---|---|---|
| I-17 | 任一节点/任一可用区故障后，账务状态可恢复到一致快照（RPO=0 对已确认交易） | 混沌；灾备演练 | 测试、发布、运行 | 演练报告；RPO/RTO 实测值 |
| I-18 | 发布/迁移前后：迁移前快照与迁移后快照的 Σ余额、Σ挂账、Σ在途逐项相等 | RE（迁移对账）；HC 复核 | 发布 | 迁移对账报告 + 具名复核人 |

> 【判断】I-01、I-06、I-07、I-18 是“必选四条”：任何一条缺失都无法向监管或客户证明资金安全。其余按局点监管强度裁剪。

## 5. 总表：风险 → 后果 → 不变量 → 门禁 → 证据 → 阶段

| 风险 | 可能后果 | 不变量 | 门禁（确定性规则/测试/对账/监控） | 证据 | 阶段 |
|---|---|---|---|---|---|
| R1 账务一致性 | 资金凭空增减、托管不符 | I-01、I-02、I-03、I-15 | 分录平衡断言；裸更新静态扫描；T+0/T+1 对账；托管隔离权限矩阵 | 对账报告、扫描结果、审计 | 开发/测试/运行/复盘 |
| R2 重复扣款 | 直接损失、投诉 | I-06、I-08、I-10 | 并发重放 PT；超时注入混沌；冲正对账 | 并发测试报告、混沌记录 | 开发/测试/运行 |
| R3 状态不确定 | 挂账积压 | I-07、I-09 | TLA+ 状态机模型检查；“先查再重试”契约测试 | 模型检查输出、契约测试 | 设计/测试 |
| R4 内鬼/代理欺诈 | 浮存与佣金损失 | I-04、I-05、I-16 | 分账守恒 PT；代理日终对账；职责分离规则；审计日志完整性 | 分账对账、代理例外报告 | 测试/运行 |
| R5 SIM swap/接管 | 盗刷、责任争议 | I-12、I-13、I-16 | SIM swap 冷静期规则测试；限额并发测试；跨机构契约测试 | 契约测试报告、告警记录 | 设计/测试/运行 |
| R6 代理流动性 | 服务名义可用 | I-05 | 浮存阈值监控；再平衡（rebalancing）提醒；神秘顾客 | 浮存仪表、走访记录 | 运行 |
| R7 核心停机 | 全国影响、监管 | I-17 | 全链路压测；AZ 故障混沌；灾备切换演练；监管报告时限（BoU 24h） | 演练报告、事件报告 | 测试/发布/运行 |
| R8 峰值容量 | 延迟→R2 | I-06、I-13 | 发薪日/节假日峰值压测（按局点日历）；容量门禁 | 压测报告 | 测试/发布 |
| R9 汇率多货币 | 跨境差错 | I-11 | 双向换算 PT；汇率版本快照与生效时间校验 | PT 报告 | 开发/测试 |
| R10 第三方依赖 | 连锁不可用 | I-14、I-17 | 双连接/多路由演练；双边对账；第三方 SLA 监控 | 对账报告、演练 | 设计/运行 |
| R11 监管合规 | 处罚 | I-15、I-16 | 合规规则引擎测试；事件报告时钟监控；认证准则映射 | 合规矩阵、报告时间戳 | 需求/运行/复盘 |
| R12 低识字率 UX | 误转账 | I-10 | 收款人姓名确认测试；错误转账冻结 SLA | UAT 记录、SLA 仪表 | 需求/测试/运行 |
| R13 数据驻留/PII | 合规与信任 | I-16 | 数据驻留策略即代码；PII 访问审计告警 | 策略扫描、审计日志 | 设计/运行 |
| R14 多渠道不一致 | 状态分歧 | I-07 | 跨渠道同一交易契约测试；渠道探活 | 契约测试报告 | 测试/运行 |
| R15 可用性失真 | 错误预算失真 | — | 自报口径与第三方口径并报；成功率基线与恢复公告门槛 | SLO 仪表、事件时间线 | 运行/复盘 |

## 6. 行业看护实践

| 实践 | 内容 | 可借鉴点 | 来源 |
|---|---|---|---|
| 迁移前多轮演练 | G2 迁移 8 轮测试；Fintech 2.0 “dry runs 与 dress rehearsal”，并有退出方案 | 发布门禁：演练次数、退出方案、切换窗口为硬性条件 | 【事实：CIO、JKUAT、Safaricom 新闻room（后者 403，据搜索摘要转述）】 |
| 分阶段恢复公告 | 2024-01 故障“宣布解决后复发” | 恢复公告需成功率回到基线并持续 N 分钟 | 【归纳】 |
| GSMA 认证 | 八原则近 300 条，独立评估，代理现场走访与神秘顾客 | 把认证准则映射为门禁清单，一次采集证据多局点复用 | 【事实】 |
| 互操作联合监控 | CGAP 运营清单要求双方“共同监控资金流动并确保持续流动性” | 互操作对账与流动性联合仪表 | 【事实：CGAP】 |
| 结算最终性 | PFMI 原则 8 | 交易终态定义与结算最终性对齐 | 【事实：BIS】 |
| 日志与审查 | PCI DSS 10：每日自动审查、12 个月保留 | 审计日志完整性与审查自动化 | 【转述】 |
| 监管事件报告 | BoU 24 小时；肯尼亚 CA+CBK 联合调查 | 事件分类、上报时钟、监管报告模板作为复盘阶段证据 | 【事实/转述】 |

## 7. 对 MobileMoney 钱包的直接启示

### 7.1 可直接借鉴的机制

| 机制 | 解决什么风险 | 七阶段中的位置 | 需要的证据 |
|---|---|---|---|
| 不变量作为代码（Invariant-as-Code）：每条不变量对应一个可执行断言 + 一条对账规则 | R1–R3 | 需求（写成验收标准）→ 测试（PT/FV）→ 运行（PC/RE） | 断言代码、PT 报告、对账报告 |
| 迁移对账三等式（Σ余额/Σ挂账/Σ在途）+ 具名复核 | 迁移类变更 | 发布 | 迁移对账报告、复核签名 |
| 演练与退出方案作为发布硬门禁 | R7、迁移风险 | 发布 | 演练记录、回退方案 |
| “状态未知”一等公民 + 先查再重试契约 | R2、R3 | 设计、测试 | API 契约、故障注入报告 |
| 恢复公告数据门槛 | R7、R15 | 运行 | 成功率曲线、公告时间线 |
| 认证准则 → 门禁映射矩阵（GSMA 300 条） | R11 | 需求、运行、复盘 | 合规矩阵、证据索引 |
| 代理日终对账 + 神秘顾客 | R4、R6 | 运行 | 代理例外报告、走访记录 |
| 监管事件上报时钟 | R7、R11 | 运行、复盘 | 事件报告时间戳 |

### 7.2 不适用 / 需裁剪的部分

- **大厂“全量回归 + 高自动化”成本模型**：局点带宽与算力有限，【判断】应以风险覆盖 + 不变量断言优先，而非追求用例数。
- **单一监管映射**：肯尼亚（CA+CBK）、乌干达（BoU 24h）、坦桑尼亚（强制互操作）要求不同，【判断】门禁强度按局点参数化，不变量不参数化。
- **PCI DSS 全量适用**：纯账户对账户（A2A）钱包不处理卡数据时，PCI 仅在涉及卡通道（如 M-Pesa Visa 卡）时适用。
- **PFMI 全部原则**：适用于被指定为重要 FMI 的局点；小局点可仅采纳原则 8（最终性）与原则 17（托管风险，如有）。
- 【假设】技术栈为 Kubernetes 上的微服务 + 关系型/分布式数据库；【假设】团队规模在百人级以下，尚无专职 QE 平台团队；【假设】现有门禁以功能测试为主，PT/FV 为空白。

## 8. 待核实 / 开放问题

1. GSMA《Mobile Money Fraud Typologies and Mitigation Strategies》（2024-03）原 PDF 未能抓取，90.38%/86.54%/78.85% 等数字来自 ITU 研讨会幻灯片与二手转述，需下载原文核对。
2. Safaricom 新闻room《What the M-PESA Upgrade Means for Customers》返回 403，"dry runs/dress rehearsal"细节据搜索摘要，需另行核实。
3. 2023 年 CBK 行长关于 M-Pesa 停机风险的表态，Standard 原文未能抓取，仅据搜索摘要。
4. 乌干达 BoU 24 小时报告要求，Monitor 原文 403，需核对《National Payment Systems Regulations》原文。
5. Safaricom 自报 99.999% 可用性与第三方“每季一两次停机”描述之间的口径差异，无独立测量数据。
6. 肯尼亚 2026 年 CA 服务质量罚款条例仍为草案，是否正式颁布需跟踪。
7. M-Pesa 是否已实际接入 PesaLink，仅有 2025-01 提案报道与 2026-11 TechCabal 对 PesaLink 定价争议的报道，上线状态未确认。
8. 华为在 G2/Fintech 2.0 中的具体角色：仅有华为案例页（已 404）与新华社特写，缺官方技术文档。
9. 2018-12-08 停机 CA/CBK 联合调查的最终结论与整改措施是否公开，未找到。
10. Fuliza 欺诈案仍在审理，被告是否定罪未决。

## 来源

- [GSMA Mobile Money Certification Principles](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf) —— 行业标准原文
- [GSMA Mobile Money Certification Toolkit](https://gsmamobilemoneycertification.com/mobile-money-certification-toolkit/) —— 行业标准原文
- [GSMA Certification Quick Guide](https://www.gsma.com/mobilefordevelopment/wp-content/uploads/2018/12/GSMA-Mobile-Money-Certification-Quick-Guide-English.pdf) —— 行业标准原文
- [GSMA Mobile Money Certification Guidance 2024](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2024/04/Mobile_Money_Certification_Guidance.pdf) —— 行业标准原文
- [GSMA State of the Industry Report 2025](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2025/10/SOTIR-2025-Global-Deep-Dive_r.pdf) —— 行业报告
- [GSMA Mobile Money API Developer Portal](https://developer.mobilemoneyapi.io/api-versions-1.0/) —— 行业标准
- [GSMA Fraud Typologies and Mitigation Strategies 2024](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2024/05/Mobile-Money-Fraud-Typologies-and-Mitigation-Strategies-20.05.24.pdf) —— 行业报告（未抓取，转述）
- [ITU DFS Security Episode #8 幻灯片](https://www.itu.int/en/ITU-T/webinars/dfs/20260127/Documents/Sobreira.pdf) —— 国际组织材料（未抓取，转述）
- [CGAP Interoperability in East Africa](https://www.cgap.org/sites/default/files/publications/slidedeck/2018_05-Slidedeck-Interoperability-in-East-Africa-Dispatches-from-the-Home-of-Mobile-Money.pdf) —— 行业研究
- [World Bank/IFC Liquidity Management Toolkit](https://openknowledge.worldbank.org/bitstream/handle/10986/28407/117459-WP-Tool-10-5-Liquidity-Management-Series-IFC-mobile-money-toolkit-PUBLIC.pdf?sequence=1&isAllowed=y) —— 国际组织工具包
- [BIS CPMI-IOSCO PFMI](https://www.bis.org/pfmi/generate/pdf.htm?jurisdiction=Australia) —— 监管标准
- [SWIFT ISO 20022 camt 实施指南](https://www2.swift.com/knowledgecentre/rest/v1/publications/s_corp_stdsmx_msg_impl_guid/1.0/s_corp_stdsmx_msg_impl_guid.pdf) —— 标准实施指南
- [PCI DSS Requirement 10 解读（Ampcus）](https://www.ampcuscyber.com/blogs/pci-dss-requirement-10/) —— 厂商解读（转述）
- [Safaricom 新闻稿：Fintech 2.0 升级](https://www.safaricom.co.ke/media-center-landing/press-releases/safaricom-announces-largest-m-pesa-upgrade-yet-ushering-in-the-next-generation-of-innovation) —— 公司官方
- [Safaricom FY26 投资要点](https://www.safaricom.co.ke/annualreport_2026/introduction/the-strategic-drivers-for-our-investment-case/) —— 公司年报
- [Safaricom FY26 Group CEO 报告](https://www.safaricom.co.ke/annualreport_2026/our-performance/group-ceo-report/) —— 公司年报
- [Safaricom 新闻room：What the M-PESA Upgrade Means for Customers](https://newsroom.safaricom.co.ke/innovation/what-the-m-pesa-upgrade-means-for-customers/) —— 公司官方（403，转述）
- [CIO: Safaricom completes data center migration](https://www.cio.de/article/3681075/safaricom-to-open-m-pesa-apis-completes-data-center-migration.html) —— 媒体
- [JKUAT: Brings M-Pesa Home](https://www.jkuat.ac.ke/school/scit/?p=17487) —— 机构报道
- [Bloomberg: Sports betting lifts M-Pesa volumes](https://www.bloomberg.com/news/articles/2016-05-09/vodafone-mobile-money-volumes-boosted-by-sports-betting-in-kenya) —— 权威媒体
- [Taylor & Francis: IPR and control in M-Pesa expansion](https://www.tandfonline.com/doi/full/10.1080/01972243.2023.2259895) —— 论文
- [The Star: Kenyans outraged as Safaricom apologises for crashed system](https://www.the-star.co.ke/sports/basketball/2018-12-08-kenyans-outraged-as-safaricom-apologises-for-crashed-system) —— 媒体
- [Xinhua: Kenyans stranded as mobile money service outage hits](http://www.xinhuanet.com/english/2018-12/09/c_137661763.htm) —— 权威媒体
- [Business Daily: Safaricom probed over costly M-Pesa outage](https://www.businessdailyafrica.com/bd/news/safaricom-probed-over-costly-m-pesa-outage-6505310) —— 权威媒体
- [Business Daily: Safaricom, Airtel to pay users for outages in law change](https://www.businessdailyafrica.com/bd/corporate/companies/safaricom-airtel-to-pay-users-for-outages-in-law-change-6108906) —— 权威媒体
- [Kenya ICT 部：KICA 合规与执法条例 2026 征求意见稿](https://ict.go.ke/sites/default/files/2026-08/19-08-26%20Kenya%20Information%20and%20Communication%20%28Compliance%20and%20Enforcement%29%20Regulations%202026.pdf) —— 监管草案
- [Pulse: Safaricom addresses nationwide MPESA delays](https://www.pulse.co.ke/story/safaricom-addresses-nationwide-mpesa-delays-following-customer-complaints-on-x-2024072915224589276) —— 媒体
- [Kenya Times: MPESA Services Back](https://thekenyatimes.com/breaking-news/safaricom-mpesa-down-kenyans-experience-challenges/) —— 媒体
- [Citizen Digital: Safaricom confirms M-Pesa PayBill service is down](https://www.citizen.digital/article/safaricom-confirms-m-pesa-paybill-service-is-down-n335308) —— 媒体
- [AllAfrica: Safaricom Restores Paybill Services](https://allafrica.com/stories/202401230312.html) —— 媒体
- [itWeb: Safaricom announces upgrade of M-PESA platform](https://itweb.africa/article/safaricom-announces-upgrade-of-m-pesa-platform/dgp45MaBp5JqX9l8) —— 媒体
- [TechCabal: M-PESA core upgrade complete](https://techcabal.com/2025/09/22/m-pesa-core-upgrade-complete/) —— 媒体
- [Standard: M-Pesa outages pose a risk to Kenyan economy](http://www.standardmedia.co.ke/business/business/article/2001489776) —— 权威媒体（未抓取，转述）
- [Kenya Law: KEHC 9771/2026（SIM swap）](https://new.kenyalaw.org/akn/ke/judgment/kehc/2026/9771/eng@2026-06-18/source.pdf) —— 判决原文
- [Kenya Law: DTB v Ahuja KEHC 15717/2026](https://new.kenyalaw.org/akn/ke/judgment/kehc/2026/15717/eng@2026-10-08/source) —— 判决原文
- [Kenya Law: KEHC E1441/2026（错误转账）](https://new.kenyalaw.org/akn/ke/judgment/kehc/2026/12609/eng@2026-07-30/source.pdf) —— 判决原文
- [Kenya Law: KEHC 6749/2017（代理浮存侵占）](https://new.kenyalaw.org/akn/ke/judgment/kehc/2017/6749/eng@2017-01-31/source.pdf) —— 判决原文
- [The Star: Fuliza fraud case](https://www.the-star.co.ke/news/2025-07-02-hearing-of-sh500m-fuliza-fraud-case-set-for-july-17) —— 媒体（指控未定罪）
- [Monitor: Mobile money operators must notify BoU](https://www.monitor.co.ug/uganda/business/finance/mobile-money-operators-must-notify-bou-of-fraud-theft-cases--6709474) —— 权威媒体（未抓取，转述）
- [GhanaWeb: Cybersecurity in Ghana's financial sector](https://www.ghanaweb.com/mobile/GhanaHomePage/features/Cybersecurity-and-the-cost-of-ignoring-early-warnings-in-Ghana-s-financial-sector-2064746) —— 评论专栏（转述）
- [pawaPay 状态页：MTN OpenAPI 事件](https://status.pawapay.io/incidents/w8vx4k9k7kq1) —— 官方状态页
- [Estadão: Pix fora do ar](https://www.estadao.com.br/einvestidor/cenarios-e-mercado/pix-esta-fora-do-ar-banco-central-se-explica/) —— 权威媒体
- [Detail Solicitors: CBN 双连接指引解读](https://www.detailsolicitors.com/wp-content/uploads/2026/01/Analysis-of-CBNs-New-Regulations-on-Cash-Management-and-Dual-Connectivity-of-Payment-Terminals.pdf) —— 律所解读
- [GCash: Multiple charges for load payment](https://help.gcash.com/hc/en-us/articles/30281393343769-Multiple-charges-for-load-payment) —— 公司官方
- [移动支付网：M-Pesa 接入 PesaLink](https://m.mpaypass.com.cn/news/202501/26114442.html) —— 媒体（转述）
- [TechCabal: PesaLink's bank owners split on cost](https://techcabal.com/2026/11/19/pesalink-kenya-on-cheaper-payments/) —— 媒体
