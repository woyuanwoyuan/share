## 5. 参考架构：七阶段控制回路 × 三条贯穿线（钱包版）

> 本章是全报告的落地产出。证据标注同全局口径；`[G1]` 等为来源编号，见本章末"本章来源"。不变量总表见第 2 章与附录 B；监管依据见第 4 章；自治分级见第 6 章；下一层交付围栏见第 7 章。

### 5.1 架构总图

```text
┌─────────────────────── 七阶段控制回路（每个状态转换都是控制点） ───────────────────────┐
│  需求 ──► 设计 ──► 开发 ──► 测试 ──► 发布 ──► 运行 ──► 复盘 ──┐                        │
│    ▲                                                          │                        │
│    └──────────── 反馈飞轮：事故/回退/对账差异 → 断言/规则/eval ◄┘                      │
└────────────────────────────────────────────────────────────────────────────────────────┘
   ║ 贯穿线 1 证据链：需求 ID → Spec → PR → 测试 → 发布证据包 → 运行记录 → 复盘产出
   ║ 贯穿线 2 人在环治理：具名 owner · 0/1/2 人批准 · Agent 批准不计人 · 例外有到期
   ║ 贯穿线 3 反馈飞轮：P0/P1 → 回归用例/eval → 门禁复跑 → 季度反证演练（§5.6）
┌────────────────────────── 能力层（确定性执行，局点本地可用） ──────────────────────────┐
│ 门禁引擎 │ 独立验证 │ 证据账本 │ 策略即代码 │ 供应链与签名 │ 不变量断言 │ 评测与红队   │
└────────────────────────────────────────────────────────────────────────────────────────┘
┌─────────────────── 资金安全不变量层（INV-01~18，6 条必选不可裁剪） ────────────────────┐
│ INV-01 分录平衡 │ INV-02 托管覆盖 │ INV-03 幂等 │ INV-04 状态单向 │ INV-05 限额前置    │
│ INV-12 密钥不入 AI 上下文 │ 其余 12 条按阶段调用 │ 一份断言库，测试/发布/运行共用      │
└────────────────────────────────────────────────────────────────────────────────────────┘
┌────────────────────────── 质量数据底座（一次采集，多次复用） ──────────────────────────┐
│ 指标 │ 用例/断言库 │ 缺陷 │ 评测集 │ 血缘 │ 审计/证据链 │ 局点版本矩阵 │ 分钟级读模型  │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

**读图方式**：

1. **自下而上**：底座提供事实与证据；不变量层是任何阶段、任何局点都不得突破的红线；能力层是确定性执行器；顶部七阶段是控制点。**上层不能绕过下层**：判据只能引用不变量，证据只能来自能力层。
2. **自左向右是主回路，自右向左是回流**：复盘把事故、回退、对账差异转成断言、规则、eval 与门禁更新。**三条贯穿线**分别回答"凭什么说通过""谁承担责任""这次事故让体系强了哪一点"；**通过判定式**：判据+证据+具名批准同时成立，缺一不过门（对应门禁三要素：可执行判据、具名 owner、例外到期）。

### 5.2 三层基线

三层基线回答"什么绝不能变、什么随版本走、什么按局点配"。**核心规则：局点可加严不可放宽**（第 2 章不变量、第 4 章 jurisdiction profile 同源）。

| 层 | 内容 | 变更权 | 跨局点 | 参数化 | 失守后果 |
|---|---|---|---|---|---|
| **① 不变量层** | INV-01~18；6 条必选：INV-01 分录平衡、INV-02 托管覆盖、INV-03 幂等、INV-04 状态唯一单向、INV-05 限额风控前置、INV-12 密钥不进 AI 上下文 | 质量委员会批准：RFC + owner + 风险/合规签核 + 测试/迁移/回滚方案 + 局点通知 | 跨局点不变 | **不可参数化**（核心语义不可关） | 资不抵债、重复扣款、账本不可信；属资金安全事件而非普通缺陷 |
| **② 产品门禁基线层** | 门禁目录、阈值 floor/ceiling、策略包、断言库、评测集、信任包、默认配置、留存/加密/时钟边界、SLO 模板、证据 schema | 供应商产品线 + 质量委员会；随版本签名交付 | 同一版本基线一致 | 只能按"方向"收紧；不得放宽 | 局点各自为政、口径漂移、"一个局点特例变全局绕过" |
| **③ 局点配置层** | jurisdiction profile：合规配置包（牌照/义务、驻留、跨境白名单、留存、事件时限、KYC/制裁、消费者披露）、同步窗口、限额参数、渠道矩阵（适配器、币种、语言、时区） | 局点 owner + 合规；配置变更即合规变更 | 按局点/法域独立版本化 | 在 floor/ceiling 内取值 | 合规违规、错费错限额、跨境/驻留违规 |

**"局点可加严不可放宽"如何强制**（不是口号，是六道机制）：

| 机制 | 做法 | 证据 |
|---|---|---|
| 1. 全局边界与有效值 | `policy/global.yaml` 定义 floor/ceiling（留存 `min`、时限 `max`、地域 `allowed`、控制 `required`，带 `direction`）；`effective=strictest(global,profile)`；配置哈希入证据包 | global.yaml、配置哈希 |
| 2. 双层校验与棘轮 | CI 用 JSON Schema+OPA/conftest；运行期用 Kyverno/OPA 拒绝弱于 floor 的配置；floor 只能提高，降低需监管影响评估+合规负责人+局点 owner 双签 | 策略测试、准入拒绝日志、变更单 |
| 3. 例外与漂移 | 例外须 owner/理由/到期日/补偿控制，到期失效并告警，禁止自动续期；比对期望 profile/运行配置/实际数据流，越界告警阻断 | 例外台账、漂移报告 |
| 4. 禁止代码分叉 | 代码不得 `if(country==...)`；用 adapter/flag/配置驱动；架构测试（如 ArchUnit）禁止国家分支；CI 跑 profile 矩阵契约测试 | 架构测试、矩阵报告 |
| 5. 变更即合规变更 | 配置变更走 GitOps PR，必填监管依据/影响局点/生效日；CODEOWNERS 含合规+安全+局点 owner；灰度单租户；审计 | PR、监管依据、灰度记录 |
| 6. 放宽审批链 | 局点策略=max(产品线基线, 本地监管要求)；放宽需供应商+运营商+质量委员会批准且不低于基线 | 审批单、差异清单 |

**注意**："加严"不能违反不变量（不能关闭幂等、跳过对账或扩大跨境；更严阈值可能误拒，须配监控与申诉）。**GSMA 认证义务**：MobileMoney Fintech LTD Ghana 持证（MMC20260520001，2026-06-04）【事实·Lead核实】[G2]，原则 1/2/4/5 构成判据来源；3 年复评、按实体/国别持有，Ghana 证书不覆盖肯尼亚等局点，证据须持续可导出。

### 5.3 七阶段门禁表（核心）

**统一约定**：

- **门禁三要素**：可执行判据 · 具名 owner · 例外到期；没有证据的门禁只是审批流程。
- **判据必须声明 INV**（INV-01~18）；写不出不变量的只能是**建议级**，不得阻断。阻断级判据同时追溯 GSMA 条款（我方认证义务）或肯尼亚监管条款；追溯不到的降为建议级。
- **三条铁律**：资金路径**永不自动放行**；DDL/DML 与账务配置**不允许 AI 自动执行**；**Agent 批准不计人类批准**（政策文件 + 分支保护双强制；Anthropic 的"agent 不算人"是内部流程、不是产品默认）【自报】[AN1]。
- **独立验证的两个落点**：**上下文**——执行与评估会话/模型/规则库/凭据隔离，评估只看 Spec 与产物；**位置**——资金类 Agent 约束放在 **Agent 之外的策略引擎**，不写在提示词。

**自治天花板（与第 6 章一致）**：R3/R4/R6 最高 **L3**；R5 写操作最高 **L2**（只读诊断可 L4）；L4/L5 只给 R0/R1。永久不放开：R3 直合、R4 直跑、R5 无人写、R6 无人发布。

#### 5.3.1 需求

| 关键活动 | 入口/出口准则 | 门禁判据（可执行） | 关键证据 | 人工介入点 | 例外规则 |
|---|---|---|---|---|---|
| 需求与 AC | 入：业务/合规目标、牌照与法域 profile；出：需求 ID、可测 AC、不变量清单、风险级 | **G-REQ-01** 每条 AC 至少含 1 个边界 + 1 个异常用例，且引用 `registry.yaml` 中存在的 INV-ID；缺任一项 CI 拒绝进入设计。[INV-01/INV-02/INV-03/INV-04/INV-05] 依据：GSMA 1.1.1/1.2.1/2.5.2 | 工单、AC、RTM | 需求负责人确认；高风险业务/合规签核 | 仅阈值/法域参数可例外；必选不可豁免；owner+到期≤90 天+补偿控制 |
| 风险分级与 Spec | 入：需求基线；出：R0–R6 风险级、Spec（目标/边界/非目标/AC/不变量/风险级）、AI 参与度 | **G-REQ-02** 触碰资金路径（账本/余额/费用/结算/对账/限额/幂等）的需求必须定级 R3+ 并声明 INV；定级由规则分类器给出，作者不得自报降级；R3+ 无 Spec 不进入开发。[INV-15] 依据：GSMA 4.5 | Spec、风险级、分类器输出 | Spec 人类批准；新目录/模型/工具前 3 次人工 Gate | 无（R3+ 不得降级）；错分由质量看护人升级 |
| 合规、牌照与限额风控 | 入：目标市场/风险偏好；出：义务台账、DPIA/TIA、披露、限额/阻断/筛查/KYC 分层 | **G-REQ-03** 每个功能必须映射牌照/义务（CBK 授权名录 [K8]），未映射或超出持牌范围不得发布；跨境字段未通过 DPIA/TIA 或不在目的地白名单，CI 阻断；披露文案版本化并审批。[INV-13/INV-14] 依据：NPS Act s.12/13 [K1]、NPS Regs reg 4/5 [K2]、DPA s.48/49/50 [K3]、Reg 40/41 [K4] **G-REQ-04** 限额/阻断/制裁筛查为强制需求，阈值可参数化、能力不可关闭；风控超时 fail-closed；退款/冲正不得绕过检查。[INV-05] 依据：GSMA 2.5.2/2.5.3/2.5.4/2.7、POCAMLA s.44/45/45A [K5]、NPS Regs reg 43 [K2] | 牌照/义务映射/DPIA、规则/阈值/筛查名单 | 合规签核；风险批阈值；局点 owner 确认 | 法域参数可配；义务不可删；阈值可调不可关；例外需合规/风险+到期 |
| 数据最小化与 AI 功能 | 入：数据分类；出：批准 schema、保留期、模型卡、分语言 golden set、申诉路径 | **G-REQ-05** 数据字段必须在批准 schema 内，PII 标注保留期与跨境目的地；AI 决策须有模型卡、分语言 golden set、人工复核与申诉；反欺诈按 EU AI Act Annex III 5(b) 例外记录理由，但人工复核不可关闭；高风险最终决定须人工。【事实】Annex III 5(b) 原文有"detecting financial fraud"例外 [E1]。[INV-13/INV-17] 依据：GSMA 8.4/5.3.3（A4 引）、DPA s.18/24/31 [K3] | 数据地图、DPIA、模型卡、golden set、申诉统计 | 合规/风险签核；模型/提示变更走 R6 | 若启用 AI，可配置阈值/部署区域；人工复核不可关闭 |

#### 5.3.2 设计

| 关键活动 | 入口/出口准则 | 门禁判据（可执行） | 关键证据 | 人工介入点 | 例外规则 |
|---|---|---|---|---|---|
| 账本、托管、状态机与幂等 | 入：需求基线；出：复式分录、信托模型、状态机、幂等键、outbox | **G-DES-01** 复式分录、余额=Σ分录；托管覆盖公式形式化并纳入 registry；TLA+/属性规格与反例；多币种隔离。[INV-01/INV-02] 依据：GSMA 1.1.1/1.1.2/1.1.3、NPS Regs reg 25(3) [K2] **G-DES-02** 状态机覆盖 INITIATED→AUTHORIZED→PENDING/PROCESSING→SUCCESS/FAILED/UNKNOWN→REVERSED/REFUNDED；UNKNOWN 非终态、终态吸收、不得回退；冲正新建平衡分录且 `r.amt ≤ orig − Σprior`；幂等键=租户/局点+操作+客户端请求 ID，同事务/outbox，同键不同载荷 409，TTL≥最大重试窗口。[INV-03/INV-04/INV-08] 依据：GSMA 1.2.1/7.1.3（A4 引） | 设计文档、ADR、形式化/模型检查、状态模型、幂等规范 | 架构评审；财务签认信托；账务评审冲正 | 无；币种/账户/TTL 可配置；语义不可关 |
| 限额/余额/授权与审计 | 入：风控/合规基线；出：前置检查、预占、授权、审计 schema、trace | **G-DES-03** 限额/风控/制裁在扣款前同一事务或串行化，pending 预占；`bal ≥ −overdraft_limit`（默认 0）；高风险操作 step-up/双人；审计 append-only + 哈希链 + actor + trace_id，留存≥floor（肯尼亚 7 年）。[INV-05/INV-11/INV-14/INV-18] 依据：GSMA 2.5.2/5.3.2/5.3.6、NPS Regs reg 25(2)(c)/reg 29(1)(a)(b) [K2]、POCAMLA s.46(4) [K5] | 权限矩阵、审计 schema、trace、留存策略 | 安全/合规签核；DPO 确认 PII | 透支开关仅在合同/授信显式启用；审计不可关 |
| 可靠性与多局点 | 入：SLO/容量目标；出：N-1、故障域、容量/连接池/队列预算、第三方熔断、RTO/RPO、驻留 | **G-DES-04** N-1 冗余与故障域隔离评审通过；容量/连接池/队列有预算；第三方依赖有熔断/降级/SLA；SLO/错误预算、RTO/RPO 预算可测；数据驻留 region 锁定，未批准跨境默认拒绝。[INV-08/INV-10/INV-13] 依据：GSMA 4.7、DPA s.48/49/50 [K3]；参照 2017-04 出口失效、2018-12 DB 退化事故【事实·Lead核实】 | 架构评审、容量模型、依赖图/SLA、灾备计划 | 架构委员会；SRE/安全签核 | 局点分级 SLO 可配置；故障域/不变量不可放宽 |
| AI/Agent 与威胁建模 | 入：AI 用例台账；出：威胁模型、Agent 权限模型、策略引擎位置、数据流 | **G-DES-05** Agent 默认只读、工具分级、写操作人工审批、爆炸半径、kill switch；**资金类 Agent 约束放在 Agent 之外的策略引擎**，不写在提示词；生产凭据不进 Agent 上下文；例外必须 approver≠requester + reason + expires_at；无匿名资金操作。[INV-12/INV-14/INV-16] 依据：GSMA 5.3.2（A4 引）/3.3.2、OWASP LLM01/LLM08 | 威胁模型、权限矩阵、策略测试、数据流图、架构测试 | 安全/架构签核；高风险 AI 走 AI 治理委员会 | 仅审批过的短时凭据代理；无匿名/永久例外 |

#### 5.3.3 开发

| 关键活动 | 入口/出口准则 | 门禁判据（可执行） | 关键证据 | 人工介入点 | 例外规则 |
|---|---|---|---|---|---|
| AI 编码、评审与沙箱 | 入：Spec/设计基线；出：可评审 PR、AI 参与度、人类批准、沙箱/预算 | **G-DEV-01** 资金路径目录 R3+ 禁 AI 直合；≥2 人批准（含非作者），批准绑定 commit SHA，新 commit 使旧批准失效；**Agent 批准不计人类批准**（政策文件+分支保护双强制）；指挥 Agent 的人算评审人；敏感路径/CI workflow 永远需人。[INV-15] 依据：GSMA 4.5、Anthropic 内部流程【自报】[AN1] **G-DEV-05** Agent 沙箱最小权限、默认只读、出口白名单、生产凭据不入沙箱、预算/熔断（3 连拒或 20 拒转人工）；新模型/提示/工具/目录前 3 次人工 Gate；AI 不得自证/自批。[INV-12/INV-16] 依据：OWASP LLM08、GSMA 5.3.2（A4 引） | PR、分支保护、审批/commit SHA、AI 参与度/trace；沙箱、出口日志、预算/Gate 记录 | 人类审批（SSO+MFA）；R3+ 两人；新目录前 3 次 | R0/R1 可 0–1 人自动合并+1%–5% 抽审；资金路径无例外；无生产写权限例外 |
| 资金类型/密钥/审计 | 入：代码与 schema；出：静态扫描、secret scan、DB 约束、审计链 | **G-DEV-02** 静态扫描禁止 float/double（money 必须整数 minor units + scale/round_mode）；secret scanning 阻断；密钥不得出现在代码/日志/trace/夹具/工单/AI 上下文；Agent 无 SecretStore 读权限；审计 schema append-only，DB 禁止 update/delete，哈希链字段齐全；DB 约束：幂等唯一、状态 guard、余额非负。[INV-06/INV-11/INV-12/INV-18] 依据：GSMA 5.2.1/5.3.3（A4 引）/5.3.6 | 扫描报告、secret scan、DB 约束、审计链校验 | 安全评审；DBA 审 schema | 无（密钥/审计不可豁免） |
| 变更可溯与回滚 | 入：PR 模板；出：INV/AC 声明、回滚方案、provenance、SBOM | **G-DEV-03** 每个资金 PR 必须声明 INV-ID 与 AC，缺失不合并；PR 模板必填"如何测试/如何撤销"，由提出变更的人签认；包含回滚路径与数据迁移方案；构建 provenance（签名提交、SBOM、SLSA Build≥L2、in-toto attestation）；AI 参与度标注（模型版本、Spec/提示 ID、trace）。[INV-15] 依据：GSMA 4.5、SLSA v1.2 [SB1] | PR、回滚方案、SBOM、provenance、签名提交 | 评审人签认测试/回滚；发布负责人 | 文档/测试目录可简化；资金路径不可省 |
| DDL/DML 与账务配置 | 入：迁移/数据修正单；出：migration、rollback、dry-run、锁/行数分析 | **G-DEV-04** DDL/DML、数据修正、账务配置变更**不允许 AI 自动执行**，只允许起草 + dry-run；必须附 migration lint、锁/行数分析、备份与回滚、校验 SQL；R4 由 DBA+owner 双人批准；禁止 AI 直推主干/直跑生产。[INV-09/INV-15] 依据：GSMA 4.5 | migration/rollback、dry-run、锁分析、双人审批 | DBA+owner 双人；数据修正双人 | 无自动执行例外；break-glass 双人限时留证 |

#### 5.3.4 测试

**规模约束**：M-Pesa FY2026 交易 46.41Bn 笔（≈1,472 笔/秒）、41.68Trn KSh；1 bp 对账差异 = **KShs 41.68 亿**【事实·Lead核实】[S1]。任何"概率很小"的论证在此量级都会变成确定性发生。

| 关键活动 | 入口/出口准则 | 门禁判据（可执行） | 关键证据 | 人工介入点 | 例外规则 |
|---|---|---|---|---|---|
| 属性、变异与幂等重放 | 入：可测构建；出：属性报告、变异得分、并发/重放证据 | **G-TST-01** 每条必选不变量至少一组属性测试（随机分录/舍入/乱序/并发）；变异得分按变更行：R3≥80%、R2≥70%、R1≥60%（建议阈值，按基线校准），低于阻断。[INV-01/INV-03/INV-04/INV-05/INV-06/INV-18] **G-TST-02** 同键并发 N 次、消息重投、回调重复/乱序/延迟；资金变动至多一次；同键不同载荷拒绝；重放返回首次结果；DB 唯一约束与状态幂等验证。[INV-03/INV-04] 依据：GSMA 1.2.1 | 属性报告、变异得分、并发/重放测试、幂等契约 | QE 批阈值；R3 变异/账务复核 | 阈值可校准；必选不变量测试/幂等重放不可豁免 |
| 契约、影子账、对账与混沌 | 入：契约/迁移基线；出：契约报告、逐笔比对、对账报告、混沌报告 | **G-TST-03** 账本/伙伴/通道/消息契约；mock schema；状态机/顺序/边界矩阵；新旧/迁移双跑按 tx_id 逐笔比对，差异=0 或入有主台账，超阈停止；日终试算/信托/伙伴对账/aging。[INV-01/INV-02/INV-04/INV-07/INV-09] 依据：GSMA 1.2.2/1.1.1 **G-TST-04** 杀服务、断网、丢回调、DB 主备切换、队列积压、时钟漂移；验证 UNKNOWN 不丢、有恢复动作、SLA 内终态、孤儿分录告警；DB 故障注入/切换演练。[INV-08] 依据：GSMA 1.2.1/4.7；参照 2009/2018 事故 | 契约报告、影子账差异、对账报告、混沌/切换记录 | QA+资金运营签认；SRE 评审 | 非资金路径可人工复核；资金差异不豁免；混沌无例外 |
| 反"假通过"与独立验证 | 入：测试产物；出：清单检查、评估报告 | **G-TST-05** 逐项检测（见下方清单）；flaky<1%；执行与评估隔离（独立上下文/模型/规则库/只读凭据，只看 Spec+产物）；评估报告签名；LLM-as-judge 不终裁资金结论。[INV-15] 依据：GSMA 5.3.7 | 清单结果、flaky 率、评估报告、规则版本、输入包哈希 | QE/安全复核；R3 人工对抗评审 | 仅非资金路径可降级；评估独立性不可省 |
| 安全与 AI 测试 | 入：威胁模型/评测集；出：渗透、红队、AI 评估 | **G-TST-06** 渗透/红队覆盖直接/间接注入、工具描述投毒、越权、数据外泄；AI 生成测试的断言由独立验证复核；安全系统与流程定期测试（GSMA 5.3.7）；高风险 AI 分语言 golden set/红队/公平性/漂移。[INV-15/INV-16/INV-17] 依据：GSMA 5.3.7、OWASP LLM01/LLM08、EU AI Act | 渗透/红队报告、golden set 结果、AI 评估报告 | 安全签核；高风险 AI 人工复核 | 无高危未关闭项；例外需 owner+到期 |

**反"假通过"清单**：空断言、mock 漂移、失败自动重试掩盖、连真服务、漏业务顺序/边界、返回值对但走降级分支、时区/币种/舍入/异步、幂等键碰撞、测试数据漂移。

#### 5.3.5 发布

| 关键活动 | 入口/出口准则 | 门禁判据（可执行） | 关键证据 | 人工介入点 | 例外规则 |
|---|---|---|---|---|---|
| 制品签名与 SBOM | 入：测试/合规就绪；出：签名制品、SBOM、provenance | **G-REL-01** 镜像/Chart/模型按 digest 固定并签名；SBOM（CycloneDX/SPDX）与 SLSA provenance 齐备；缺失/未批准 digest 准入拒绝；信任包含 TUF/Trusted Root、漏洞库快照、策略、预检工具、回滚包、评测集。[INV-10/INV-15] 依据：GSMA 4.5、SLSA v1.2 [SB1]、OMS [M1] | 签名、SBOM、provenance、bundle 清单 | 发布经理+安全双签；局点操作员确认 | 缺件即降级人工/阻断；资金路径不可缺 |
| 局点预检、回滚与同步窗口 | 入：信任包；出：签名预检报告、回滚演练、同步窗口配置 | **G-REL-02** 只读预检：K8s/CRD 版本、容量、DB schema/复制延迟、备份、时钟、证书、策略引擎、仓库可达、同步窗口；不兼容/备份失败停止；报告签名。[INV-10] 依据：GSMA 4.5/4.7 **G-REL-06** 上一版回滚包与字节级镜像可用；不可逆点预检标注并双人批准；发薪日/节假日/结算窗口禁自动同步，deny 覆盖 allow，手动同步双人 break-glass；回滚演练窗口内可执行。[INV-09/INV-10] 依据：GSMA 4.7、Argo CD Sync Windows [A1] | 预检报告、兼容矩阵、回滚包/演练、同步窗口 | 局点 owner 签预检；事故指挥/发布；双人 | 预检无例外（整改后重跑）；仅非资金路径失败开放，资金路径 fail-closed |
| 迁移对账三等式 | 入：迁移 dry-run；出：三等式对账报告 | **G-REL-03** 迁移前后逐币种 **Σ余额、Σ挂账、Σ在途** 相等；行数/校验和相等；逐笔差异=0 或全部进入有 owner 差异台账；否则不 go。[INV-09] 依据：GSMA 5.2.2（A4 引）、NPS Regs reg 29(1)(a) | 迁移快照、三等式报告、差异明细 | DBA+账务/资金运营签认 | 无（数据迁移硬门禁） |
| 金丝雀局点 | 入：预检/影子账通过；出：金丝雀报告、SLO、对账 | **G-REL-04** 金丝雀按业务不变量、逐笔对账、SLO/错误预算、投诉/工单；**低流量局点不做 p 值显著性**，用确定性断言（支付成功率、重复扣款率、借贷平衡、挂账/在途、对账差异笔数）替代；达标才推广。[INV-02/INV-07/INV-08] 依据：GSMA 1.2.1/1.2.2 | 金丝雀报告、对账、SLO、事件 | 发布 owner+局点 owner | 自动回滚；开事故；无"指标好看"豁免 |
| 监管批准与 profile | 入：变更单/义务台账；出：批准文件、profile 校验 | **G-REL-05** "需监管批准"的变更（新功能/新法域/跨境/费率/限额放宽/外包）**无批准文件或义务台账映射即自动拦截**；`effective=strictest(global, profile)`，弱于 floor/ceiling 的配置被拒；运行时配置哈希入证据包；禁止 `if (country == ...)`。[INV-10/INV-13/INV-14] 依据：NPS Act s.12/13 [K1]、NPS Regs reg 23 [K2]、DPA s.48/49/50 [K3]、GSMA 4.5 | 批准文件、义务台账、profile 校验、配置哈希 | 合规签核；局点 owner；法务按需 | 放宽需供应商+运营商+质量委员会批准且不低于基线；无到期例外不允许 |

#### 5.3.6 运行

| 关键活动 | 入口/出口准则 | 门禁判据（可执行） | 关键证据 | 人工介入点 | 例外规则 |
|---|---|---|---|---|---|
| 在线不变量校验 | 入：生产部署；出：在线断言、证据记录、告警 | **G-OPS-01** 写路径提交前同步断言（幂等/状态/限额/余额/分录）与业务写入同事务，失败即拒绝；读路径异步聚合断言（托管覆盖/在途/审计链），不一致告警；报警即开事故。[INV-01/INV-02/INV-03/INV-04/INV-05/INV-18] 依据：GSMA 1.2.1/1.1.1 | 在线断言、EvidenceRecord、告警 | on-call；资金运营 | 无（在线断言不可关） |
| T+0/T+1 对账与半完成交易 | 入：交易/伙伴数据、状态机/异常队列；出：对账报告、suspense、覆盖率、补单/冲正记录 | **G-OPS-02** T+0 聚合 + T+1 逐笔；差异进入有 owner/账龄的 suspense；超 SLA 升级并阻断后续发布；不得无审批核销；托管覆盖日终 Σ负债≤Σ托管资产，覆盖率<100% 触发 P0。[INV-02/INV-07] 依据：GSMA 1.2.2/1.1.1/1.1.2、NPS Regs reg 25(3) [K2] **G-OPS-03** 自动扫描 UNKNOWN/超时未终态/孤儿分录/挂起分录；age>T 必须终态或补偿；补单/冲正由系统建议、人工审批后执行；回调丢失/超时置失败后成功必须可恢复。[INV-04/INV-08] 依据：GSMA 1.2.1；参照 2009/2024 事故 [B1] | 对账报告、suspense aging、覆盖率、补单/冲正 | 资金运营/财务；核销双人；补单/冲正人工 | 不设"零差异"KPI；差异须在有主有账龄 suspense；自动只识别建议，写操作人工 |
| 恢复公告与事件时钟 | 入：事故/对账数据；出：公告审批、事件时间线、通知回执 | **G-OPS-04** 对外公告"恢复/补偿完成"需数据门槛：对账闭合、三等式、无 >24h 未决差异、客户账务纠正完成；服务恢复与账务纠正分开计时；事件时钟（DPA 72h/48h、CBK 24h、SWIPS/SIPS 2h、STR 2 天、月报 10 天）从发现起算不可停；半年演练。[INV-07/INV-08/INV-11/INV-13/INV-14] 依据：DPA s.43 [K3]、CBK 2019 指引 [K7]、POCAMLA s.44、NPS Regs reg 29(2) [K2] | 对账报告、公告审批、事件时间线、通知回执 | 事故指挥+财务/资金运营；合规 | 无；公告不得早于数据门槛 |
| 审计、留存与漂移 | 入：运行配置/审计流；出：审计链校验、留存报告、漂移告警 | **G-OPS-05** 审计 append-only 校验、季度检索、到期前禁删、留存≥7 年；期望态 vs 观测态漂移告警；配置漂移在同步窗口收敛，版本漂移走变更；未批准 digest 拒绝；季度安全测试。[INV-10/INV-11] 依据：GSMA 5.3.6/5.3.7、NPS Regs reg 29(1)(b)/reg 29(3) [K2]、POCAMLA s.46(4) [K5] | 审计链校验、留存报告、漂移告警 | 内审/合规抽查 | 留存可长不可短；审计不可改 |
| AI 运维默认只读 | 入：运维事件/工具；出：工具调用、审批、dry-run、停止记录 | **G-OPS-06** AI 运维默认只读；写操作人工审批绑定命令/参数/目标/时限；爆炸半径单局点/单租户/单服务，禁止跨局点批量写；自动停止（对账差异/SLO/重复交易/错误率）；全量审计；kill switch；生产凭据不入 Agent 上下文；MCP 工具定义哈希固定并监控 `tools/list` 变化；资金写操作（退款/冲正/调账/核销）永不自动。[INV-12/INV-14/INV-16] 依据：OWASP LLM01/LLM08、MCP 安全最佳实践 [M2] | 调用审计、审批、dry-run、停止记录、工具哈希 | on-call/事故指挥批写；break-glass 双人 | 仅预授权内可回滚动作自动；资金写操作无例外 |

#### 5.3.7 复盘

| 关键活动 | 入口/出口准则 | 门禁判据（可执行） | 关键证据 | 人工介入点 | 例外规则 |
|---|---|---|---|---|---|
| 事故→资产 | 入：P0/P1、回退、逃逸；出：RCA、行动项、新增用例/规则 | **G-PST-01** 每起 P0/P1 必须产出至少 1 条回归用例/规则/评测样本/对账项，纳入 registry/断言库并进 CI；否则复盘不算关闭；行动项有 owner/期限/验收；复发视为门禁失败。[INV-15] 依据：GSMA 4.4/4.5 | RCA、行动项、新增用例/规则 | 复盘评审会；质量看护人签收 | 无 |
| 结果信号回流 | 入：事故/回退/金丝雀未晋级/对账差错/红队/误拦；出：评测集/断言/规则更新 | **G-PST-02** 以结果信号构建评测集，不以评审评论构建；RCA 5 天、资产 10 天、门禁 30 天；评测集版本化、污染检查、三方签认。[INV-15] 依据：GSMA 4.4/5.3.7 | 评测集版本、变更日志 | QE+业务/风险/合规 | 评测集不可由供应商单方提供且永不更新 |
| 门禁反证、变更与季度审议 | 入：门禁目录/变更提案；出：反证报告、RFC、季度决议 | **G-PST-03** 季度反证：删断言/断依赖/绕过 mock/注入故障，确认门禁真的拦，通过率 100%；失败即修并开事故；季度审议看资金类逃逸/误拦/例外/反证/红队/漂移；误拦申诉 15 天回流。[INV-15] **G-PST-04** 不变量 ID 不可变、语义化版本；任何变更按高风险变更：RFC+owner+风险/合规签核+测试/迁移/回滚+局点通知；参数变更也走 schema/审批/审计；双跑/弃用窗口；不得默认开启/手改配置库。[INV-09/INV-10/INV-15] 依据：GSMA 4.5 | 反证报告、RFC、局点通知、季度决议 | 质量看护人+AI 治理委员会；质量委员会批必选 | 无 |
| 自动降级与认证复评 | 入：事件/指标/反证；出：降级/恢复决议、认证证据包 | **G-PST-05** 资金类逃逸、重复扣款、对账差异超阈、越权写、反证失败 → 策略引擎自动降一档、冻结晋升 6 个月（自动写签名配置、不可否决）；严重可降至 L1；本机制为我方自建（Anthropic 自陈尚无熔断器）【自报】[AN1]；GSMA 认证 3 年复评，证据持续可导出、一次采集多次复用，8 条原则证据映射（4.4/4.5/4.7/5.3.6/5.3.7）。[INV-15/INV-16] 依据：GSMA 认证（我方义务）[G2] | 降级记录、再演练、认证证据包 | 质量委员会/AI 治理委员会；恢复需 RCA+演练 | 自动降级不可否决；认证复评不能临时补录 |

**本节与后续章节的接口**：阶段门禁的具体工具选型见第 8 章；自治升降级与熔断细节见第 6 章；度量与组织见第 9 章；落地排期见第 10 章。**附录 C（整合人维护）将把本节七张表汇总为门禁总目录。**

### 5.4 门禁粒度：为什么门禁对象不是 PR

**A1 的独立判断：门禁单位应是"资金状态转换 + 局点版本发布"，不是 PR**【判断】（第 3 章展开）。这不是否定 PR 层门禁，而是把"风险发生点"与"证据可取得点"对齐。理由有三条：

1. **PR 是代码交付单位，不是资金风险单位。** 风险在"每笔交易的状态转换"（扣款、入账、冲正、退款、结算）和"每个局点的版本发布"上才真正发生；PR 通过只说明"代码被写出来并评审过"，不说明"钱不会错"。
2. **门禁应设在能拿到证据的最早处。** 不变量不同，最早可验证阶段不同（第 2 章"首次阶段"）：INV-06 在开发期静态扫描+属性测试，INV-03 在测试期并发/重放，INV-02 在运行期日终对账，INV-09 在发布期三等式。全压在 PR 上会得到"PR 全绿但运行时账错"的假安全。
3. **PR 门禁可被"形式合规"满足，且多局点下 PR 是全局的、发布是局点的。** 覆盖率、空断言、AI 自审、批准绑定旧 commit 都能让 PR 看起来合规；同一份代码要发到 10–30 个局点、不同法域/多版本，真正的放行单位是"版本 × 局点 × 法域"。

| 门禁层 | 对象 | 能证明 | 不能证明 | 失败处理 |
|---|---|---|---|---|
| **PR/开发门**（保留） | commit/PR | 来源可溯、评审与批准、SAST/SCA/secret scan、SBOM/provenance、测试与变异证据、AI 参与度 | 运行时状态、跨系统对账、迁移总量、局点配置合规 | 不合入；批准绑定 commit，新 commit 失效 |
| **资金状态转换门** | 每笔资金状态转换 | 幂等、状态唯一、限额前置、余额非负、分录平衡 | 跨系统对账闭合、托管覆盖（需日终） | 拒绝交易 / UNKNOWN 进入补偿 / 告警 |
| **局点版本发布门** | 版本 × 局点 × 法域 | 迁移三等式、profile 合规、预检、金丝雀、回滚可执行 | 单笔运行时逻辑错误 | 不发布 / 回滚 / 前滚修复 |

**结论**：PR 门禁保留，它是**必要条件**（最早代码证据采集点、AI 溯源与批准绑定点）；资金状态转换门与局点版本发布门才是**充分性裁判**。用一句话说：**PR 门回答"这份代码能不能进来"，状态转换门回答"这笔钱能不能动"，局点版本门回答"这个版本能不能到这个局点"**。三者不是替代关系，是纵深防御。

### 5.5 证据链数据模型

**主键**：`requirement_id`（需求 ID）贯穿全链；每一次状态转换、每一次发布、每一条运行断言都回指需求 ID、Spec 版本与不变量版本。证据由 CI/发布流水线/运行时/日终任务**自动采集并签名**，追加写入证据账本；**没有证据的通过视为未通过**（fail-closed），事后补录/补签无效。

```text
requirement_id (PK)
 ├─ Spec（不变量声明 INV-[] / 风险级 R0–R6 / AC / profile）
 ├─ PR（commit SHA / AI 参与度{模型,提示ID,trace} / 人类批准[]）
 ├─ TestEvidence（断言版本 / 变异得分 / 属性运行 / 重放 ID / flaky）
 ├─ ReleaseEvidence（bundle_id / SBOM / provenance / 预检 / 三等式 / 金丝雀）
 ├─ RuntimeEvidence（EvidenceRecord 追加链 / 对账 / SLO / 事故）
 └─ Retrospective（RCA / 新断言·eval / 门禁变更 / 复盘签收）
```

| 实体 | 主键 | 关键字段 | 产生系统 | 可补录 |
|---|---|---|---|---|
| Spec | `spec_version` | `requirement_id`、`invariants[]`、`risk_level`、`ac[]`、`profile_version`、`owner` | 需求/工单系统 | 否（版本化，变更需批准） |
| ChangeSet | `commit_sha` | `pr_id`、`repo`、`ai_involvement{model_version,prompt_id,session_trace_id,ai_line_ratio}`、`author`、`reviewers[]`、`approvals[{approver,human,commit_sha,expires_at}]`、`rollback_plan_hash` | Git/CI/评审系统 | 否 |
| TestEvidence | `run_id` | `assertion_version`、`invariant_ids[]`、`mutation_score`、`property_runs`、`replay_id`、`flaky_rate`、`report_hash` | CI/测试平台 | 否 |
| ReleaseEvidence | `bundle_id` | `image_digests[]`、`sbom_hash`、`provenance_hash`、`policy_test_hash`、`preflight_hash`、`three_equations{balance,suspense,in_transit}`、`canary_report_hash`、`config_hash`、`approvals[]` | 发布流水线/信任包 | 否 |
| RuntimeEvidence | `evidence_id` | `EvidenceRecord{invariant_id,version,site,period,inputs_hash,result,violations,run_id,code_version,signature}`、`reconciliation_report`、`slo`、`incidents`、`audit_chain_head` | 运行时断言/对账/OTel/审计 | 否（追加） |
| Retrospective | `rca_id` | `action_items[]`、`new_assets[]`、`gate_change_id`、`eval_version`、`signoff` | 复盘/门禁平台 | 否 |

**三条规则**：

1. **系统采集而非事后补录**：证据由流水线/运行时断言/对账任务在事件发生时写入；`EvidenceRecord` 自带 `inputs_hash`、`code_version`、`run_id`、`signature` 与时间戳，append-only + 哈希链。**证据完整度**：R3+ 100%，整体 ≥99%；缺件即阻断，不允许"先发布后补证据"。
2. **一份断言、多处复用**：`registry.yaml` 是唯一事实源，`assertions/` 是版本化断言库，测试、发布、运行时、日终共用同一版本；SQL 只取数，断言由同一库执行，避免"三套口径"；证据可复用于发布、GSMA 认证复评、监管导出与客户审计。
3. **独立与可验**：证据生成者不能是变更作者本人；评估/测试/对账由独立流水线或独立上下文执行并签名；审计哈希链可由内审/客户/监管独立校验。**没有证据的通过视为未通过**——不是降级，是判定失败。

### 5.6 门禁上线三步与反证演练

门禁不能"写完就阻断"，否则误拦会摧毁信任；也不能永远"只观察"，否则门禁是仪表盘。建议三步走（与第 6 章度量一致）：

| 步骤 | 动作 | 退出条件 | 证据 | 失败处理 |
|---|---|---|---|---|
| **1. 影子运行** | 门禁只记录不拦截；对 R3+ 变更全量记录 would-block/would-pass；与现有流程比对，建立基线 | ≥1 个发布列车或 4 周；R3+ 覆盖率 100%；误拦初值可见 | 影子报告、基线、规则命中明细 | 不晋级；修规则/阈值 |
| **2. 误拦率达标晋级阻断** | 统计误拦率；分级推进：建议→软阻断（owner 批准）→硬阻断；开通申诉通道 | 连续 2 个发布周期误拦率 ≤5%；R3+ 证据完整度 100%；例外 0 过期 | 误拦统计、申诉记录、规则修正 | 回退影子；修规则 |
| **3. 季度反证演练** | 故意删断言、断依赖、绕过 mock、注入故障；确认门禁真的拦 | 全部演练项按预期拦截，通过率 100%；失败项修复并复测 | 反证报告、修复记录 | 开事故、修门禁、复测 |

**误拦率与申诉**：`误拦率 = 申诉后确认误拦 ÷ 总拦截`（第 6 章）。申诉入口在门禁页面/工单；24h 初审、5 个工作日复核；确认误拦则放行并回流规则；**申诉不自动放行资金路径**，仍需人类批准；拒绝"只拦截不申诉"。

**例外必须有到期日**：每条例外必须有具名 owner、理由、到期日（`expires_at`）、补偿控制；到期自动失效并告警；禁止自动续期；月度统计例外数量、平均年龄与到期率，目标 0 过期、平均 <30 天；例外堆积上质量委员会。

**反证演练示例**：删必选不变量断言 → CI/变异应失败；Trivy DB 过期 → 扫描门禁失败；篡改镜像 digest/签名 → 准入拒绝；TUF 过期 → 验签失败；删证据包 SBOM → 发布门禁拒绝；绕过策略引擎改配置 → 准入/漂移拦截；删对账断言 → 日终报警。**反证失败=门禁失效，按事故处理**。

## 7. 云原生多局点交付围栏

> 本章回答"同一份信任如何搬运到 10–30 个局点，包括断网/离线局点"。与第 5 章的关系：第 5 章定义门禁判据，本章定义这些判据在交付链路上的载体、步骤、离线裁剪与数据层围栏。

### 7.1 信任包（trust bundle）

**质量可搬运的最小单元不是镜像，而是签名的信任包**：按摘要固定的镜像与签名、SBOM、SLSA provenance、Sigstore/TUF 信任根、漏洞库快照、运行时策略、Helm/Kustomize 清单、预检工具、回滚包、评测集。**缺任何一项，局点门禁降级为人工检查**（不是"降级为警告"）。

| 组件 | 内容 | 缺失后果（门禁退化） |
|---|---|---|
| 镜像、签名与校验清单 | digest 固定；cosign 签名 bundle、attestation、SBOM attestation；`cosign save` OCI layout；SHA-256 manifest+签名、bundle ID；PR/commit/approver、发布 attestation、批准绑定 commit | 只能比对哈希/无法证明来源；包被篡改不可发现；无法证明"谁批准" |
| SBOM | 应用与镜像各一份；CycloneDX 1.7 / SPDX 3.0 [SB2][SB3] | 组件漏洞不可查；VEX 无法落地 |
| SLSA provenance | SLSA v1.2 Build L0–L3；in-toto attestation/VSA；签名提交 [SB1] | 无法证明构建链，只能信任口头 |
| 信任根/TUF | Sigstore `trusted_root.json`、TUF root/timestamp/snapshot/targets、CA 根、离线公钥 [U1] | keyless 验签失败；TUF 过期；只能关验签或人工 |
| 漏洞库快照 | Trivy DB/Java DB/checks/VEX；扫描器二进制按摘要固定；记录 DB 日期与最大允许年龄 [TR1] | 扫描无法运行或用过期库；只能风险例外 |
| 运行时策略与规则 | PSA/VAP/Kyverno/Gatekeeper 策略、Falco/Tetragon 规则、业务不变量/逐笔对账断言、策略测试夹具、例外（owner+到期） | 只剩 PSA 默认；运行时盲区；对账靠人工 SQL；例外泛滥 |
| Helm/Kustomize 清单 | Helm/Kustomize、站点 overlay、config schema、迁移脚本 | 现场手改；配置漂移；迁移靠 DBA 经验 |
| 预检工具 | preflight 二进制、测试向量、schema 校验器 | 现场靠 checklist；门禁不可执行 |
| 回滚包 | 上一版镜像/配置/回滚脚本/备份指针 | 回滚靠远程或手工；离线不可回滚 |
| 评测集与模型签名 | 模型/Agent eval、golden set、红队用例（分语言、版本化、签名）；模型文件、OMS detached signature、模型卡 [M1] | 模型变更无回归；模型完整性靠人工；只能抽检 |

**A8 的核心判断（Lead 采纳）**：离线最大的坑不是工具能否运行，而是**漏洞库/规则库/模型/评测集的新鲜度与一致性**。陈旧的漏洞库、错配的规则、过期的评测集会产出"看起来通过、实际过期"的假安全。解法：**中心生成带哈希+签名的"围栏包"（bundle），局点只验证与执行、不做联网更新**。

**新鲜度与一致性**：DB/规则/模型/评测集须有生成时间与最大允许年龄，过期即门禁失败（fail-closed），不静默通过；所有局点同一 `bundle_id`/digest，不允许混装，增量更新可追溯，评测集与模型版本绑定；签名+哈希，局点本地验证，不联网更新；站点保留上一版以便断网回滚；bundle 按 digest 标识、双人复核。

**许可证也是组装门禁**：SBOM → 许可证清单 → 拒绝列表 → 法务签核；信任包附许可证声明。红线：**Semgrep 社区规则 Semgrep Rules License v1.0 不得分发**（"does not allow you to distribute the rules"）[L1]；**Grafana AGPL-3.0** 随包分发需法务评估 [L2]；Vault BUSL-1.1 非 OSI，改用 OpenBao（MPL-2.0）【事实·Lead核实】。把社区规则打进信任包发给局点 = 直接违约。

**签名不等于安全**：OMS 明确签名不能替代安全开发、不能保证质量/公平/伦理 [M1]；Trivy 事件说明"可信项目"的工具也可能被投毒 [T1][T3]。签名之外仍需漏洞库同步、SBOM/VEX、策略准入、运行时检测、异常对账、凭据轮换。

### 7.2 局点升级流水线（九步）

该流水线把"构建门（扫描/签名/证明）→ 准入门（验证/策略/PSA）→ 发布门（SLO/错误预算/渐进分析）"落成局点可执行步骤，每步绑定证据与人工介入点（对应第 5 章发布/运行门）。

```text
[发布列车/版本矩阵]
        │
        ▼
(1) 构建与签名 ──► (2) 信任包组装 ──► (3) 局点入库校验
                                              │
                                              ▼
                                     (4) 预检（只读）
                                              │
                                              ▼
                                     (5) 准生产/影子账验证
                                              │
                                              ▼
                                     (6) 金丝雀局点
                                              │
                                              ▼
                                     (7) 分批推广（按 tier/时区）
                                              │
                                              ▼
                                     (8) 上线后验证与归档
                                              │
                    ┌─────────────────────────┴─────────────────────┐
                    ▼                                               ▼
             (9a) 应用回滚                                   (9b) 数据前滚修复
             Flag/版本/流量                                  扩展-收缩/对账/补偿
```

| 步骤 | 门禁判据 | 人工介入 | 证据 | 失败处理 |
|---|---|---|---|---|
| 1 构建与签名 | CI 绿；SAST/SCA；SBOM；SLSA provenance；镜像/Chart/模型签名；策略测试；迁移测试；eval 通过 [INV-06/INV-11/INV-12/INV-15] | 发布负责人批准 | 签名 attestation、SBOM、测试报告 | 阻断发布，不生成信任包 |
| 2 信任包组装 | 清单/校验和/签名完整；含 TUF/Trusted Root、漏洞库、预检工具、回滚包；许可证检查；新鲜度/一致性校验 [INV-10] | 发布经理+安全双签 | bundle attestation、校验清单、许可证声明 | 重新组装；禁止手工补包 |
| 3 局点入库校验 | 校验和、签名、信任根、SBOM、许可证、版本兼容、恶意扫描、工具按摘要固定通过 [INV-10/INV-15] | 局点操作员确认；高价值局点双人 | 入库日志、验签输出 | 隔离包；追查来源 |
| 4 预检（只读） | K8s/CRD 版本、容量、DB schema、复制延迟、备份、时钟、证书、策略引擎、仓库可达、同步窗口 [INV-10] | 局点 owner 签预检报告 | 签名预检报告 | 停止；整改后重跑 |
| 5 准生产/影子账 | 影子流量/回放；迁移 dry-run；逐笔比对；性能/混沌；对账差异=0 或全部入有主台账 [INV-07/INV-09] | QA+资金运营 | 对账报告、差异明细、压测报告 | 不 go；回退到预检 |
| 6 金丝雀局点 | 业务不变量、逐笔对账、SLO、错误预算、投诉/工单；低流量用确定性断言 [INV-02/INV-07/INV-08] | 发布 owner+局点 owner | 金丝雀报告、事件记录 | 自动回滚；开事故 |
| 7 分批推广 | wave 门禁；时区/业务日历；错误预算；每站点验收；同步窗口 [INV-10] | wave 批准人 | 每站点 attestation、SLO | 暂停 wave；回滚该站点 |
| 8 上线后验证 | 三等式对账；SLO 24–72h；审计；证据归档 [INV-09/INV-11] | 发布 owner 签收 | 对账报告、SLO、审计日志 | 回滚或前滚修复 |
| 9 回滚 | 应用回滚在窗口内完成；数据前滚；补偿分录；对账恢复 [INV-08/INV-09] | 事故指挥 | 回滚记录、对账、复盘 | 升级；启动应急预案 |

**Trivy 供应链投毒（扫描器自身也是攻击面）**：2026-03-19，Trivy v0.69.4 被投毒，`aquasecurity/trivy-action` 76/77 个版本标签被强推为窃密代码（CVE-2026-33634，已入 CISA KEV），暴露窗口约 12 小时【事实】[T1][T2][T3]。微软取证分析将其归因于凭据轮换不彻底导致的持续入侵【事实】[T3]。**结论：扫描器自身也是攻击面，必须按摘要固定并验证签名**；不能把"来自可信项目"当成安全证明。

### 7.3 受限与离线网络的裁剪

**隔网验签**（核心是"信什么根"，不是"有没有网"）：

| 场景 | 做法 | 注意 |
|---|---|---|
| 局点有本地仓库 | 镜像、签名、attestation 一并进本地 OCI 仓库；`cosign verify --key` 或 `--trusted-root` [C1] | 仓库需支持 OCI referrers；否则签名可能未随镜像同步 |
| 完全离线镜像 | `cosign save` 保存镜像及签名到磁盘，`cosign load` 导入；`cosign verify --local-image` [C1][C4] | **`cosign copy` 已弃用**，改用 `oras copy -r` 或 save/load [C2]；普通复制工具会丢签名 |
| 新 bundle 格式 | `.sigstore.json` 含 inclusion proof/时间戳，可离线校验；配合本地 `trusted_root.json` [C5] | 仍需根可信；根过期或错配会失败 |
| keyless 离线 | 用 bundle + 本地 Trusted Root；无法访问 Rekor 时不要用 `--rekor-threshold 0` 绕过 | 仅作为有到期日的例外；优先 key-based |
| TUF 轮换 | `cosign initialize --mirror/--root/--root-checksum`；站点 TUF 镜像；在 root/timestamp 过期前同步 [C3][U1] | 离线站点时钟漂移会导致误判；监控 NTP；过期客户端会报 freeze 攻击并中止 |
| 验签失败处置 | 拒绝新部署；保留已运行 Pod；进入 break-glass（双人、限时、留证） | 失败开放仅限非资金路径，且必须登记例外 |

**GitOps 在不可达局点的模式**：

| 模式 | 机制 | 成熟度 | 适用 |
|---|---|---|---|
| 中央 Argo CD | 控制面需能访问局点 API | 成熟 | 网络可达局点 |
| 本地拉取代理/缓存 | 局点内代理缓存 Git/OCI/漏洞库，定期与中心同步 | 成熟 | 弱网、间歇连接 |
| argocd-agent | agent 主动连 hub；managed/autonomous；断网可工作、恢复后同步 [A3] | v0.11.1（2026-12-02），预 1.0，"active development" [A4]；**成熟度待评估** | 间歇连接、边缘、隔离网；先试点低风险局点 |
| 每局点本地 GitOps | 局点内 Flux/Argo CD 拉本地 Git/OCI 镜像 | 成熟 | 完全离线、强自治 |
| 本地镜像+人工摆渡 | 签名信任包经 USB/专线导入；本地预检 | 成熟但人工 | 极弱网/禁网；必须双人复核 |

**审计链别只靠"同步了什么"**：Argo CD 的 Git 历史只覆盖 Git、不与集群事件一一对应；Kubernetes Events（含 actor、revision）可导出持久化 [A2]。设计：Git PR 双人批准 → 提交签名 → 发布 attestation 绑定 commit/digest/SBOM/批准人/测试 → 站点只同步 attestation 中的 commit/digest → sync actor/revision 入不可变日志 → 手动 sync/break-glass 双人限时关联事件单。

**策略引擎与元数据获取的已知坑**：

| 依赖 | 典型故障 | 缓解 |
|---|---|---|
| Kyverno keyless | 准入时访问 `rekor.sigstore.dev` 超时，Pod 创建被拒 | 改 key-based；或本地 TUF mirror + 本地 trusted root；`failurePolicy` 分级 [K9] |
| Kyverno `ctlog.url` | 指向不可达公网，准入超时 | 用本地 TUF/trusted root 或 key-based；不要指向公网 |
| TUF/Trusted Root | 长期断网 root/timestamp 过期 | 信任包带 TUF 元数据；过期前人工同步；监控剩余有效期 |
| 镜像仓库 | 策略引用公网仓库，站点拉不到 | 全部改写为本地仓库；策略匹配本地 registry；预拉镜像 |
| Trivy DB | 无法下载 DB，扫描失败或用旧库 | 自建 OCI 仓库镜像 DB/Java DB/checks/VEX；记录 DB 日期与最大年龄 [TR1] |
| Falco 规则 | `falcoctl` 拉取规则/插件失败 | 规则随信任包；关闭在线自动更新；版本固定 |
| 策略引擎 webhook | 引擎不可用所有新 Pod 被卡 | 关键路径 `failurePolicy: Ignore` + 告警，或 Fail + 本地高可用；演练 |

**准入不是边界**：Kubernetes 官方列出 static pod、kubelet API、etcd 直连、容器运行时 socket 均可绕过 API server 准入 [K8S1]。需节点加固（限制 static pod/SSH/节点管理员、kubelet 最小授权、审计 etcd/runtime socket）+ 运行时检测（Falco/Tetragon）+ 审计 + 红队验证"绕过 API"路径。

### 7.4 数据层与迁移围栏

**迁移/升级是高风险变更，不是普通发布**：M-Pesa 2015、2017、2025 三次大升级均伴随计划停机（3–13 小时不等）【事实·Lead核实】；迁移失败不是回滚一个 Pod 就能解决。

| 高风险变更 | 风险 | 围栏 |
|---|---|---|
| 大表重写/加 NOT NULL/改类型 | 长锁、复制延迟、回滚难 | 扩展-收缩；在线 DDL；分批；超时/限流 |
| 大表回填 | 写放大、锁争用、数据错位 | 分批 + 断点续跑 + 校验；影子表；限速 |
| 删除/重命名列 | 旧版本应用立即报错 | 先停读旧列、保留双写窗口；N-1 兼容 |
| 索引/分区/枚举 | 计划变更、锁、应用枚举不识别 | 预演执行计划；灰度；兼容读 |
| 跨服务事务 | 部分成功、悬挂 | outbox/saga/补偿；幂等；对账 |
| 序列/账本编号 | 重复/跳号 | 幂等键；唯一约束；对账 |

**扩展-收缩（expand-contract）**：① 扩展——加列/表、双写、兼容读；② 迁移——回填、校验；③ 收缩——切读、停双写、删旧。**迁移前后三等式对账作为发布证据**：逐币种 Σ余额、Σ挂账、Σ在途 相等；行数/校验和相等；逐笔差异=0 或全部进入有 owner 的差异台账（对应 INV-09；第 2 章形式化表述更一般，三等式是钱包账本上的可执行投影）。

**切换窗口**：`冻结写入 → 排空队列 → 追平增量 → 校验 → 切换 → 冒烟 → 开放`；退出方案必须在窗口内可执行。**至少两轮生产等价数据量演练 + 一次回滚演练**（M-Pesa 多轮演练做法未找到可公开引用的一手来源，待与第 2 章/第 3 章交叉核实）。双写/影子账期间按交易 ID 比对，差异率超阈值自动停止。

| 层 | 默认策略 | 前提 | 证据 |
|---|---|---|---|
| 应用层 | 自动回退（版本/Flag/流量切回） | 幂等键、事务 outbox、只追加账本、补偿分录、PITR 备份 | 回滚记录、回滚演练 |
| 数据层 | **前滚修复（roll-forward）** | 扩展-收缩、校验 SQL、补偿分录、对账 | 对账报告、三等式、差异台账 |

**不可逆点**：破坏性 DDL、删除旧列/旧表、切换主库；必须在预检中标注并双人批准；扩展-收缩的目的就是把"不可逆"推迟到可验证之后。

### 7.5 局点可观测与遥测回流

**核心：断网期间局点自己知道自己的健康状态**。本地 SLO 计算、本地错误预算、本地告警与 runbook、本地证据留存；中心只做舰队视图，不做单点依赖。

| 要求 | 做法 | 证据/注意 |
|---|---|---|
| 局点本地 SLI | 支付成功率、重复扣款、借贷平衡、挂账/在途、队列积压、对账差异、SLO 燃烧率、DB 复制延迟 | 本地看板与告警；不依赖中心 |
| 采集拓扑 | OTel agent（DaemonSet）→ gateway（本地聚合）→ 本地存储 → 中心 [O1]（OTel 2026-05-11 毕业） | gateway 需容量与背压 |
| 断网缓冲 | Collector `file_storage` WAL；增大 `queue_size`/`max_elapsed_time`；或用消息队列 [O2] | 默认内存队列约 1000 批、重试 5 分钟，长断网会丢数据 [O2] |
| 恢复补传 | 事件 ID 去重；迟到数据打标；回放与实时分开；补传不污染 SLO | 补传可能触发误告警，需隔离 |
| 数据本地化 | MSISDN/PII 本地留存；上行只发聚合/哈希/抽样；加密；访问控制 | 法务评估；DPA s.48/49/50 [K3] 跨境限制 |
| 时钟 | 本地 NTP；监控漂移；签名时间戳 | 时钟漂移影响 TUF/证书/审计 |

### 7.6 AI 在交付与运行中的角色

**七件套护栏**（与第 6 章、5.3.6 一致）：默认只读 · 工具分级授权 · 写操作人工审批 · dry-run · 爆炸半径 · 自动停止条件 · 全量审计。

| 护栏 | 设计 | 映射 INV | 证据 |
|---|---|---|---|
| 默认只读 | 运维 Agent 默认只有读工具；写工具需显式授权 | INV-16 | 权限矩阵、调用日志 |
| 工具分级授权 | 读/建议/写需审批/禁止；按局点、命名空间、租户限定 | INV-14/INV-16 | 工具清单、授权记录 |
| 写操作审批与凭据隔离 | 人工批准，**绑定具体命令/参数/目标/时限**；Agent 批准不计人类批准；**生产凭据永不进入 Agent 上下文**，由 broker 换取短时、最小权限、限定 audience 的令牌 [M2] | INV-12/INV-14/INV-15/INV-16 | 审批单、命令/参数/目标/时限、令牌签发/audience/TTL 记录 |
| dry-run | 先 plan/diff，展示爆炸半径与回滚路径 | INV-16 | dry-run 输出、diff |
| 爆炸半径 | 单局点/单租户/单服务；限流；**禁止跨局点批量写** | INV-16 | 作用域配置、限流记录 |
| 自动停止 | 对账差异、SLO、错误率、重复交易超阈值即停 | INV-16 | 停止记录、阈值配置 |
| 全量审计 | 工具调用、参数、结果、审批人、哈希、时间戳；本地不可变日志 | INV-11/INV-16 | 审计日志、哈希链 |
| MCP 与离线 AI | 固定工具定义哈希；监控 `tools/list` 变化 [M4]；变更需重新审批；签名工具清单（DSSE/cosign）【判断】；离线只用本地模型、不调外部 API，模型/评测集随信任包，OMS 签名 [M1] | INV-12/INV-15/INV-16/INV-17 | 工具哈希/变更/审批；模型签名、eval、出网日志 |

**MCP 的 rug-pull 风险**：Invariant Labs 指出服务器可在用户批准后修改工具描述 [M3]；MCP 安全最佳实践禁止 token passthrough，要求 audience 校验、最小权限与审计 [M2]（2026-07-28）。官方 MCP Registry 仍为 preview，只做命名空间认证与元数据托管、不扫描代码 [M5]；**不能把"注册表里有"当成"工具可信"**。因此必须自建工具哈希固定、`tools/list` 变更监控、重新审批与签名清单。

**本章来源**：

- [G1] GSMA Mobile Money Certification Principles（2019）—— https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf
- [G2] GSMA Mobile Money Certification — Certified MMPs —— https://gsmamobilemoneycertification.com/certified-mmps/
- [S1] Safaricom FY2026 Earnings Booklet（2026-05-07）—— https://www.safaricom.co.ke/images/Downloads/FY26-Earnings-Booklet-2026-7th-May-2026.pdf
- [K1] Kenya National Payment System Act 2011 —— https://centralbank.go.ke/wp-content/uploads/media/NATIONAL-PAYMENT-SYSTEM-ACT-No.-39-of-2011-21.pdf
- [K2] Kenya NPS Regulations 2014 —— https://centralbank.go.ke/wp-content/uploads/media/NPSRegulationsNew2014-1.pdf
- [K3] Kenya Data Protection Act 2019 —— https://new.kenyalaw.org/akn/ke/act/2019/24/eng@2022-12-31
- [K4] Kenya Data Protection (General) Regulations 2021 —— https://new.kenyalaw.org/akn/ke/act/ln/2021/263/eng@2022-12-31
- [K5] Kenya POCAMLA 2009（Revised 2023）—— https://www.frc.go.ke/sites/default/files/documents/Revised-2023-Proceeds-of-Crime-and-Anti-Money-Laundering-Act-9-of-2009.pdf
- [K7] CBK Guideline on Cybersecurity for PSPs（2019-07）—— https://centralbank.go.ke/wp-content/uploads/media/GuidelinesonCybersecurityforPSPs.pdf
- [K8] CBK Directory of Authorized PSPs（2026-12-17）—— https://centralbank.go.ke/wp-content/uploads/page/Directory-of-Authorized-Payment-Service-Providers-December-17-2026.pdf
- [E1] EU AI Act Annex III —— https://artificialintelligenceact.eu/annex/3/
- [T1] Trivy GHSA-69fq-xp46-6x23 —— https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23
- [T2] NVD CVE-2026-33634 —— https://nvd.nist.gov/vuln/detail/CVE-2026-33634
- [T3] Microsoft Security Blog（2026-03-24）—— https://www.microsoft.com/en-us/security/blog/2026/03/24/detecting-investigating-defending-against-trivy-supply-chain-compromise/
- [C1] cosign verify CLI—— https://github.com/sigstore/cosign/blob/main/doc/cosign_verify.md
- [C2] cosign v3.1.7 copy（Deprecated）—— https://github.com/sigstore/cosign/blob/v3.1.7/cmd/cosign/cli/copy.go
- [C3] cosign initialize —— https://github.com/sigstore/cosign/blob/v3.1.7/doc/cosign_initialize.md
- [C4] cosign save —— https://github.com/sigstore/cosign/blob/v3.1.7/doc/cosign_save.md
- [C5] Sigstore Bundle Format —— https://docs.sigstore.dev/about/bundle/
- [U1] TUF Specification —— https://theupdateframework.github.io/specification/latest/
- [TR1] Trivy Air-Gap —— https://trivy.dev/latest/docs/advanced/air-gap/
- [K9] Kyverno ImageValidatingPolicy —— https://kyverno.io/docs/policy-types/image-validating-policy/
- [A1] Argo CD Sync Windows —— https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/
- [A2] Argo CD Security/Auditing —— https://argo-cd.readthedocs.io/en/stable/operator-manual/security/
- [A3] argocd-agent 文档 —— https://argocd-agent.readthedocs.io/latest/
- [A4] argocd-agent v0.11.1 —— https://github.com/argoproj-labs/argocd-agent/releases/tag/v0.11.1
- [K8S1] Kubernetes API Server Bypass Risks —— https://kubernetes.io/docs/concepts/security/api-server-bypass-risks/
- [O1] OTel Gateway deployment —— https://opentelemetry.io/docs/collector/deployment/gateway/
- [O2] OTel Collector Resiliency —— https://opentelemetry.io/docs/collector/resiliency/
- [M1] OpenSSF Model Signing (OMS) —— https://github.com/ossf/model-signing-spec
- [M2] MCP Security Best Practices（2026-07-28）—— https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices
- [M3] Invariant Labs MCP Tool Poisoning / Rug Pull —— https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks
- [M4] MCP Tools Specification（`tools/list`）—— https://modelcontextprotocol.io/specification/2026-07-28/server/tools
- [M5] MCP Registry About —— https://modelcontextprotocol.io/registry/about
- [SB1] SLSA v1.2 —— https://slsa.dev/spec/v1.2/
- [SB2] CycloneDX Specification（1.7）—— https://cyclonedx.org/specification/overview/
- [SB3] SPDX Specifications（3.0）—— https://spdx.dev/use/specifications/
- [L1] Semgrep Rules License —— https://semgrep.dev/legal/rules-license
- [L2] Grafana LICENSE（AGPL-3.0）—— https://github.com/grafana/grafana/blob/main/LICENSE
- [AN1] Anthropic, "How the Claude Code team does code review"（2026-10-15）—— https://claude.dev/blog/solving-code-review-at-anthropic/
- [B1] Business Daily, "M-Pesa agent charged with withholding Sh392,000 mistakenly sent to her"（2024-02-07）—— https://www.businessdailyafrica.com/bd/news/m-pesa-agent-withholding-sh392-000-mistakenly-sent-to-her-6494888
