# RD-05 质量平台工具链与 2027 路线图

> 调研设计线：RD-05 质量平台工具链与 2027 路线图 ｜ 日期：2026-12-28 ｜ 状态：设计稿

## 0. 一页摘要

本文为 MobileMoney 钱包研发团队设计两件事：一套**研发段质量平台参考设计**，以及一份 **2027 年度路线图草案**。平台由四部分组成：①质量数据底座——以需求 ID / 变更 ID 为主键的追加式证据账本（Evidence Ledger），统一登记需求、变更、评审、测试、缺陷与门禁结果；②门禁引擎——声明式规则、影子/阻断两态、误报率准入、例外登记与季度反证演练；③与现有 CI/CD 的集成点——在 PR 事件、流水线阶段、合并队列和制品元数据四个位置落证据；④开源工具候选——已逐项核实维护状态与许可证。路线图遵循“先建闸 → 再治 AI 产出 → 再补证据链与平台 → 最后扩大 Agent 试点自治”：Q1 建确定性门禁并跑通反证，Q2 落地溯源与独立验证，Q3 证据链全贯通并平台化，Q4 以证据为条件扩大自治试点。全年给出 10 条可检验的成功标准。所有目标值为建议起点，需用基线校准。

## 1. 范围、前提与默认取值

范围是需求 → 设计 → 开发 → 测试（到代码合入、具备发布条件为止）；局点交付与生产运维只在接口处提及。沿用章程既定前提：公式、五条设计原则、自治等级 L1–L5、不变量 I-01～I-18。

**标注约定**：【事实】公开事实（带 URL）；【归纳】对公开案例的归纳；【判断】作者建议；【默认取值】未知项的合理假设，列入第 9 节待确认。

| 未知项 | 默认取值 | 对设计的影响 |
|---|---|---|
| 语言栈与构建 | Java 为主（JDK 21），Maven/Gradle 并存；少量 Python/JS 脚本 | 工具候选以 JVM 生态为主，附其他语言备选 |
| 代码仓结构 | 多仓库（数十个微服务仓），非 Monorepo | 变更影响分析按仓库间依赖图做，不做全局测试调度 |
| CI/CD 与 Git 平台 | 已有一条主流流水线；Git 平台支持分支保护、必需状态检查、CODEOWNERS | 集成点按“通用能力”描述，W2 盘点后做适配 |
| 制品与数据 | 镜像存 OCI 仓库；关系库为 PostgreSQL 系；消息为 Kafka + Schema Registry | 制品关联用 OCI 注解与 attestation |
| 团队规模 | 产品研发数百人，10–30 个运营局点 | 平台团队 2–3 人为 MVP 资源假设 |
| 测试自动化现状 | 有单测与部分接口自动化；属性测试、变异测试未成体系 | Q2 起补属性/变异门槛 |
| 现有工具 | 已有某种 CI 必过项；扫描、覆盖率工具未知 | 候选表只列开源项目，不预设替换 |

## 2. 质量数据底座

### 2.1 设计原则与分层【判断】

| 原则 | 含义 | 落地方式 |
|---|---|---|
| 追加式（append-only） | 证据只增不改，更正以新记录表达 | 事件表 + 周期哈希锚定，记录 `prev_hash` |
| 引用而非复制 | 大文件（trace、报告）存对象存储，账本只存 URI 与哈希 | `evidence_uri` + `sha256` |
| ID 贯穿 | 需求 ID、变更 ID 是全链主键 | PR 模板必填需求 ID，CI 从分支/提交信息解析 |
| 人与 Agent 分账 | 证据记录生产者是工具、人还是 Agent | `produced_by` + 模型/Skill 版本 |
| 可审计回放 | 任一需求 ID 可一键导出证据包 | 导出 JSON + 人读摘要 |

分层：**源系统**（需求管理、Git、CI、测试报告、缺陷库、扫描器）→ **采集适配器**（webhook、流水线插件、CLI 上报）→ **证据账本**（关系库事件表 + 对象存储）→ **投影与度量**（按需求/变更/门禁聚合）→ **看板与审计导出**。

### 2.2 实体模型

| 实体 | 来源系统 | 主键 | 说明 |
|---|---|---|---|
| 需求 Requirement | 需求管理工具 | `requirement_id` | 含验收标准（AC）、不变量声明、风险级别 |
| 规格 Spec | 需求/设计仓 | `spec_id` + 版本 | AC 列表与测试用例同源 |
| 变更 Change | Git 平台 | `change_id`（PR/MR 号） | 含来源标签（人工/补全/Agent 主导） |
| 提交 Commit | Git | `commit_sha` | 批准绑定到具体 SHA |
| 评审记录 Review | Git 平台 + AI 评审工具 | `review_id` | 批准人、是否人类、轮次 |
| 扫描结果 ScanFinding | SAST/SCA/密钥扫描 | `finding_id` | 规则、严重度、文件行、处置 |
| 用例与执行 TestRun | 测试框架/报告工具 | `test_run_id` | 用例与 AC 关联；属性/变异/契约结果 |
| 缺陷 Defect | 缺陷库 | `defect_id` | 标注是否资金类、发现阶段、逃逸标记 |
| 门禁规则与结果 GateRule / GateResult | 门禁引擎 | `rule_id` / `gate_result_id` | 模式、判定、耗时、所用规则版本 |
| 例外 Exception | 门禁引擎 | `exception_id` | 到期日、批准人、补偿控制 |
| 反证记录 Falsification | 门禁引擎 | `falsification_id` | 注入样本、预期、实际、是否拦截 |
| 制品 Artifact | OCI 仓库/签名工具 | `digest` | SBOM、签名、provenance |
| Agent 运行记录 AgentTrace | Agent 平台 | `trace_id` | 模型、Skill 版本、会话 trace 引用 |

### 2.3 证据链数据模型（字段级）【判断】

预研报告第 5.5 节给出“需求 ID → Spec → PR → 测试报告 → 发布证据包 → 运行记录 → 复盘产出”的链路。本节把它落成一张**关联表**加各实体的**关键字段**。

**表 A：关联表 `evidence_link`（全链骨架）**

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `link_id` | UUID | 是 | 记录主键 |
| `requirement_id` | string | 是 | 需求 ID；无需求的变更填“CHORE”并强制标注原因 |
| `change_id` | string | 是 | 变更 ID（PR/MR 号） |
| `stage` | enum | 是 | req / design / dev / test / release-candidate |
| `evidence_type` | enum | 是 | ac / spec / approval / scan / test-report / gate-result / artifact / defect / trace |
| `evidence_uri` | string | 是 | 对象存储或源系统地址 |
| `sha256` | string | 条件 | 文件类证据必填 |
| `commit_sha` | string | 条件 | dev 及之后阶段必填 |
| `subject_digest` | string | 条件 | 制品类证据必填（镜像 digest） |
| `produced_by` | enum | 是 | human / tool / agent |
| `actor_id` | string | 是 | 人账号、工具名或 Agent 标识 |
| `model_ref` / `skill_ref` | string | 条件 | `produced_by = agent` 时必填（含版本） |
| `signed_by` | string | 条件 | 人工签核类证据必填 |
| `created_at` / `prev_hash` | ts / string | 是 | 追加式校验 |

**表 B：各实体关键字段**

| 实体 | 关键字段 |
|---|---|
| Requirement | `risk_level`(R0–R6) · `invariants[]`(如 I-06) · `ac_list[]`(WHEN→THEN SHALL) · `approver`(高风险具名) · `ai_feature_flag` |
| Change | `source_label` · `ai_participation`(自报) · `ai_telemetry`(工具遥测) · `paths_touched[]` · `risk_classified` · `touch_fund_path`(bool) |
| Review | `reviewer_type`(human/agent) · `approval_commit`(批准绑定的 SHA) · `round_count` · `critical_findings` · `critical_signed_by` |
| TestRun | `test_type`(unit/property/mutation/contract/integration) · `covers_ac[]` · `covers_invariants[]` · `mutation_score` · `flaky_flag` · `dataset_version`(评测集版本) |
| GateRule | `stage` · `scope` · `mode`(shadow/block) · `protects[]` · `owner` · `promote_criteria` · `version` |
| GateResult | `rule_id`+`version` · `subject`(SHA) · `verdict`(pass/fail/error/skipped) · `mode_at_run` · `duration` · `report_uri` |
| Exception | `rule_id` · `subject` · `reason` · `compensating_control` · `approver` · `expires_at` · `status` |
| Artifact | `digest` · `sbom_uri` · `signature_uri` · `provenance_uri` · `source_commit` · `pipeline_run_id` |

### 2.4 存储、留存与访问【判断】

- **存储**：关系库存结构化事件（默认取值：PostgreSQL），对象库存报告与 trace；账本表禁止 `UPDATE/DELETE` 权限。
- **防篡改**：每日将当日记录的 Merkle 根签名归档；审计时可重算比对。不需要区块链。
- **留存**：默认取值 7 年（与预研报告转述的肯尼亚交易记录留存期对齐，【转述】），待法务确认研发证据是否适用同一期限。
- **访问**：研发与质量看护人读写各自范围；客户审计走只读导出；证据包按“产品版本 + 需求 ID 集合”导出。

## 3. 门禁引擎

### 3.1 规则定义方式【判断】

规则以声明式 YAML 存放在独立规则仓，走与代码相同的评审流程；修改规则仓本身就是高风险变更（R2）。

```yaml
rule_id: G-DEV-003
name: 资金路径禁止裸更新余额
stage: dev.pr
trigger: [pull_request.opened, pull_request.synchronize]
scope: { risk: [R3], paths: ["ledger/**"] }
check: { type: semgrep, config: rules/ledger-balance-update }
mode: block            # shadow | block
protects: [I-03]
owner: ledger-qe
promote: { min_runs: 100, max_false_positive: 0.02 }
exception: forbidden   # allowed | approver_required | forbidden
```

规则字段分四组：**何时**（stage、trigger）、**对谁**（scope：路径、风险级别、来源标签）、**查什么**（check：调用哪个工具、什么参数）、**怎么处置**（mode、exception、protects、owner）。每条规则必须写明保护的不变量；写不出不变量的规则只能是“建议级”，不得进入阻断态。

### 3.2 影子 / 阻断两态与晋级【判断】

| 状态 | 行为 | 进入条件 | 退出条件 |
|---|---|---|---|
| 影子（shadow） | 记录判定并评论，不阻断合入 | 规则合入规则仓 | 满足 `promote` 条件且反证通过 → 阻断 |
| 阻断（block） | 判定失败则合入不可达（分支保护必需检查） | 见下 | 误报率连续 2 周超过 `max_false_positive` 的 2 倍 → 自动降回影子并通知 owner |

晋级到阻断的条件（全部满足）：影子运行 ≥ 2 周且触发 ≥ `min_runs` 次；申诉后确认的误报率 ≤ `max_false_positive`（建议起点 ≤ 5%）；对注入样本反证拦截成功；owner 书面确认。Google Tricorder 对新检查设“有效误报率 < 10%”的准入门槛，是本阈值的参照【事实，教材】。资金路径的少数硬规则（DDL/DML 人工确认、资金路径 ≥ 2 名人类评审、Agent 批准不计人）可不经影子期直接阻断，因为它们判定确定、无统计误报。

### 3.3 误报率统计

| 项 | 定义 |
|---|---|
| 分子 | 触发后在申诉工单中被 owner 或第二人确认为误报的次数 |
| 分母 | 该规则在统计期内的触发总次数（不含 `error`） |
| 申诉时限 | 48 小时内处理；超时按“未确认”计，不计入分子 |
| 看板 | 按规则、owner、团队分列；同时展示触发量，避免小样本误判 |
| 反模式 | 以“关闭规则”代替“修规则”；把拦截率当作业绩 |

### 3.4 例外登记

| 字段 | 要求 |
|---|---|
| 对象 | 规则 ID + 具体变更/路径，不允许“全局关闭” |
| 理由与补偿控制 | 必填；补偿控制须可执行（如“改为人工双签”） |
| 批准 | 规则 owner + 质量看护人；客户侧要求由运营商批准的另行记录 |
| 到期 | 必填到期日（建议 ≤ 90 天），到期自动失效；续期重新批准 |
| 禁止例外 | `exception: forbidden` 的硬规则；不变量层不得例外 |

### 3.5 反证演练记录

每季度一次，对每条阻断态规则至少注入 1 个违规样本：删掉一条账务断言、让依赖不可达、提交含测试密钥的文件、构造一条绕过幂等键的重复扣款、把“返回 200”当作通过的空测试。记录 `falsification_id`、注入样本、预期拦截、实际结果、漏拦原因、修复提交与复测结果。指标：阻断态规则反证通过率 = 100%；漏拦规则在修复前标记为“未验证”，并在看板上与已验证规则区分。【归纳】该做法来自腾讯“判据要有反证”的公开整理（【转述】），预研报告已将其列为可直接借鉴机制。

### 3.6 执行位置与不可绕过性

判定结果必须回传到 Git 平台的必需状态检查（Required Status Checks），由平台拒绝合入，而不是靠流水线“红一下”。合并队列对目标分支重跑全部检查。紧急通道（break glass）只允许跳过非硬规则，跳过事件写入账本并在 48 小时内补审。【事实】Anthropic 公开了“破窗通道”与“合并队列针对 main 重跑”的做法（厂商自报，见 7.6）。

## 4. 与现有 CI/CD 的集成点

| 事件 / 阶段 | 集成点 | 动作 | 写入账本的证据 | 门禁 |
|---|---|---|---|---|
| PR/MR 打开与每次推送 | Git webhook → 风险分级器 | 按路径分类器与来源标签判定风险级别，决定本次需要的门禁集合 | `risk_classified`、`touch_fund_path` | 无需求 ID 或分级失败 → 阻断 |
| 本地 / 提交前 | pre-commit、pre-push 钩子 | 密钥扫描、lint、单测（快门禁） | 不写入，仅本地 | 本地阻断 |
| PR 流水线 | CI 阶段：构建 → 扫描 → 单测 | SAST、SCA、密钥扫描；单测 + 行/分支覆盖率 + 增量覆盖率；契约消费者验证 | `scan`、`test-report`、`gate-result` | 阻断态规则失败即红 |
| AI 评审 | PR 机器人 | 评审发现需带文件与行号；纯风格项不阻断 | `review`(agent) | 仅安全类可阻断 |
| 人类评审 | 分支保护 + CODEOWNERS | 资金路径 ≥ 2 名人类批准；批准绑定 commit（新提交使批准失效）；轮次上限 | `review`(human)、`approval_commit` | 硬规则 |
| 合入前（慢门禁） | 合并队列 / 合入前流水线 | 属性测试、变异测试（资金路径触发）、Testcontainers 集成测试、Schema 兼容校验 | `test-run` | 阻断 |
| 合入后构建 | CI 产物阶段 | 生成 SBOM、签名、provenance（in-toto attestation） | `artifact` | 签名失败则无制品 |
| 发布候选 | 制品仓库 | 镜像 digest 与 `change_id`、`requirement_id`、`pipeline_run_id` 关联 | `evidence_link`(artifact) | 缺证据不得成为候选 |

**制品与元数据关联**：在 OCI 注解和 attestation 中写入 `source_commit`、`change_id`、`requirement_id`、扫描报告哈希；`subject_digest` 使“哪次发布包含哪些变更与证据”可反向查询。【事实】in-toto attestation 以 `subject` + `predicateType` 描述制品与证明的关系（见来源）。

**失败即关闭（fail-closed）**：流水线结束未上报 `gate-result` 视为该门禁未通过；适配器超时、规则版本不可解析同样阻断。

**局点接口**：随产品版本交付的“规则包”（规则 + 阈值 + 评测集版本）以 OCI 制品形式发布，供局点侧执行；局点可加严、不可放宽。此接口与交付线对接，本文不展开。

## 5. 开源与通用工具候选

核实日期 2026-12-28，依据项目官网、包仓库或发行版记录。仅陈述维护状态与许可证，不评价优劣，不构成选型背书；版本号以核实当日所见为准，排期前应再核对一次。

| 类别 | 候选 | 许可证 | 维护状态（核实所见） | 在本设计中的位置 |
|---|---|---|---|---|
| 静态扫描（SAST） | SpotBugs | LGPL-2.1-or-later | 2026 年仍有 Eclipse 插件发布 | 开发 · PR 流水线 |
| | PMD | BSD-style | 7.30.0（2026-11-27） | 开发 · 规范类规则 |
| | Semgrep CLI（社区版） | LGPL 2.1 | 官方文档 2026-12 更新；规则需选开源许可 | 门禁引擎的自定义规则载体 |
| | Error Prone | Apache-2.0 | 2.53.0（2026-12） | 编译期检查 |
| | SonarQube Community Build | 核心 LGPL-3.0；语言分析器为 Sonar Source-Available License（2024-11-29 起） | Community Build 26.12 | 度量聚合；采用前需法务确认分析器许可 |
| SCA | OWASP Dependency-Check | Apache-2.0 | 13.0.0（2026-08-03） | 开发 · 依赖漏洞 |
| | Trivy | Apache-2.0 | 0.77.0（2026-12-01）；有隔离网文档 | 开发 · 镜像与文件系统扫描 |
| | OSV-Scanner | Apache-2.0 | 2.5.1（2026-08） | 开发 · SBOM 漏洞匹配 |
| | Renovate | AGPL-3.0 | 文档在维护 | 依赖更新；强著佐工许可需法务评估 |
| 密钥扫描 | Gitleaks | MIT | v8.30.1（2026-03-21） | 本地钩子 + PR 流水线 |
| | detect-secrets | Apache-2.0 | 1.5.0 | 基线式审计 |
| | TruffleHog | AGPL-3.0 | 3.60（2026-04） | 历史扫描；需法务评估 |
| 覆盖率 | JaCoCo | EPL-2.0 | 0.8.15（2026-04） | 单测覆盖率；只统计小测试 |
| 变异测试 | PIT | Apache-2.0 | 1.30.2（2026-11，据第三方索引） | 测试 · 资金核心门槛 |
| | Stryker（.NET/JS） | Apache-2.0 | 5.2.0（2026-11） | 其他语言备选 |
| 属性测试 | jqwik | EPL-2.0 | 1.8.4（2026-11-16） | 测试 · 不变量断言 |
| | fast-check | MIT | 5.0.1（2026-12） | JS/TS 备选 |
| | Hypothesis | 未复核 | 6.150.2（2026-01） | Python 备选 |
| 契约测试 | Pact JVM | Apache-2.0 | 4.7.7（2026-11） | 开发 · 消费者驱动契约 |
| | Schemathesis | MIT | 4.26.1（2026-12） | 测试 · OpenAPI 接口健壮性 |
| | Spring Cloud Contract | Apache-2.0 | **2026-07-06 迁入 spring-attic**，维护移交 Stubborn.sh | 若在用需评估迁移 |
| 测试环境隔离 | Testcontainers | MIT | 2.0.5（2026-04） | 集成测试一次性依赖 |
| | vcluster | Apache-2.0 | v0.38.1（2026-12） | 每 PR 独立虚拟集群 |
| | kind | Apache-2.0 | 0.33.0（2026-08） | 本地 K8s 验证 |
| 策略校验 | Conftest（OPA） | Apache-2.0 | 0.71.1（2026-10） | 配置与清单策略门禁 |
| 制品与证明 | cosign | Apache-2.0 | v2.6.6（2026-12） | 签名与 attestation |
| | Syft | Apache-2.0 | 1.44.0（2026-05） | SBOM（CycloneDX 1.7 已发布） |
| 测试报告与度量聚合 | ReportPortal | Apache-2.0 | 5.15.x；**Quality Gates 为付费功能** | 测试结果聚合 |
| | Allure Report | Apache-2.0 | 3 已发布 | 报告 |
| | Grafana OSS | AGPLv3 | 13.3.1（2026-11-10） | 看板；需法务评估 |
| 漏洞与 SBOM 管理 | OWASP Dependency-Track | Apache-2.0 | v5 | SBOM 库存与策略 |

其他语言备选：PMD、Semgrep、Trivy 覆盖多语言；Python 可配 Hypothesis，JS/TS 可配 fast-check 与 Stryker。

## 6. 平台建设优先级：MVP → 第二阶段

| 能力 | MVP（Q1–Q2） | 第二阶段（Q3–Q4） | 验收口径 |
|---|---|---|---|
| 证据账本 | `evidence_link` + 需求/变更/门禁结果三类实体；追加式表 | 全部实体；哈希锚定归档；审计导出 | 任一需求 ID 可导出完整链 |
| 门禁引擎 | 规则仓、影子/阻断、Git 必需检查回传 | 例外与反证管理界面；自动降级 | 阻断态规则 100% 经反证 |
| 风险分级器 | 路径分类器 + 来源标签 | 依赖图影响分析，决定慢门禁集合 | 分级失败率 = 0（失败即阻断） |
| 扫描集成 | SAST、SCA、密钥三类接入 PR 流水线 | 增量扫描、基线对比、SLA 看板 | 高危发现 100% 有处置记录 |
| 溯源采集 | PR 模板自报 + 一种工具遥测交叉校验 | 多工具遥测；trace 入账本 | PR 溯源覆盖率 ≥ 95% |
| 独立验证 | 评估凭据与实现 Agent 隔离 | 独立验证流水线按风险级别自动触发 | R3 变更 100% 经独立验证 |
| 度量看板 | 度量字典 v1，手工/半自动汇总 | 自动汇总，按风险级别分列 | 第 7.4 节指标全部可查 |
| 局点接口 | 规则包格式定义 | 规则包随版本发布 | 与交付线联调一次 |

MVP 刻意不做：知识图谱、风险评分模型、自治审批 0 人通道。它们分别需要追溯数据、历史事故数据与零逃逸记录作前提，与预研报告“暂缓/裁剪”结论一致。

## 7. 2027 年度路线图草案

### 7.1 原则

1. **先建闸**：确定性门禁与是否使用 AI 无关，先于一切 AI 治理工作。
2. **再治 AI 产出**：溯源标注、执行与评估隔离、AI 评审从低风险目录起步。
3. **再补证据链与平台**：账本 MVP 在 Q1 就启动（门禁需要它落证据），Q3 做全贯通与平台化。
4. **最后扩大 Agent 试点自治**：每次升级以“连续零资金类逃逸 + 反证有效 + 回滚演练通过”为条件，不按时间表升级。

### 7.2 四季度路线图

| 季度 | 目标 | 关键交付物 | 里程碑 | 前置依赖 | 度量目标（建议起点） | 角色 / 资源 | 主要风险与应对 |
|---|---|---|---|---|---|---|---|
| **Q1** | 建闸：确定性门禁上线并证明拦得住 | 风险分级规则 v1 与路径分类器；门禁引擎 MVP；规则仓 v1（硬规则直接阻断，其余影子）；CI 必过项清单；资金路径 CODEOWNERS；证据账本 MVP；两份基线报告 | M1（第 6 周）硬规则阻断生效；M2（第 12 周）首轮反证通过 | 质量看护人到岗；试点范围确定 | 硬规则反证通过率 100%；PR 关联需求 ID 比例 ≥ 90%；门禁结果入账率 100% | 平台 2–3 人；质量看护人 1；每团队门禁 owner（兼职）；安全 1；DBA 1 | 误拦引发抵触 → 硬规则限定为确定性判定，其余先影子；基线数据不可得 → 先用 4 周前瞻采样 |
| **Q2** | 治 AI 产出：溯源、独立验证、AI 评审 | AI 使用政策 v1；PR 溯源标注 + 遥测交叉校验；独立验证流水线；AI 评审在 R0/R1 目录由影子转阻断；属性测试与变异得分门槛（资金核心）；评测集 v1；Agent 护栏（预算/熔断/沙箱/人工 Gate） | M3（第 8 周）R0/R1 AI 评审阻断；M4（第 12 周）R3 变更 100% 经独立验证 | Q1 分级与账本；Agent 平台可提供 trace | PR 溯源覆盖率 ≥ 95%；门禁误拦率 ≤ 5%；资金核心变异得分建立基线；AI 代码缺陷密度不高于人工基线（观察） | 平台 2–3 人；安全；测试工具 1；业务/风险签认人 | 验证税上升 → 按风险级别分级验证；AI 自证 → 评估侧独立模型与凭据 |
| **Q3** | 补证据链与平台：全链贯通、可审计 | 证据链贯通到用例、缺陷、制品；SBOM/签名/provenance 关联；度量看板；例外与反证管理平台化；客户审计导出 v1；规则包随版本发布；推广到 2–3 个局点的研发流程 | M5（第 10 周）按需求 ID 导出证据包；M6（第 12 周）首次客户审计预演 | Q2 溯源数据；制品仓库支持 attestation | 证据完整度 100%；阻断态规则反证覆盖率 100%；例外 100% 有到期日；SBOM 覆盖率 100% | 平台 3 人；交付线接口人；法务 | 证据补录造假 → 账本追加式 + 禁止回填时间戳；多局点差异 → 规则包中心发布、局点只加严 |
| **Q4** | 扩大 Agent 试点自治，以证据为条件 | R0/R1 自治升级评审；R2 试点 L3；M-Pesa 研发侧接入影子门禁（只读）；年度审计演练；成熟度自评；2028 规划 | M7（第 6 周）首次自治升级决议；M8（第 12 周）审计演练通过 | Q3 证据链与看板；连续 2 个季度零资金类逃逸记录 | 资金类逃逸 P0 = 0；变更失败率不劣化；升级后 30 天回看无回退率上升 | 质量看护人；治理委员会；内部审计 | 自治升级过快 → 未达条件即不升级；度量博弈 → 产量指标与代价指标成对呈现 |

### 7.3 前 90 天按周启动清单（W1 = 2027-01-04 起）

| 周 | 目标 | 交付物 |
|---|---|---|
| W1 | 立项：任命质量看护人，确定试点团队（1–2 个，含资金核心所在团队） | 章程、RACI v1 |
| W2 | 盘点：AI 工具与 Agent 使用、现有门禁、CI/CD 与 Git 平台能力、工具许可证 | 资产清单、门禁清单、平台适配方案 |
| W3 | 风险分级：目录白名单、R0–R6 定义、路径分类器 | 分级规则 v1、CODEOWNERS 变更 |
| W4 | 硬规则上线：资金路径 ≥ 2 名人类评审、批准绑定 commit、DDL/账务配置人工确认 | 分支保护配置、账本首批记录 |
| W5 | 账本 MVP：`evidence_link` 表、适配器（Git + CI） | 需求 → 变更 → 门禁结果可查 |
| W6 | 门禁引擎 MVP：规则仓、影子态执行、结果回传 Git | 规则仓 v1、首个影子规则；里程碑 M1 |
| W7 | 扫描接入：SAST、SCA、密钥扫描以影子态进入 PR 流水线 | 扫描报告入账本 |
| W8 | 基线（一）：资金安全基线与交付基线 | 两份基线报告 |
| W9 | 首轮反证：对硬规则与影子规则注入违规样本 | 反证记录 v1 |
| W10 | 溯源预研：PR 模板“AI 参与度”字段与工具遥测对齐方案 | 字段规范 |
| W11 | 误报申诉通道与例外登记流程 | 流程 v1、工单模板 |
| W12 | 首批影子规则晋级评审；影子运行 2 周总结 | 晋级决议；里程碑 M2 |
| W13 | 复盘：成熟度自评、路线图校准 | 复盘报告、路线图 v2 |

### 7.4 年度成功标准（年底可检验）

1. 资金路径变更 100% 有 ≥ 2 名人类批准，批准绑定到合入的 commit；Agent 批准计数为 0。
2. 所有阻断态门禁规则在最近一次季度反证中拦截成功，反证记录可在账本查询。
3. 任一需求 ID 可从账本导出“需求 → Spec → 变更 → 评审 → 测试 → 缺陷 → 制品”的完整证据包。
4. 发布候选制品 100% 带 SBOM、签名、provenance，并可反查到变更 ID 与需求 ID。
5. PR 溯源覆盖率 ≥ 95%，且自报与工具遥测的不一致率有统计并逐季下降。
6. 门禁误拦率 ≤ 5%，申诉 48 小时内处理率 ≥ 90%。
7. 所有例外登记 100% 有批准人与到期日，无过期未处理的例外。
8. 资金类逃逸缺陷 P0 = 0；每起 P0/P1 事故产出至少一条用例或规则更新。
9. 每次自治升级都有对应的证据记录与治理委员会决议；年内无“按时间表升级”。
10. 年度审计演练通过：客户审计方提出的抽样证据请求在 1 个工作日内响应。

### 7.5 其他设计线工作项的排期建议

供整合时对齐；季度为建议值，依赖本线的项已注明。

| 工作项 | 所属线 | 建议季度 | 与本线的依赖 |
|---|---|---|---|
| 需求模板机器校验、AC 可测化、不变量声明字段 | 需求设计 | Q1 | 使用本线 `Requirement` 字段定义 |
| 高风险需求具名批准 | 需求设计 | Q1 | 批准写入账本 `signed_by` |
| 资金路径白名单、DDL/账务配置人工确认 | 开发 | Q1 | 本线硬规则 G-DEV 系列 |
| 设计即机器可读契约（接口、状态机、错误码） | 需求设计 | Q2 | 契约测试与 Schema 校验消费 |
| PR 溯源模板、Pre-PR、评审轮次上限 | 开发 | Q2 | 本线溯源采集与账本 `Change` 字段 |
| 独立验证 Agent、执行与评估隔离 | 开发 | Q2 | 本线独立验证流水线 |
| 不变量断言与必测清单、flaky 治理 | 测试 | Q1–Q2 | 结果写入 `TestRun.covers_invariants` |
| 属性测试、变异得分门槛、契约测试 | 测试 | Q2 | 本线慢门禁集成点 |
| 评测集 v1 与业务签认 | 测试 | Q2 | `TestRun.dataset_version` |
| 评测集红队常态化、逃逸缺陷回流 | 测试 | Q3–Q4 | 缺陷与用例关联入账本 |
| Agent 技能/模板准入登记 | 开发 | Q3 | 账本 `AgentTrace.skill_ref` |
| 架构规则进入 AI 编码规则库 | 需求设计 | Q3 | 规则仓统一管理 |
| 质量看护人任命、RACI、度量字典 v1 | 体系 | Q1 | 本线看板数据源 |
| 治理委员会成立、例外政策 | 体系 | Q2 | 本线例外登记流程 |
| 自治升降规则、客户审计证据包目录 | 体系 | Q3 | 本线审计导出 |
| 自治升级评审、年度审计演练、成熟度复评 | 体系 | Q4 | 本线年度成功标准 |

### 7.6 对标：先严后松、按证据放开

| 机构 | 公开做法 | 对本路线图的对应 | 证据性质 |
|---|---|---|---|
| Anthropic | 按变更本身的风险分级决定 0/1/2 人审批；高风险区域始终要人；用过去 12 个月的事故、回退等结果回放校准后再放宽；每日外环监控，指标恶化自动收紧 | Q1 先写死资金路径人工评审；Q4 才评审自治升级；门禁上线前用历史事故回放 | 厂商自报（[博文 2026-10](https://claude.dev/blog/solving-code-review-at-anthropic/)、[博文 2026-12](https://claude.dev/blog/our-prs-doubled-every-45-days/)） |
| Meta | RADAR 以资格门排除 SOX 范围代码进入自动通道；每个运行簿需 60 天回看零生产事故才可自动合入；阈值按组织配置逐步放宽 | 资金路径永不进入自动放行；Agent 技能按“有事故即禁用”准入 | 论文，观察性（[RADAR](https://ar5iv.labs.arxiv.org/html/2605.30208)） |
| Google | Tricorder 新检查须满足“有效误报率 < 10%”才上线；用户“Not useful”反馈决定分析器去留 | 影子态晋级门槛与误报申诉通道 | 教材（[SWE at Google 第 20 章](https://abseil.io/resources/swe-book/html/ch20.html)） |
| 腾讯 | 门禁绑定状态转换、系统判断不可绕过；判据须反证；快/慢门禁 | 硬规则直连分支保护；季度反证；PR 快门禁 + 合并队列慢门禁 | 转述（[公开整理稿](https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md)） |
| AWS | Greenlight 把经自动推理证明的规则部署到 Agent 之外的执行引擎 | 门禁规则与判定放在 Agent 不可修改的规则仓与 CI 中 | 官方新闻稿，预览阶段（[About Amazon](https://www.aboutamazon.com/news/aws/aws-greenlight-automated-reasoning-ai-agents)） |

## 8. 待确认 / 开放问题

| # | 事项 | 影响 |
|---|---|---|
| 1 | 实际语言栈、JDK 版本、构建工具与多语言占比 | 决定工具候选的取舍 |
| 2 | 现有 CI/CD 与 Git 平台是否支持必需状态检查、批准失效、合并队列 | 决定 3.6 节能否直接落地 |
| 3 | 需求管理工具及其 API；需求 ID 在 PR 中的现状 | 决定溯源采集方式 |
| 4 | 现有扫描/覆盖率工具与许可证，是否已采购商业产品 | 避免重复建设；许可证合规 |
| 5 | 制品仓库是否支持 attestation；离线局点的规则包分发路径 | 影响 Q3 交付 |
| 6 | 研发证据留存期是否适用 7 年；客户合同是否另有约定 | 账本留存策略 |
| 7 | 平台团队编制（本文假设 2–3 人）与预算 | 直接决定 MVP 范围 |
| 8 | Spring Cloud Contract 迁移到 Stubborn.sh 后的许可与维护状态 | 若在用需 Q1 评估 |
| 9 | 强著佐工许可证（AGPL）工具在内部 CI 使用的合规口径 | Renovate、TruffleHog、Grafana |
| 10 | 试点团队名单；M-Pesa 研发侧接入的审批要求 | 影响 Q4 里程碑 |

## 来源

- [Semgrep Community Edition in CI（许可证说明）](https://docs.semgrep.dev/deployment/oss-deployment) —— 官方文档
- [PMD 官网（7.30.0）](https://pmd.github.io/) —— 官方网站
- [SpotBugs Eclipse 插件页](https://marketplace.eclipse.org/comment/4866) —— 插件市场；[Homebrew formulae：spotbugs](https://formulae.brew.sh/formula/spotbugs) —— 许可证
- [OWASP Dependency-Check](https://owasp.org/projects/dependency-check) —— 官方项目页
- [Trivy CHANGELOG（0.77.0）](https://github.com/aquasecurity/trivy/blob/f698ead619065499739c2ee71d6dd648e958ff37/CHANGELOG.md) —— 项目仓库
- [Maven Central：dependency-check-core](https://central.sonatype.com/artifact/org.owasp/dependency-check-core/versions) —— 包仓库
- [Gitleaks v8.30.1 发布记录](https://newreleases.io/project/github/gitleaks/gitleaks/release/v8.30.1) —— 第三方索引
- [Debian 版权审查：trufflehog 3.60.0](https://dfsg-new-queue.debian.org/reviews/trufflehog/3.60.0-1/c4e5e0bd) —— 发行版记录
- [Fedora 包：python3-detect-secrets](https://packages.fedoraproject.org/pkgs/python-detect-secrets/python3-detect-secrets/) —— 发行版记录
- [JaCoCo](https://www.jacoco.org/jacoco/trunk/) —— 官方网站
- [PIT 条目（CheckOps）](https://checkops.com/tools/pitest) —— 第三方索引
- [deps.dev：jqwik-engine 1.8.4](https://deps.dev/maven/net.jqwik%3ajqwik-engine/1.8.4) —— 包索引
- [ecosyste.ms：fast-check](https://packages.ecosyste.ms/registries/npmjs.org/packages/fast-check) —— 包索引
- [FreeBSD ports：py-hypothesis 6.150.2](https://lists.freebsd.org/archives/dev-commits-ports-all/2026-January/190414.html) —— 发行版记录
- [ecosyste.ms：stryker（NuGet）](https://packages.ecosyste.ms/registries/nuget.org/packages/stryker) —— 包索引
- [pact-foundation/pact-jvm](https://awesome.ecosyste.ms/projects/github.com%2Fpact-foundation%2Fpact-jvm) —— 包索引
- [Snyk 包页：schemathesis](https://security.snyk.io/package/pip/schemathesis) —— 第三方索引
- [spring-attic/spring-cloud-contract](https://github.com/spring-attic/spring-cloud-contract)；[Spring 博文：迁移至 Stubborn.sh](https://spring.io/blog/2026/07/06/spring-cloud-contract-transition-to-stubbornsh) —— 官方公告
- [FOSSA：org.testcontainers:testcontainers](https://fossa.com/packages/maven/org.testcontainers--testcontainers) —— 许可证索引
- [ecosyste.ms：loft-sh/vcluster](https://packages.ecosyste.ms/registries/proxy.golang.org/packages/github.com%2Floft-sh%2Fvcluster) —— 包索引
- [Arch Linux：kind 0.33.0](https://archlinux.org/packages/extra-testing/x86_64/kind/) —— 发行版记录
- [openxlings/xim-pkgindex PR #1911（Conftest 0.71.1 许可证核对）](https://github.com/openxlings/xim-pkgindex/pull/1911) —— 第三方核对
- [ecosyste.ms：sigstore/cosign v2](https://packages.ecosyste.ms/registries/proxy.golang.org/packages/github.com%2Fsigstore%2Fcosign%2Fv2) —— 包索引
- [Arch Linux：syft 1.44.0](https://archlinux.org/packages/extra/x86_64/syft/) —— 发行版记录
- [ReportPortal 文档](https://reportportal.io/docs/) —— 官方文档（许可与付费功能说明）
- [Allure Report 3 文档](https://allurereport.org/docs/v3/) —— 官方文档
- [OWASP Dependency-Track](https://owasp.org/projects/dependency-track) —— 官方项目页
- [SonarSource 开源说明](https://www.sonarsource.com/open-source/) —— 厂商页面；[licenseware：SonarQube Community Build 许可](https://wiki.licenseware.io/wiki/sonarqube-community-build-and-ide-licences/) —— 第三方梳理
- [GitLab 文档：Approval rules](https://gitlab.com/gitlab-org/gitlab-foss/-/blob/eef0c0977bdd2bad03fa23ca151597d0f2cd22a4/doc/user/project/merge_requests/approvals/rules.md) —— 官方文档
- [Grafana 下载页（OSS 13.3.1）](https://grafana.com/grafana/download?edition=oss) —— 官方页面
- [Mend Renovate 文档（许可证）](https://docs.renovatebot.com/) —— 官方文档
- [Arch Linux：osv-scanner 2.5.1](https://archlinux.org/packages/extra/x86_64/osv-scanner/) —— 发行版记录
- [ecosyste.ms：error_prone_docgen 2.53.0](https://packages.ecosyste.ms/registries/repo1.maven.org/packages/com.google.errorprone:error_prone_docgen) —— 包索引
- [Sonatype：checkstyle 版本与许可](https://guide.sonatype.com/component/maven/com.puppycrawl.tools%3Acheckstyle/13.4.1/versions) —— 包索引
- [CycloneDX 1.6–1.7 说明](https://safeguard.sh/resources/blog/cyclonedx-versions-explained-1-0-to-1-7-and-ecma-424) —— 第三方说明
- [SLSA 规范：provenance](https://slsa.dev/spec/v1.2-rc2/zonepage) —— 标准
- [Anthropic：How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic/) —— 官方博客（自报）
- [Anthropic：Our PRs doubled every 45 days](https://claude.dev/blog/our-prs-doubled-every-45-days/) —— 官方博客（自报）
- [Meta RADAR 论文](https://ar5iv.labs.arxiv.org/html/2605.30208) —— 论文（观察性）
- [Software Engineering at Google 第 20 章](https://abseil.io/resources/swe-book/html/ch20.html) —— 教材
- [腾讯 Harness Engineering 探索（公开整理稿）](https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md) —— 转述
- [AWS Greenlight 新闻稿](https://www.aboutamazon.com/news/aws/aws-greenlight-automated-reasoning-ai-agents) —— 官方新闻稿（预览阶段）
- 内部材料：`MobileMoney钱包系统质量围栏体系预研报告.md` 第 5.2、5.5、6.2、6.5、7、8 章；`mm-research/01-cn-vendors.md`、`02-global-vendors.md`、`05-cloud-native-multisite.md`、`06-ai-governance.md`
