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

---

## 6. Anthropic 代码评审体系（Lead 核实 + A2 补充，裁决完成）

- **URL**: https://claude.dev/blog/solving-code-review-at-anthropic/
- **标题**: "How the Claude Code team does code review"
- **作者**: Addy Osmani, Morgan Westlee Lunt, Qing Wang ｜ **发布 2026-10-15** ｜ 14 min
- **入口**: https://claude.com/product/code-review 的 "Read how we review code" 链接
- **注意**: 该文**不在** anthropic.com/engineering 的 30 篇列表里，只翻 engineering 首页会漏掉
- **证据等级**: 【自报】厂商官方工程博客，未经独立审计；数字为前后对比，非 RCT

### 分歧裁决

A2 报"已核实"，A7 报"仅见 PPT 转述"。**裁决：A2 正确。** A7 引的"93% 权限提示被批准"来自另一篇（claude-code-auto-mode，2026-03-25），那是 Claude Code 权限提示接受率，与代码评审审批档位是两套机制，不冲突。A2 抓取 22,907 字符，Lead 首次提取 20,098 字符因此漏了 "90 percent" 一句——**已更正，"约 90%" 属实**。

### 原文逐条（可直接引用）

| 机制 | 原文 |
|---|---|
| 约 90% 代码由 Claude 写 | "We've said before that Claude writes about **90 percent** of Claude Code's own code." |
| 六层检查 | 图 B "Six layers of checks, with rollback under them"（正文编号 1–7，第 1 步是 PR 前自验，故"六层"是图 B 口径） |
| 0/1/2 人审批 | "A classifier sets the tier: no person, one, or two. Some paths always need a person." / Low "None required once automated review and security checks are green"；Medium "One person"；High "Two people"；"**The change sets the tier, not the author.**" |
| **Agent 批准不算人** | "**An agent's approval never counts as a person's, either.** Automated review can clear a low-risk change, but it can't fill a slot that calls for a human. Whoever prompted the change is on the hook for it." |
| **指挥 agent 的人算评审人** | "On an agent-written PR, **the person directing the agent counts as one of the required reviewers**, the same as if they'd typed the code themselves." |
| 批准绑定 commit | "An approval covers one specific commit. If new commits land that the system can't vouch for, like an agent's push or a merge someone resolved by hand, **the approval has to be given again**." |
| **作者信任名单** | "**Only trusted authors get the lighter paths**, mostly the team that owns it. Everyone else needs a second person to approve."（另：sensitive 路径与任何 CI workflow 文件总是需要人） |
| 事故转每日 eval | "Any incidents are now an eval. The team collected past PRs that caused incidents, with their fix-forwards and reverts, and had engineers who know that code confirm each bug and where it lived. **The reviewer runs against that set daily.**" |
| 安全评审可阻断 | "A PR can't merge while any finding from the bug review or the security review is still open." |
| PR 模板要求回滚路径 | "The PR template asks how the change was tested and **how to undo it**. Claude can fill that in, but **the person who asked for the change signs off on it**." |
| 目标与护栏 | "merge with at most one human in the loop, who can be the author, **with no increase in reverts or incidents**" / "Revert and incident rates are the guardrail: if they rise, we haven't saved human time, we've only moved it." |
| 规模 | "In Anthropic's monorepo, changes landing per day went from about 2,500 in May to **more than 30,000 in September**"（**是 monorepo，不是 Claude Code 仓库**） |
| 效果 | "From June to September, merged pull requests to Claude Code's codebase more than doubled while the share that had to be reverted fell by **more than 40 percent**" |
| 覆盖率提升 | "When we launched the research preview, the share of internal PRs getting substantive review comments went from **16% to 54%**." |
| 多 agent 交叉验证 | "**Findings get verified by other agents before humans review them.** Several agents look for the root cause." |
| **无熔断器（自陈）** | "**We don't yet have circuit breakers that tighten approval when those numbers move; engineers here want them before more code moves to zero-human merges.**" |

### 对钱包的三条硬结论

1. **"Agent 批准不算人" + "批准绑定 commit" + "指挥 agent 的人算评审人"可直接采纳为硬规则。** 第三条对钱包尤其重要——不能靠"是 AI 写的"免责；资金路径上指挥 Agent 的人必须作为具名责任人签字。
2. **审批档位不只看变更风险，还看作者信任名单 + 敏感路径 + CI workflow 文件。** A7 的 R0–R6 矩阵只按变更定级，缺"作者信任"维度，需补。
3. **熔断器必须由我方自建。** Anthropic 自陈目前没有"指标恶化自动收紧审批"的熔断器，且工程师希望有。因此 A7 设计的"降级由事件总线→策略引擎自动写签名配置、不可否决、冻结晋升 6 个月"**超越了 Anthropic 现行做法**，不能说成"借鉴 Anthropic"，而应说明这是针对钱包资金风险的自建机制。

### 采纳时的口径限制（重要）
"agent 不算人 / 批准绑定 commit"是 **Claude Code 团队内部流程**，不是产品默认。产品 Claude Approvals 文档明确允许配置 bot 批准计入 GitHub 分支规则（除非加 unconditional `claude:` comments 规则）。**因此作为设计原则采纳时，必须写"政策文件 + 分支保护双强制"，不能写成"产品默认行为"**。

---

## 7. 环境约束的重大更正（2026-12-28 晚）

**此前"arXiv 不可达"是 Lead 的判断错误。** 本机处于 TLS 拦截代理后，curl 证书校验失败（exit 60），看似不可达但实际可达。`fetch.py` 已加入 `-k`，复测：

| URL | 结果 |
|---|---|
| https://arxiv.org/abs/2605.30208 | **200 / 47,982B** |
| https://export.arxiv.org/api/query?id_list=2605.30208 | **200 / 4,994B**（元数据+摘要 API） |
| https://arxiv.org/pdf/2605.30208 | **200 / 408,847B**（**PDF 全文**） |
| https://raw.githubusercontent.com/... | **200 / 6,034B**（GitHub raw 可达，可抓 LICENSE 原文） |

**论文原文核实现已完全可行**；GitHub raw 可达意味着许可证核查可抓 LICENSE 原文。
**OpenAlex / Semantic Scholar API 可用**（A1 用双源核实了字节 TestGPT-Server 摘要，因该文不在 arXiv 且 ACM 全文 403）。

### Meta RADAR 原文核实（arXiv:2605.30208，2026-05-28）

> "RADAR has reviewed 535K+ diffs and landed 331K+. Relaxing the Diff Risk Score threshold from the 25th to the 50th percentile increased the approve rate to 60.31%. **The revert rate for RADAR-reviewed diffs is 1/3 that of non-RADAR diffs, and the Production Incident rate is 1/50 that of non-RADAR diffs.** RADAR reduces median time to close by over 330% and median diff review wall time by 35%."
> 研究设计："**observational before-after comparisons** for policy changes, and **difference-in-differences analysis** of efficiency outcomes."

**引用口径三处修正**：① "1/3、1/50"是**相对非 RADAR 的比率**（"1/3 that of"），非绝对值，PPT 表述易误读；② **"快 4.3 倍"论文中不存在**，原文是 "over 330%"，4.3=1+3.3 是换算；③ **观察性研究，非随机实验**，不得写成因果。

### 仍确认不可达
occ.gov（超时）、wikipedia（超时）、dl.acm.org（403）、eur-lex.europa.eu（202 空 body，需 JS）、genai.owasp.org（403）、kenyalaw 法条页（202 空 body，需 JS）、odpc.go.ke 子页（Radware 验证码）。

### PDF 排版注意
GSMA 认证原则 PDF 中条款 **1.2.2 排版显示为 "1.22"**（缺小数点），系排版瑕疵，引用时按 1.2.2。

---

## 8. GSMA 认证名单（Lead 核实，2026-12-28 抓取）

- **URL**: https://gsmamobilemoneycertification.com/certified-mmps/
- **状态**: 200 / 153,138B，已抓取核实

### 与本项目直接相关的两条

| 主体 | 国家 | 证书编号 | 签发 | 到期 |
|---|---|---|---|---|
| **Safaricom M-Pesa** | Kenya | **MMC10020240806001** | Aug 6, 2024 | Aug 5, 2027 |
| **MobileMoney Fintech LTD** | Ghana | **MMC20260520001** | Jun 4, 2026 | — |

**重要**：名单中有 **MobileMoney Fintech LTD Ghana**，2026-06-04 刚签发。这与委托方自述的 MobileMoney Fintech 身份吻合——**说明我方（或我方关联实体）已在 GSMA 认证体系内**。这意味着 GSMA Mobile Money Certification Principles 不只是"行业参考标准"，而是**直接适用于我方的认证要求**。引用时应从"行业最佳实践"升级为"我方认证义务"。

### 名单观察
- 证书有效期普遍 **3 年**（如 Safaricom 2024-08-06 → 2027-08-05；Vodafone M-Pesa Mozambique 2026-09-22 → 2029-09-22）。
- 名单分 **Active Certificates** 与 **Expired Certificates** 两栏，存在大量过期证书 → **认证是周期性复评，不是一次性项目**。
- 其他在榜主体（可作对标）：MTN Mobile Money Uganda（2026-11-02 签发）、Vodafone M-Pesa Mozambique、Mixx By Yas Tanzania、Hormuud Telecom Somalia、Telesom Somalia。

---

## 9. M-Pesa 故障史（Lead 已核验 A3 整理，2026-12-28）

A3 线整理了 2009–2025 完整故障史（来源已抽验可达）。**对围栏设计最有价值的三条**：

| 事故 | 根因 | 本可拦截的围栏 |
|---|---|---|
| **2024-02 重复入账 Sh392,000 且冲正失败** | 银行操作员重复提交；收款方余额已被转走，冲正条件不满足 | **需求/设计**：幂等键、冲正/召回规则、收款方余额校验、maker-checker。**这是 INV-03 幂等失效的真实后果：资金无法追回，进入刑事/民事程序** |
| **2009-08 未完成交易**（代理已收款但用户钱包未入账、余额显示为零） | 事务未原子完成 | **开发/测试/运行**：幂等键、状态机、outbox/重试、日终对账、异常队列 |
| **2018-12 数据库退化**（约 4.5–6 小时，监管调查） | 数据库退化；容量/高可用不足 | **运行/测试**：DB 故障注入与主备切换演练、SLO/错误预算、容量与连接池压测 |
| **2017-04 两个流量出口接连失效**（约 6 小时，2,770 万用户） | 冗余单元接连失效；故障域未隔离 | **设计/运行**：N-1 冗余设计评审、故障域隔离、切换演练 |

**A3 归纳的九条根因模式**中最关键的三条：① 迁移/升级是高风险变更不是普通发布（三次大升级都伴随计划停机）；② "受理成功 ≠ 记账成功"（半完成交易是常态）；③ **没有外部视角的 QoS 指标，内部 SLO 会自我感觉良好**（CA 记录的端到端 QoS 从 95.68% 降到 87.60%）。

### A3 的一处算术错误（Lead 已发现，引用时注意）
A3 第 51 行写"1 bp 的对账差异在 41.68Trn 上即 KShs 4.168 亿"——**算错了 10 倍**。
正确：41.68×10¹² × 10⁻⁴ = 4.168×10⁹ = **KShs 41.68 亿**。引用时用 41.68 亿。

---

## 10. A3 的"事故 → 围栏"映射表是本轮最有价值的产出之一

A3 第 4 节把 10 起公开事故逐条映射到"阶段 / 门禁类型 / 所需证据"，可直接作为围栏设计的实证依据。**建议最终报告完整保留该表**，它把抽象的门禁清单变成了有事故支撑的设计要求。

---

## 11. 开源许可证红线（Lead 抓 LICENSE 原文核实，2026-12-28）

A8 线报出若干许可证红线，Lead 逐条抓原文核实。**以下对 ToB 分发到 10–30 局点（含离线）构成硬约束。**

### 已核实成立的

| 项目 | 许可证 | 原文/依据 | ToB 分发风险 |
|---|---|---|---|
| **Semgrep 社区规则** | **Semgrep Rules License v1.0**（独立许可，非开源） | 官方条款原文：**"You may use the rules only for your own internal business purposes. This license does not allow you to distribute the rules, or to make them available to others as a service."** 来源 https://semgrep.dev/legal/rules-license ；规则仓库 LICENSE 文件仅 92 字节，指向该条款 | **硬阻断**。引擎是 LGPL-2.1 可分发，但**规则不得分发**。把社区规则打进信任包发给局点 = 直接违约 |
| **Grafana** | **AGPL-3.0** | LICENSE 原文首行 "GNU AFFERO GENERAL PUBLIC LICENSE Version 3" | **高风险**。AGPL 传染性对 SaaS 与分发均适用；随信任包分发需法务评估 |
| **OpenBao**（Vault 替代） | **MPL-2.0** | LICENSE 原文 "Mozilla Public License, version 2.0"，版权 "Copyright (c) 2015 HashiCorp, Inc." | **安全**。MPL-2.0 文件级 copyleft，可与专有代码同分发 |
| HashiCorp Vault | BUSL-1.1（非 OSI） | A8 报出；Lead 未取到 LICENSE.md（404） | **需法务评估**。BUSL 非开源，嵌入式 ToB 交付受限 → **A8 建议改用 OpenBao 是正确的** |

### A8 报出但 Lead 未逐项核实（引用时标【待核实】）
- Teleport（AGPL-3.0）、Arize Phoenix（ELv2）、Testkube（TCL+MIT）、CodeQL CLI（GitHub 专有条款，按用户/CI 自动化受限）
- Elkeid 根目录许可证（仅组件级 Apache-2.0）、Llama Guard 模型许可

### 离线场景的最大坑（A8 的核心判断，Lead 采纳）
**工具本身多能离线运行，真正风险是漏洞库/规则库/模型/评测集的新鲜度与一致性。**
建议：**中心生成带哈希+签名的"围栏包"**（策略、规则、Trivy OCI DB 快照、SBOM、证据清单），**局点只验证与执行，不做联网更新**；LLM 评测需连同本地模型一起打包。

这条与 A6 的"信任包"设计完全一致——**信任包不只是镜像，还必须包含规则库、漏洞库快照、评测集，且都要签名**。缺任何一项，局点门禁只能降级为人工检查。

### A8 核实后确认已失效/不存在的候选（避免选型踩坑）
- **Keptn** —— CNCF 2025-09-03 已归档
- **Kayenta** —— 已归档
- **Spring Cloud Contract** —— 迁至 spring-attic（归档）
- **Takin**（字节全链路压测）—— 未找到公开仓库
- **Testkube** —— 不是 CNCF 项目（cncf.io 404）
- **PyRIT** —— 已从 Azure/PyRIT 迁到 microsoft/PyRIT
- **PITest** —— 仓库实为 `hcoles/pitest`（不是 pitest/pitest）
- **OWASP LLM Top 10** —— 已迁至 GenAI-Security-Project，2026 版于 2026-08-04 发布（CC BY-SA 4.0）

---

## 12. 【用户确认 2026-12-28】GSMA 认证是我方义务，不是行业参考

**用户原话**："mobileMoney Fintech 是我这边的项目"。

GSMA 认证名单（https://gsmamobilemoneycertification.com/certified-mmps/ ，Lead 2026-12-28 抓取核实）中有：

> **MobileMoney Fintech LTD** ｜ Ghana ｜ 证书 **MMC20260520001** ｜ 签发 **Jun 4, 2026**

### 这一确认带来的三条硬性变化

**1. GSMA Mobile Money Certification Principles 从"行业最佳实践"升级为"我方认证义务"。**
8 条原则不再是"可以参考"，而是认证维持的依据。原则 1（Safeguarding of Funds）、2（AML/CFT/Fraud）、3（People Management）、4（Quality of Operations）、5（Security of Systems）应直接作为门禁判据来源，而不是"借鉴"。

**2. 认证是周期性复评，不是一次性项目。**
名单分 Active / Expired 两栏，存在大量过期证书；有效期普遍 3 年（如 Safaricom 2024-08-06 → 2027-08-05）。这意味着：
- 门禁与证据必须**持续可导出**，不能只在认证前突击准备
- 认证复评的证据要求应反向驱动证据账本的设计（一次采集、多次复用）
- 8 条原则中的 4.4（事件与问题管理）、4.5（变更与配置管理）、4.7（业务连续性）、5.3.6（审计轨迹）、5.3.7（定期测试安全系统）直接对应七阶段中的测试/发布/运行/复盘

**3. 认证按实体/国别分别持有 —— 当前证书覆盖 Ghana。**
A3 线已核实：MTN Uganda、MTN Côte d'Ivoire、Vodacom Mozambique、Mixx by Yas Tanzania 等**各自持有独立证书**。因此：
- 我方 Ghana 证书**不自动覆盖**肯尼亚、中亚、南美等其他局点
- 若客户要求我方在某个局点具备 GSMA 认证，需评估是否要按实体申请
- **这一条需商务/法务确认**：M-Pesa 局点（肯尼亚）是否要求供应商持证，或仅要求持牌运营商持证（Safaricom 自己持 MMC10020240806001）

### 对报告定位的影响

最终报告在讲"资金安全不变量"与"门禁判据"时，应把 GSMA 条款号作为**依据**而非"参考"：

| GSMA 条款 | 直接构成的义务 |
|---|---|
| 1.1.1 托管账户资金 = 流通中移动货币负债总额 | INV-02 托管覆盖 |
| 1.1.2 用户资金 ring-fenced，破产隔离 | INV-02 |
| 1.2.1 可行时仅授权实时借贷记的交易 | INV-01 分录平衡 + "受理成功≠记账成功" |
| 1.2.2 定期与金融生态伙伴对账结算 | INV-07 对账闭合 |
| 2.5.2 基于 KYC 强度的交易与余额限额 | INV-05 限额前置 |
| 2.5.3 阻断账户交易的能力 | INV-05 |
| 2.5.4 制裁名单筛查 | INV-05 |
| 3.3.2 供应商对代理（及次级代理）行为担责 | 组织责任边界 |
| 4.4 / 4.5 / 4.7 事件管理 / 变更配置 / 业务连续性 | 七阶段的运行与复盘段 |
| 5.3.6 交易与用户活动留审计轨迹 | INV-11 审计不可篡改 |
| 5.3.7 定期测试安全系统与流程 | 测试与复盘段门禁 |

---

## 13. GSMA 条款号全量核实（Lead 2026-12-28，为整合报告门禁引用兜底）

draft-05 的七阶段门禁表大量引用 GSMA 条款号作为判据依据（GSMA 是我方认证义务，条款号即依据）。Lead 重新抓取官方 PDF（16 页）逐条核对，**以下条款号全部真实存在且内容与引用意图一致**：

| 条款 | 原文 | 报告中的引用位置 |
|---|---|---|
| **1.1.1** | "funds equal to the total value of outstanding mobile money liabilities are held in one or more custodial accounts" | INV-02 托管覆盖 |
| **1.1.2** | 用户资金 ring-fenced，防破产时被债权人追索 | INV-02 |
| **1.2.1** | "only authorise customer transactions in which the debiting and crediting of mobile money accounts is processed in real time" | INV-01、G-TST-02、G-OPS-01 |
| **1.2.2** | "regularly reconcile transactions and settle balances with financial ecosystem partners" | INV-07、G-TST-03、G-OPS-02 |
| **2.5.2** | "place appropriate risk-based transaction and balance limits on accounts, depending upon the strength of customer identification and verification" | INV-05、INV-18 |
| **2.5.3** | "have the ability to block account transactions under certain circumstances" | INV-05 |
| **2.5.4** | "screen accounts using domestic and international money laundering, terrorist financing, and sanctions watch lists" | INV-05 |
| **2.7** | "develop risk-based policies and measures for fraud detection and prevention" | INV-05 |
| **3.3.2** | "assume responsibility for actions taken on their behalf by their agents (and any sub-agents)" | 组织责任边界、INV-14 |
| **4.4** | "set up an incident management process to restore the service within agreed service levels and **to investigate root causes of problems**" | 复盘段 G-PST-01 |
| **4.5** | "develop processes to ensure that systems and applications remain robust and secure **following system and configuration changes**" | 变更管理、G-DEV-01/03/04、G-REL-01/02/05 |
| **4.7** | "develop effective business continuity and contingency plans" | G-TST-04、G-REL-06 |
| **5.2.1** | "ensure that data is protected by cryptography and network security controls" | INV-12 |
| **5.2.2** | "ensure that systems and applications are designed and developed securely and are **thoroughly tested**" | G-REL-03 迁移测试 |
| **5.3.2** | "properly identify and authenticate system users" | INV-14、G-DEV-05 |
| **5.3.3** | "limit access to customer data on a 'need to know' basis" | INV-12、INV-13 |
| **5.3.6** | "develop processes to ensure that all transactions and user activities are **logged with appropriate audit trails**" | INV-11、G-OPS-05 |
| **5.3.7** | "**regularly test** security systems and processes" | G-TST-06、G-PST-02 |
| **6.1** | 费用与汇率透明相关 | INV-06 精度与披露 |
| **7.1.3** | "develop specific policies for handling **reversals**" | INV-04 冲正可追溯 |
| **8.4** | 个人数据保护相关 | INV-13 |

**结论**：draft-05 门禁表中的 GSMA 引用全部成立，可直接进入整合报告。**注意 PDF 排版瑕疵：1.2.2 在 PDF 中显示为 "1.22"，引用时按 1.2.2。**

### draft-05 的门禁编号体系（整合时保留）
**七阶段共 38 条门禁**（Lead 2026-12-28 逐条 grep 核实；撰稿人自报 30 条、Lead 早先记 34 条，均有误，以 38 为准）。
编号规则：`G-{REQ|DES|DEV|TST|REL|OPS|PST}-{序号}`

| 阶段 | 编号范围 | 条数 |
|---|---|---|
| 需求 | G-REQ-01~05 | 5 |
| 设计 | G-DES-01~05 | 5 |
| 开发 | G-DEV-01~05 | 5 |
| 测试 | G-TST-01~06 | 6 |
| 发布 | G-REL-01~06 | 6 |
| 运行 | G-OPS-01~06 | 6 |
| 复盘 | G-PST-01~05 | 5 |
| **合计** | | **38** |

每条门禁均标注：保护的 INV 编号、GSMA/肯尼亚条款依据、关键证据、人工介入点、例外规则。**例外规则统一遵循"资金路径无例外"**。
