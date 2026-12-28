# Lead 亲自核实的一手事实（各线可直接引用，标注【事实·Lead核实】）

> 2026-12-28 主会话用 `claude/fetch.py` 抓取原文核实。**这些是本轮唯一经过 lead 验证的一手来源**，引用时保留 URL 与条款号。

## 1. GSMA Mobile Money Certification Principles

- **URL**: https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf
- **状态**: 已下载（16 页 PDF），全文提取成功。版权 © 2019 GSMA。
- **8 条原则**: 1 Safeguarding of Funds / 2 AML-CFT-Fraud / 3 People Management / 4 Quality of Operations / 5 Security of Systems / 6 Transparency / 7 Customer Service / 8 Data Privacy。
- **行业规模数据（原文）**: 截至 2018 年 12 月，866M 注册账户，日处理超 13 亿美元。

### Principle 1: Safeguarding of Funds（原文条款）

| 条款 | 原文 |
|---|---|
| 1.1.1 | "Providers shall ensure that funds equal to the total value of outstanding mobile money liabilities are held in one or more custodial accounts on behalf of the mobile money users" |
| 1.1.2 | "Providers shall ensure that user funds are ring-fenced to prevent attachment from the creditors of the provider in the event of a provider's insolvency" |
| 1.1.3 | 缓解因银行、债券发行人或资金投资实体破产导致资金损失的风险 |
| 1.2.1 | "Where feasible, providers shall only authorise customer transactions in which the debiting and crediting of mobile money accounts is processed in real time" |
| 1.2.2 | "Providers shall regularly reconcile transactions and settle balances with financial ecosystem partners" |

原文附注定义 **financial ecosystem partners**：与移动货币服务连接以提供金融服务的实体，包括银行（托管银行及其他开户行）、批量支付发送/接收方、聚合器、使用 POS 的商户、ATM 提供方、其他（国内与国际）支付服务商。

### Principle 2: AML/CFT/Fraud（节选）

- 2.4 供应商须建立交易监控系统，用于 AML/CFT 与反欺诈
- 2.5.2 "place appropriate risk-based transaction and balance limits on accounts, depending upon the strength of customer identification and verification"
- 2.5.3 "have the ability to block account transactions under certain circumstances"
- 2.5.4 "screen accounts using domestic and international money laundering, terrorist financing, and sanctions watch lists"
- 2.7 制定基于风险的反欺诈政策与措施

### Principle 3: People Management（节选）

- 3.1 对潜在员工、代理与外包服务实体的尽职调查
- 3.3.2 "Providers shall assume responsibility for actions taken on their behalf by their agents (and any sub-agents) under the provider-agent contract"
- 3.4 对员工、代理与外包实体的持续管理与监督

**对不变量的直接支撑**：1.1.1 → I-01 余额总和 = 托管资金；1.2.1 → 实时借贷记（拒绝"受理成功即成功"）；1.2.2 → 定期对账结算；2.5.2/2.5.3 → 限额与阻断能力为强制要求。

---

## 2. 美联储 SR 26-2（Model Risk Management）

- **URL（封面信）**: https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm
- **URL（正文附件，12 页 PDF）**: https://www.federalreserve.gov/supervisionreg/srletters/sr2602a1.pdf
- **标题**: "Revised Guidance on Model Risk Management"
- **日期**: April 17, 2026
- **签发**: 美联储（Board of Governors）、OCC、FDIC 三家联合
- **适用**: "expected to be most relevant to banking organizations with over $30 billion in total assets"；≤$30B 机构一般被排除，但模型风险敞口大的也可相关
- **取代**: SR 11-7 "Guidance on Model Risk Management"（2011-04-04）与 SR 21-8 "Interagency Statement on Model Risk Management for Bank Systems Supporting BSA/AML Compliance"（2021-04-09）

### 关键：GenAI / Agentic AI 明确不在范围内（原文脚注 3）

> "Generative AI and agentic AI models are novel and rapidly evolving. As such, they are not within the scope of this guidance. Nonetheless, a banking organization's risk management and governance practices should guide the determination of appropriate governance and controls for any tools, processes, or systems not covered in this document. However, the principles described in this guidance apply to traditional statistical and quantitative models and non-generative, non-agentic AI models."

**PPT 的表述是"据 OCC 说明与公开解读"——实际这是美联储指引自身的脚注，是一手原文。引用时按此表述。**

### 关键：非强制标准

> "This guidance does not set forth enforceable standards or prescriptive requirements; accordingly, non-compliance with this guidance will not result in supervisory criticism against a banking organization."

### 关键：model 的定义边界

> "the term 'model' refers to a complex quantitative method, system, or approach that applies statistical, economic, or financial theories to process input data into quantitative estimates. The term 'model' in this guidance excludes simple arithmetic calculations…"

**对钱包的意义**：SR 26-2 对供应商是**方法论借鉴而非合规义务**（我们不是美国银行）。但它给出两条可用的设计原则：(1) 按"模型风险画像 + 机构规模复杂度"裁剪，而非一刀切；(2) GenAI/Agent 明确留白 → 需自建平行治理，正可以引用它说明"Agent 治理没有现成监管答案，只能自己做"。

---

## 3. EU AI Act Annex III 与推迟日期

- **URL（Annex III 全文）**: https://artificialintelligenceact.eu/annex/3/
- **URL（实施时间线）**: https://artificialintelligenceact.eu/implementation-timeline/

### Annex III 5(b) 原文（高风险）

> "AI systems intended to be used to evaluate the creditworthiness of natural persons or establish their credit score, **with the exception of AI systems used for the purpose of detecting financial fraud**"

**注意这个例外**：反欺诈用途的 AI 不在此高风险条目内。这对钱包有直接意义——反欺诈模型与信用评分模型在 EU AI Act 下的义务不同（但对非洲/中亚/南美局点，EU AI Act 本身不适用，属于方法论参照）。

### 推迟日期已核实（Article 113(c)）

| 日期 | 内容 |
|---|---|
| **2027-12-02** | Chapter III Sections 1,2,3（除 Art. 6(5)）开始适用于 **Article 6(2) + Annex III** 分类的高风险系统 |
| **2028-08-02** | Chapter III Sections 1,2,3（除 Art. 6(5)）开始适用于 **Article 6(1) + Annex I** 分类的高风险系统 |

相关：2027-09-02 委员会须发布上市后监测计划指南（Art. 72(3)）；2028-01-28 Annex I 协调立法下的公告机构须申请指定（Art. 43(3)）。

---

## 4. 环境约束（取证必读）

**WebSearch / WebFetch 在本机被环境级屏蔽。所有通用搜索引擎不可用**（Bing / cn.bing / DuckDuckGo / Google / Brave / Startpage / Ecosia / Mojeek / Marginalia / 搜狗 / 百度 / 360 均返回反爬页、空 body 或把查询降级成词典查询）。

**可用**：直接 curl 抓原站，工具 `claude/fetch.py`（page / pdf / links / status），调用前 `export PYTHONIOENCODING=utf-8`。**没有搜索**——靠已知 URL 模式与站点索引导航。

**实测可达**：federalreserve.gov、safaricom.co.ke、dora.dev、artificialintelligenceact.eu、nist.gov、pcisecuritystandards.org、gsma.com、bis.org、chainguard.dev、argo-cd.readthedocs.io、kyverno.io、opentelemetry.io、sigstore.dev、claude.dev/blog、github.com（部分页面）、docs.sigstore.dev、digital-strategy.ec.europa.eu、argocd-agent.readthedocs.io、docs.flagger.app、falco.org、cyclonedx.org。

**实测不可达**：arxiv.org（000）、dl.acm.org（403）、eur-lex.europa.eu（202 空 body，需 JS）、occ.gov（000）、wikipedia（000）、OWASP genai（403）、kenyalaw.org 旧站（403）、new.kenyalaw.org 法条页（202 空 body，需 JS）、odpc.go.ke 子页（Radware 验证码）、csrc.nist.gov（000）、centralbank.go.ke 的 /wp-content/uploads/ 猜测路径（404，根站 307 可达）。

**肯尼亚法条取不到原文的替代渠道**（待尝试）：AfricaLII（403）、ILO NATLEX（404）、ICNL（404）均已失败。建议尝试 CBK 官网从首页导航、肯尼亚政府 Gazette 镜像、World Bank / IMF 的监管数据库。

---

## 5. Safaricom M-Pesa 规模数据（Lead 已逐项核实）

- **URL（FY26 业绩册，46 页 PDF，6MB）**: https://www.safaricom.co.ke/images/Downloads/FY26-Earnings-Booklet-2026-7th-May-2026.pdf
- **URL（FY2025 年报，1.9MB）**: https://www.safaricom.co.ke/annualreport_2025/wp-content/uploads/2025/08/safaricom-financial-statements.pdf

### FY2026（截至 2026-03-31）原文

> "M-PESA delivered another strong performance, with revenue growing by 13.4% YoY to **KShs 182.7Bn**, driven by growth in both customer numbers and usage. The number of one-month active customers grew by 14.5% YoY to **40.99Mn**. Transactional momentum remained robust, reflected by value growth of 8.9% to **KShs 41.68Trn** and volume growth of 25.1% to **46.41Bn**, while chargeable transactions recorded even stronger expansion, with values up 17.0% and volumes increasing by 27.6%... Chargeable transactions per active one-month customer rose by 11.5% YoY to **42.27**."

| 指标 | FY2026 | 同比 |
|---|---|---|
| M-PESA 收入 | KShs 182.7Bn | +13.4% |
| 月活客户（one-month active） | 40.99Mn | +14.5% |
| 交易额 | KShs 41.68Trn | +8.9% |
| 交易量 | 46.41Bn 笔 | +25.1% |
| 可计费交易额 | — | +17.0% |
| 可计费交易量 | — | +27.6% |
| 每活跃客户可计费交易 | 42.27 笔 | +11.5% |
| 集团净利润 | KShs 119.10Bn | +24.7% |

### 对质量围栏的推论（【归纳】，可引用）

- 46.41Bn 笔/年 ≈ **1,472 笔/秒**（按 365 天折算）。这是"高频、小额、海量"账本。
- 交易量增速（+25.1%）远高于交易额增速（+8.9%）→ **单笔金额在下降、小额交易在增多**。小额高频下，舍入残差、幂等去重、对账差异的相对影响被放大：1 bp 的对账差异率在 41.68Trn 上是 KShs 41.68 亿。
- 每活跃客户每年 42.27 笔可计费交易 → 幂等键设计与重试窗口必须按"同一客户高频重复提交"来设计，而不是按低频假设。
- **规模本身是论据**：任何"这个错误概率很小可以接受"的论证，在 46.41Bn 量级上都会变成确定性发生。

### 待核实（A4 声称但我未逐项验证）
- FY2025 数据（37.15 亿笔、38.29 万亿 KSh、3,582 万月活、298,890 个代理）—— 需从 FY2025 年报核对。
- MPHCL 信托账户结构、Fuliza 透支、实时制裁筛查等说法 —— 需从年报正文核对具体表述。
