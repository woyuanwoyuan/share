# IM-05 体系运行、度量与推广落地设计

> 设计线：IM-05 体系运行、度量与推广落地措施 ｜ 日期 2026-12-28 ｜ 状态：工程设计稿
> 范围：把 `2027研发阶段质量看护规划与设计.md` 第 7、8 章与 `rd-2027/04` 的体系设计落成可执行的规则仓、表单、SQL、看板、会议模板、演练手册、角色任命、培训与日历。输入的 37 条门禁 = 规划 7.1 节“33 条 + 4 条补充”。所有阈值为**建议起点，需用 2027 Q1 基线校准**。

## 0. 一页摘要

| # | 措施 | 工具 | 实施成本（估计） | 优先级 |
|---|---|---|---|---|
| 1 | 规则仓与 37 条门禁登记、规则变更评审 | Git 规则仓 + JSON Schema 校验 + CI | 6 人日 + 每条规则 0.5 人日填写 | P0 |
| 2 | 例外登记、批准矩阵、到期自动化、季度复盘 | 证据账本表 + Jira 自动化（或 CI 定时任务兜底） | 5 人日 | P0 |
| 3 | 12 项核心指标的数据源、SQL、刷新与快照 | PostgreSQL 账本 + 投影表 + 定时任务 | 8 人日 | P0 |
| 4 | 管理层看板与团队看板 | Grafana OSS（AGPLv3，需法务确认） | 4 人日 | P1 |
| 5 | 缺陷逃逸分析流程与 P0/P1 回流登记 | 缺陷库字段 + 逃逸行动表 + 会议模板 | 3 人日 + 每周 1 小时 | P0 |
| 6 | 季度反证演练手册 | 规则仓样本库 + 反证记录表 | 4 人日 + 每季 2 人日 | P0 |
| 7 | 角色任命、质量委员会章程、议程模板 | Markdown 模板 + 工单系统决议登记 | 2 人日 | P0 |
| 8 | 培训大纲与分批推广清单 | 课程表 + 考核 + 进入/退出条件 | 每门课 2 人日开发 + 授课 | P1 |
| 9 | 年度运行日历 | 日历表 + 定时提醒 | 1 人日 | P1 |

依赖：证据账本 MVP（平台线，Q1 W5）与 Git 平台的必需状态检查能力（W2 盘点）。未核实事项见第 11 节。

## 1. 规则仓与门禁登记

### 1.1 做什么与怎么做

把 37 条门禁从文档搬进一个随 Git 管理的规则仓，每条规则一个 YAML 文件，目录表由脚本生成并经 CI 校验；规则变更走固定评审流程。修改规则仓本身是 R2 变更。

| 步骤 | 内容 | 责任人 | 产物 |
|---|---|---|---|
| 1 | 建仓 `quality-rules`，写入 `CODEOWNERS`（`catalog/**` 与 `rules/**` 归 QG，`thresholds/**` 加架构师） | QG | 仓库与保护分支 |
| 2 | 按 1.3 模板为 37 条门禁各建一个规则文件；先填 2027 Q1 已阻断的 13 条 | 各门禁 owner 填写，QG 审核 | `rules/**/*.yaml` |
| 3 | 运行 `scripts/build_catalog.py` 生成 `catalog/gates.yaml` 与 `catalog/CHANGELOG.md` | QG | 目录表 |
| 4 | CI 校验：Schema 校验、ID 唯一、`protects` 非空（阻断态）、目录与规则文件一致 | CI | 校验报告 |
| 5 | 门禁引擎按 `catalog/gates.yaml` 的 `mode` 加载；影子/阻断切换只改 `mode` 与 `mode_history` | QG | 规则版本发布（Git tag `v2027.03.1`） |

### 1.2 目录结构

```
quality-rules/
├── README.md                       # 登记规范、变更流程、字段说明
├── CODEOWNERS
├── catalog/
│   ├── gates.yaml                  # 37 条门禁登记表（脚本生成，禁止手改）
│   ├── gates.schema.json           # 登记表 JSON Schema
│   └── CHANGELOG.md                # 变更历史（脚本生成）
├── rules/
│   ├── requirement/req-01.yaml … req-07.yaml
│   ├── design/dsn-01.yaml … dsn-08.yaml
│   ├── development/dev-01.yaml … dev-10.yaml
│   └── testing/tst-01.yaml … tst-12.yaml
├── classifiers/path-classifier.yaml # 目录 → 风险级别映射（R2 变更）
├── thresholds/thresholds.yaml      # 覆盖率、变异得分、flaky 率等数值
├── samples/                        # 反证注入样本（第 6 节）
│   ├── dev-03-dismiss-approval.sh
│   └── tst-02-remove-assertion.patch
├── scripts/
│   ├── build_catalog.py
│   └── validate_rules.py
├── dashboards/                     # 看板 JSON（第 4 节）
└── .github/workflows/validate.yml  # 或 .gitlab-ci.yml
```

### 1.3 规则文件模板与登记表字段

每条规则一个文件；下例为需求-01，可直接复制修改。

```yaml
rule_id: REQ-01
title: 需求模板机器校验（DoR）
aliases: [G-R01, G-R1]
stage: requirement                 # requirement | design | development | testing | system
state_transition: draft -> in_design
applies_to:
  risk_levels: [R1, R2, R3, R4, R5, R6]   # R0 免
  paths: []
criterion:
  all_required_fields_present: true
  ac_format: "WHEN -> THEN 系统 SHALL"
  min_exception_ac: 1
evidence:
  type: gate-result
  producer: req-lint
  uri_pattern: "s3://q-evidence/req/{requirement_id}/req-lint.json"
owner:
  role: PO
  team: product
  backup: PO-2
exception:
  policy: approver_required       # forbidden | approver_required
  level: 1                        # 1 | 2 | 3（见第 2 节批准矩阵）
  max_days: 90
  compensating_controls: [manual_ac_review_by_qa]
mode: block                       # shadow | block | retired
mode_history:
  - {mode: shadow, since: 2027-01-11}
  - {mode: block,  since: 2027-04-03, decision: QC-2027-07}
protects: []                      # 保护的不变量编号；为空的规则只能是建议级
promote: {min_runs: 100, min_weeks: 2, max_false_positive_rate: 0.05}
check:
  type: cli
  command: "req-lint --spec {spec_uri} --format json"
status: active                    # active | deprecated | retired
version: 3
changelog:
  - {version: 3, date: 2027-04-03, author: qg-zhang, summary: "影子→阻断", pr: "quality-rules!128"}
```

登记表字段（与任务要求一一对应）：

| 字段 | YAML 路径 | 必填 | 说明 |
|---|---|---|---|
| 规则 ID | `rule_id` | 是 | `REQ/DSN/DEV/TST-NN`；`aliases` 保留原编号便于追溯 |
| 阶段 | `stage` + `state_transition` | 是 | 门禁绑定一个状态转换 |
| 判据 | `criterion` | 是 | 机器可判定；人工门禁写“清单逐项结论” |
| 证据 | `evidence` | 是 | 证据类型、生产者、URI 模式；无证据视为未通过 |
| owner | `owner` | 是 | 角色与备份人；`catalog` 中展开为具名 |
| 风险级别 | `applies_to.risk_levels` | 是 | R0–R6 多选 |
| 例外策略 | `exception.policy` / `level` / `max_days` | 是 | `forbidden` 时 `level` 必须为空 |
| 生效状态 | `mode` + `mode_history` + `status` | 是 | 影子/阻断/退役；每次切换记录决议编号 |
| 变更历史 | `version` + `changelog` | 是 | 版本号、日期、作者、摘要、PR |

### 1.4 37 条门禁登记总表

Owner 缩写：PO 产品负责人｜TL 研发团队负责人｜QA 测试负责人｜ARCH 架构师｜SEC 安全｜DPO 数据保护｜DBA 数据库管理员｜ACCT 账务负责人｜QG 质量看护人。例外：✕ 不允许；①②③ 批准级别。生效列为 2027 年目标状态，取自规划 7.1 节。

| 统一编号 | 文件 | 门禁 | Owner | 风险级别 | 例外 | 2027 生效 |
|---|---|---|---|---|---|---|
| 需求-01 | req-01 | 需求模板机器校验 | PO | 全部（R0 免） | ① | Q1 影子 → Q2 阻断 |
| 需求-02 | req-02 | 不变量声明 | PO + ARCH | R2+ | ✕ | Q1 影子 → Q2 阻断 |
| 需求-03 | req-03 | 变更风险定级 | 作者（QG 抽检） | 全部 | ✕ | Q1 阻断 |
| 需求-04 | req-04 | 高风险需求具名批准 | PO + ACCT | R2–R5 | ✕ | Q1 阻断 |
| 需求-05 | req-05 | AI 功能登记 | PO + DPO | R6 | ② | Q2 影子 → Q3 阻断 |
| 需求-06 | req-06 | 数据驻留影响评估 | DPO | R1+ 涉数据 | ② | Q2 影子 → Q3 阻断 |
| 需求-07 | req-07 | 需求变更控制 | PO | 全部 | ✕ | Q1 人工 → Q3 自动 |
| 设计-01 | dsn-01 | 状态机与幂等设计 | ARCH | R3；R2 涉状态 | ✕ | Q1 影子 → Q2 阻断 |
| 设计-02 | dsn-02 | 机器可读契约 | TL | R1–R3 | ① | Q2 影子 → Q3 阻断 |
| 设计-03 | dsn-03 | 资金不变量设计检查 | ARCH | R2+ | ✕ | Q1 人工 → Q3 工具辅助 |
| 设计-04 | dsn-04 | 威胁建模 | SEC | R2+ | ② | Q2 影子 → Q3 阻断 |
| 设计-05 | dsn-05 | 架构规则检查 | ARCH | R2+ | ✕ | Q2 影子 → Q3 阻断 |
| 设计-06 | dsn-06 | 数据库变更设计 | DBA + TL | R4 | ✕ | Q1 阻断 |
| 设计-07 | dsn-07 | NFR 可测化 | ARCH | R1+ | ① | Q2 影子 → Q3 阻断 |
| 设计-08 | dsn-08 | 守护例外 | ARCH | — | — | Q3 |
| 开发-01 | dev-01 | PR 溯源标注 | 作者（TL 复核） | 全部 | ✕ | Q1 影子 → Q2 阻断 |
| 开发-02 | dev-02 | 资金路径评审 | TL | R3、R4 | ✕ | Q1 阻断 |
| 开发-03 | dev-03 | 批准绑定 commit | TL | 全部 | ✕ | Q1 阻断 |
| 开发-04 | dev-04 | 安全扫描与 SBOM | SEC | R1+ | ①（高危修复 ≤30 天） | Q1 阻断（SBOM Q3） |
| 开发-05 | dev-05 | 裸更新余额扫描 | ARCH | R2+ | ✕ | Q2 影子 → Q3 阻断 |
| 开发-06 | dev-06 | AI 评审与 Critical 人审 | TL | R1+ | ✕ | Q2 影子 → Q3 阻断 |
| 开发-07 | dev-07 | 执行与评估隔离 | QG（TL 执行） | R3、R6 | ✕ | Q3 影子 → Q4 阻断 |
| 开发-08 | dev-08 | 数据库与账务配置人工确认 | DBA | R4、R5 | ✕ | Q1 阻断 |
| 开发-09 | dev-09 | 快门禁与慢门禁 | TL | R1+ | ①（覆盖率 ≤1 迭代） | Q1 快 → Q2 慢 |
| 开发-10 | dev-10 | Agent 权限与护栏 | SEC + QG | R3–R6 | ✕ | Q3 影子 → Q4 阻断 |
| 测试-01 | tst-01 | 提测准入与测试设计 | QA | R1+ | ① | Q1 阻断 |
| 测试-02 | tst-02 | 必选不变量断言 | QA + ACCT | R3、R4 | ✕ | Q1 影子 → Q2 阻断 |
| 测试-03 | tst-03 | 幂等与并发重放 | QA | R3；R2 涉限额 | ✕ | Q1 影子 → Q2 阻断 |
| 测试-04 | tst-04 | 契约测试 | QA | R1–R3 | ① | Q2 影子 → Q3 阻断 |
| 测试-05 | tst-05 | 变异得分门槛 | QA | R3、R4 | ②（≤1 季度） | Q2 影子 → Q4 阻断 |
| 测试-06 | tst-06 | 影子账逐笔比对 | QA + ACCT | R3、R4 | ✕ | Q3 影子 → Q4 阻断 |
| 测试-07 | tst-07 | flaky 治理 | QA | R1+ | ✕ | Q2 影子 → Q3 阻断 |
| 测试-08 | tst-08 | 容量与故障演练 | QA + TL | R2+（每季度） | ② | Q3 影子 → Q4 阻断 |
| 测试-09 | tst-09 | AI 功能评测集 | QA | R6 | ✕（高风险用例） | Q3 影子 → Q4 阻断 |
| 测试-10 | tst-10 | 门禁反证 | QG | 体系级 | ✕ | Q1 硬规则起，每季度 |
| 测试-11 | tst-11 | 迁移三等式测试 | DBA | R4 | ✕ | Q1 |
| 测试-12 | tst-12 | 测试证据包 | QG | 全部 | ✕ | Q1 模板 → Q4 一键导出 |

其中 21 条 `exception.policy: forbidden`（保护必选不变量的门禁与溯源、定级、批准绑定、资金路径评审、人工确认等“证据与责任”类门禁），16 条允许有期限例外。

### 1.5 工具与配置：Schema 与 CI 校验

`catalog/gates.schema.json`（示意，关键字段）：

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "GateCatalogEntry",
  "type": "object",
  "required": ["rule_id", "title", "stage", "state_transition", "applies_to",
               "criterion", "evidence", "owner", "exception", "mode", "status", "version"],
  "properties": {
    "rule_id":    { "type": "string", "pattern": "^(REQ|DSN|DEV|TST)-[0-9]{2}$" },
    "stage":      { "enum": ["requirement", "design", "development", "testing", "system"] },
    "applies_to": { "type": "object",
                    "required": ["risk_levels"],
                    "properties": { "risk_levels": { "type": "array", "items": { "enum": ["R0","R1","R2","R3","R4","R5","R6"] } } } },
    "exception":  { "type": "object", "required": ["policy"],
                    "properties": { "policy": { "enum": ["forbidden", "approver_required"] } },
                    "if":   { "properties": { "policy": { "const": "approver_required" } } },
                    "then":  { "required": ["level", "max_days"] } },
    "mode":       { "enum": ["shadow", "block", "retired"] },
    "protects":   { "type": "array", "items": { "type": "string" } }
  }
}
```

CI 校验（GitHub Actions 版；GitLab 版把 `run:` 段落原样放入 `.gitlab-ci.yml` 的 `script:`）：

```yaml
name: validate-rules
on: { pull_request: { paths: ["rules/**", "catalog/**", "thresholds/**"] } }
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12" }
      - run: pip install jsonschema pyyaml
      - run: python scripts/validate_rules.py --schema catalog/gates.schema.json rules/
      - run: python scripts/build_catalog.py --check   # 目录与规则文件不一致则失败
```

`validate_rules.py` 的判定规则：ID 唯一；`mode: block` 必须有非空 `protects` 或 `criterion.human_checklist`；`exception.policy: approver_required` 必须有 `compensating_controls`；`promote` 仅影子态必填。

### 1.6 数据或接口

规则仓对外只暴露两个产物：① `catalog/gates.yaml`（门禁引擎按 `mode` 加载）；② Git tag 对应的规则版本号，写入 `gate_result.rule_version`。门禁引擎读取时机：流水线启动时拉取目标分支的 `catalog/gates.yaml`，解析失败即按失败关闭（fail-closed）。

### 1.7 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 登记完整率 = 字段齐全的规则数 / 37 = 100%（建议起点）；Q1 末 37 条全部有 owner 与证据字段；`mode: block` 的规则 100% 有 `protects` 或人工清单 |
| 证据 | 规则仓提交记录、CI 校验日志、`catalog/CHANGELOG.md`；决议编号写回 `mode_history.decision` |
| 失败处理 | Schema 校验工具不可用时，PR 模板附人工核对清单（1.5 节四条规则），由 QG 逐项打勾；门禁引擎无法读取规则仓时，按上一已发布 tag 运行并在 PR 评论提示 |
| 实施成本 | 建仓与脚本 6 人日；每条规则填写与评审 0.5 人日；依赖 Git 平台保护分支与 CI |
| 验证方式 | ① 提交一个缺 `protects` 的阻断态规则 PR，CI 必须失败；② 修改 `mode` 而无 `decision` 编号，CI 必须失败；③ 抽 5 条规则与规划 7.1 节比对字段一致 |

## 2. 例外管理

### 2.1 做什么与怎么做

例外是有到期日的债务。申请走工单，批准按风险级别与例外级别查矩阵，到期由自动化恢复阻断，季度复盘检查补偿控制是否兑现。

| 步骤 | 内容 | 责任人 | 时限 |
|---|---|---|---|
| 1 申请 | 按 2.2 表单在工单系统建“门禁例外”工单，附阻断截图与 `gate_result_id` | 申请者 | 阻断后 1 个工作日 |
| 2 评估 | QG 核对风险级别、同类历史、补偿控制可执行性；涉安全/数据会签 SEC/DPO | QG | 2 个工作日 |
| 3 批准 | 按 2.3 矩阵取得批准；资金相关门禁一律提交质量委员会 | 对应批准人 | ① 2 个工作日；② 3 个工作日；③ 下一次例会 |
| 4 登记 | 写入 `gate_exception`，PR/需求打 `exception` 标签，链接批准记录 | QG | 批准当日 |
| 5 到期 | 到期前 7 天提醒；到期日自动置为 `expired`，门禁恢复阻断 | 自动化 + TL | 见 2.4 |
| 6 复盘 | 到期后 10 个工作日内记录补偿控制完成情况 | QG | 季度复盘会汇总 |

### 2.2 例外申请表单字段

| 字段 | 类型 | 必填 | 校验 |
|---|---|---|---|
| 规则 ID | 选择 | 是 | 必须存在且 `exception.policy = approver_required` |
| 变更/需求 ID | 文本 | 是 | 对应 `gate_result` 存在；不允许“全局” |
| 团队 | 文本 | 是 | 取自 PR |
| 风险级别 | R0–R6 | 是 | 与需求定级一致，不一致取高 |
| 原因 | 多行文本 | 是 | ≥ 50 字；选原因类别（工具误报/技术债/紧急修复/环境） |
| 补偿控制 | 多行文本 | 是 | 从 2.5 表中选择并写明执行人 |
| 期望到期日 | 日期 | 是 | ≤ 批准日 + 规则 `max_days`，且 ≤ 90 天 |
| 是否续期 | 布尔 | 是 | 续期须填前序例外 ID；同团队同规则最多续期一次 |
| 关联缺陷/债务工单 | 文本 | 否 | 技术债类必填 |

### 2.3 批准矩阵（建议起点，需委员会确认）

| 风险级别 \ 例外级别 | ① 工程门槛类 | ② 工程门槛类（安全/数据/变异） | ③ 委员会级 |
|---|---|---|---|
| R0–R1 | 团队 TL + QG | QG + ARCH | 质量委员会 |
| R2 | 团队 TL + QG | QG + ARCH（SEC/DPO 会签） | 质量委员会 |
| R3–R4（资金路径） | 质量委员会（ARCH、ACCT 均同意） | 质量委员会（ARCH、ACCT 均同意） | 质量委员会 |
| R5–R6 | 不允许 | 质量委员会 | 质量委员会 |

规则：规则目录中标 ✕ 的门禁任何级别均不得例外；R3/R4 上出现 ① 级例外申请时，QG 先判断是否为误拦（走申诉而非例外）；同一团队同一规则同时有效的例外不超过 2 个（由 2.6 SQL 校验）。

### 2.4 到期与提醒自动化

**Jira 自动化（主方案）**：两条规则，均为 Scheduled 触发器，每日 08:00 运行并带 JQL 条件。

| 规则 | JQL | 动作 |
|---|---|---|
| EX-1 到期提醒 | `project = QG AND issuetype = "门禁例外" AND status = "已批准" AND 到期日 <= startOfDay(7d)` | 添加评论“7 天内到期”；分配给团队 TL；打标签 `exception-expiring` |
| EX-2 自动过期 | `project = QG AND issuetype = "门禁例外" AND status = "已批准" AND 到期日 < startOfDay(0)` | 转换状态为“已过期”；写 `gate_exception.status='expired'`（通过 webhook 调账本接口）；通知 QG |

**CI 定时任务（兜底）**：每晚运行 2.6 节 SQL，输出到期清单并调用 IM webhook。

### 2.5 补偿控制清单

| 门禁类型 | 可接受的补偿控制 | 不接受 |
|---|---|---|
| 覆盖率/变异得分门槛 | 指定模块的人工评审双签 + 缺陷回归用例 + 下迭代补齐计划 | “后续再补” |
| 契约测试 | 消费方手工验证记录 + 接口变更通知 | 无 |
| flaky 治理 | 用例隔离队列 + 14 天修复工单 | 重试掩盖 |
| 安全扫描高危 | 修复期 ≤ 30 天 + SEC 跟踪工单 + 加固说明 | 忽略 |
| 容量与故障演练 | 在预生产补做并附报告 | 跳过 |

### 2.6 数据或接口

`gate_exception` 表 DDL 见 3.1。运营 SQL：

```sql
-- SQL-A1 即将到期（7 天内）的有效例外
SELECT exception_id, rule_id, team_id, risk_level, expires_at, approvers
FROM gate_exception
WHERE status = 'approved' AND expires_at BETWEEN current_date AND current_date + 7
ORDER BY expires_at;

-- SQL-A2 已过期但仍为 approved 的例外（应为空；非空即触发 EX-2）
SELECT exception_id, rule_id, team_id, expires_at
FROM gate_exception
WHERE status = 'approved' AND expires_at < current_date;

-- SQL-A3 同团队同规则有效例外超过 2 个（应为空）
SELECT team_id, rule_id, count(*) AS active_exceptions
FROM gate_exception
WHERE status = 'approved' AND expires_at >= current_date
GROUP BY team_id, rule_id
HAVING count(*) > 2;
```

### 2.7 季度例外复盘报告模板

```markdown
# 季度例外复盘 YYYY-Qn
| 项 | 值 |
|---|---|
| 统计期 | YYYY-MM-DD ~ YYYY-MM-DD |
| 新增 / 到期 / 续期 / 被归因为“例外放过”的逃逸 | _ / _ / _ / _ |
| 平均存续天数（中位） | |
## 1. 存量按规则
| 规则 ID | 有效数 | 续期数 | 主要原因类别 | 门槛是否需调整 |
|---|---|---|---|---|
## 2. 补偿控制兑现
| 例外 ID | 补偿控制 | 兑现（是/否/部分） | 未兑现原因 |
|---|---|---|---|
## 3. 结论与提议
- 建议调整门槛的规则与依据：
- 建议升/降例外级别的规则：
- 进入下季度债务清理清单的团队与规则：
```

### 2.8 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 例外 100% 有批准人与到期日；过期未处理例外 = 0；续期率 ≤ 20%；例外存量不上升（建议起点） |
| 证据 | `gate_exception` 记录、工单批准评论、PR 上的 `exception` 标签、季度复盘报告 |
| 失败处理 | 工单系统不支持定时自动化 → 用 CI 定时任务 + IM 通知；账本写入失败 → 门禁引擎以“无有效例外”处理（fail-closed） |
| 实施成本 | 5 人日（表单 1、自动化 2、SQL 与看板 2）；依赖工单系统 webhook |
| 验证方式 | 建一条到期日为昨天的测试例外，次日状态必须变为 `expired` 且对应规则恢复阻断；建第三条同团队同规则例外，SQL-A3 必须报出 |

## 3. 度量落地

### 3.1 数据模型

账本骨架沿用 `rd-2027/05` 2.3 节 `evidence_link`；本节补充 `link_hash` 列（追加式校验）与 13 张**投影表**。投影表由采集适配器从源系统写入、可重建，不受追加式限制；字段为对 RD-05 的补充，已在注释中标明。

```sql
-- 账本骨架（补充 link_hash）
CREATE TABLE evidence_link (
  link_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  requirement_id text NOT NULL,
  change_id      text NOT NULL,
  stage          text NOT NULL CHECK (stage IN ('req','design','dev','test','release-candidate')),
  evidence_type  text NOT NULL,
  evidence_uri   text NOT NULL,
  sha256         text,
  commit_sha     text,
  subject_digest text,
  produced_by    text NOT NULL CHECK (produced_by IN ('human','tool','agent')),
  actor_id       text NOT NULL,
  model_ref      text,
  skill_ref      text,
  signed_by      text,
  created_at     timestamptz NOT NULL DEFAULT now(),
  prev_hash      text NOT NULL,
  link_hash      text NOT NULL,
  CHECK ((produced_by = 'agent') = (model_ref IS NOT NULL AND skill_ref IS NOT NULL)),
  CHECK (stage IN ('req','design') OR commit_sha IS NOT NULL)
);
REVOKE UPDATE, DELETE ON evidence_link FROM PUBLIC;

-- 投影表（可重建）
CREATE TABLE pr_change (
  change_id       text PRIMARY KEY,
  repo            text NOT NULL,
  team_id         text NOT NULL,
  author_id       text NOT NULL,
  requirement_id  text,
  risk_level      text CHECK (risk_level IN ('R0','R1','R2','R3','R4','R5','R6')),
  ai_participation text CHECK (ai_participation IN ('none','assisted','agent_led')),
  trace_uri       text,
  status          text NOT NULL CHECK (status IN ('open','merged','closed')),
  created_at      timestamptz NOT NULL,
  merged_at       timestamptz,
  merged_sha      text
);

CREATE TABLE review_event (
  review_id     text PRIMARY KEY,
  change_id     text NOT NULL REFERENCES pr_change(change_id),
  reviewer_id   text NOT NULL,
  reviewer_type text NOT NULL CHECK (reviewer_type IN ('human','agent')),
  state         text NOT NULL,
  submitted_at  timestamptz NOT NULL,
  commit_sha    text NOT NULL
);

CREATE TABLE gate_result (
  gate_result_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  rule_id        text NOT NULL,
  rule_version   integer NOT NULL,
  change_id      text NOT NULL REFERENCES pr_change(change_id),
  commit_sha     text NOT NULL,
  team_id        text NOT NULL,
  verdict        text NOT NULL CHECK (verdict IN ('pass','fail','error','skipped')),
  mode_at_run    text NOT NULL CHECK (mode_at_run IN ('shadow','block')),
  ran_at         timestamptz NOT NULL,
  duration_ms    integer,
  report_uri     text
);
CREATE INDEX ON gate_result (rule_id, ran_at);

CREATE TABLE gate_appeal (
  appeal_id      text PRIMARY KEY,
  gate_result_id uuid NOT NULL REFERENCES gate_result(gate_result_id),
  rule_id        text NOT NULL,
  change_id      text NOT NULL,
  team_id        text NOT NULL,
  opened_at      timestamptz NOT NULL,
  resolved_at    timestamptz,
  outcome        text CHECK (outcome IN ('false_positive','true_positive','withdrawn')),
  resolver_id    text
);

CREATE TABLE gate_exception (
  exception_id        text PRIMARY KEY,
  rule_id             text NOT NULL,
  change_id           text,
  requirement_id      text,
  team_id             text NOT NULL,
  risk_level          text NOT NULL,
  reason              text NOT NULL,
  compensating_control text NOT NULL,
  exception_level     smallint NOT NULL CHECK (exception_level BETWEEN 1 AND 3),
  approvers           text[] NOT NULL,
  status              text NOT NULL CHECK (status IN ('pending','approved','expired','closed','rejected')),
  approved_at         timestamptz,
  expires_at          date NOT NULL,
  renewed_from        text,
  created_at          timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE defect (
  defect_id       text PRIMARY KEY,
  severity        text NOT NULL CHECK (severity IN ('P0','P1','P2','P3')),
  is_fund_related boolean NOT NULL DEFAULT false,
  escaped         boolean NOT NULL DEFAULT false,
  requirement_id  text,
  change_ids      text[] NOT NULL DEFAULT '{}',
  release_id      text,
  detected_at     timestamptz NOT NULL,
  confirmed_at    timestamptz,
  fixed_merged_at timestamptz,
  root_stage      text CHECK (root_stage IN ('req','design','dev','test','prod','unknown')),
  gate_attribution text CHECK (gate_attribution IN ('missing','weak','failed','exception_passed','none'))
);

CREATE TABLE deployment (
  deployment_id text PRIMARY KEY,
  release_id    text NOT NULL,
  service       text NOT NULL,
  deployed_at   timestamptz NOT NULL,
  outcome       text NOT NULL CHECK (outcome IN ('success','rollback','hotfix')),
  change_ids    text[] NOT NULL DEFAULT '{}'
);

CREATE TABLE test_run (
  test_run_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  change_id       text,
  repo            text NOT NULL,
  module          text NOT NULL,
  test_type       text NOT NULL CHECK (test_type IN ('unit','integration','contract','property','mutation')),
  total_cases     integer NOT NULL,
  flaky_cases     integer NOT NULL DEFAULT 0,
  mutation_killed integer,
  mutation_total  integer,
  ran_at          timestamptz NOT NULL
);

CREATE TABLE requirement (
  requirement_id     text PRIMARY KEY,
  team_id            text NOT NULL,
  risk_level         text NOT NULL,
  ac_total           integer NOT NULL,
  ac_testable        integer NOT NULL,
  approval_signed_by text[],
  release_id         text,
  dev_started_at     timestamptz,
  rework_flag        boolean NOT NULL DEFAULT false,
  rework_reason      text CHECK (rework_reason IN ('requirement_change','design_change','defect_fix','other'))
);

CREATE TABLE risk_audit_sample (
  sample_id      uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  change_id      text NOT NULL,
  team_id        text NOT NULL,
  declared_level text NOT NULL,
  actual_level   text NOT NULL,
  sampled_at     timestamptz NOT NULL,
  sampler_id     text NOT NULL
);

CREATE TABLE escape_action (
  action_id   text PRIMARY KEY,
  defect_id   text NOT NULL REFERENCES defect(defect_id),
  action_type text NOT NULL CHECK (action_type IN ('test_case','static_rule','ai_review_rule','eval_sample','checklist')),
  ref_uri     text NOT NULL,
  owner_id    text NOT NULL,
  due_date    date NOT NULL,
  verified    boolean NOT NULL DEFAULT false,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE falsification (
  falsification_id text PRIMARY KEY,
  rule_id          text NOT NULL,
  rule_version     integer NOT NULL,
  injected_at      timestamptz NOT NULL,
  sample_desc      text NOT NULL,
  expected         text NOT NULL CHECK (expected = 'block'),
  actual           text NOT NULL CHECK (actual IN ('blocked','not_blocked','error')),
  root_cause       text,
  fix_pr           text,
  retested_at      timestamptz,
  retest_actual    text
);

CREATE TABLE metric_snapshot (
  metric_id    text NOT NULL,
  team_id      text NOT NULL,
  period_start date NOT NULL,
  period_end   date NOT NULL,
  value        numeric NOT NULL,
  numerator    numeric,
  denominator  numeric,
  target       text,
  computed_at  timestamptz NOT NULL DEFAULT now(),
  sql_hash     text NOT NULL,
  PRIMARY KEY (metric_id, team_id, period_start)
);
```

### 3.2 采集约定

- 时间范围：看板 SQL 用 Grafana 宏 `$__timeFilter(col)`；在 psql 中替换为 `col >= :start AND col < :end`。Grafana 会先剥离 `--` 注释，宏不要写在注释里。
- 快照：每月第 3 个工作日把 12 项指标按团队写入 `metric_snapshot`，`sql_hash` 取查询文本的 sha256 前 12 位，口径变更即产生新哈希。
- 刷新：指标表按 3.3 表的频率由定时任务重算；看板直查投影表。

### 3.3 十二项核心指标

| # | 指标 | 数据源 | 刷新 | 看板组件 | 目标（建议起点） |
|---|---|---|---|---|---|
| M01 | 资金类逃逸缺陷 | `defect` | 每日 | 管理层：按严重度堆叠柱状 | P0 = 0；P1 ≤ 1/季 |
| M03 | 缺陷逃逸率 | `defect` + `requirement` | 每日 | 团队：按 R 级折线 | 建立基线后逐季下降 |
| M04 | 变更失败率 | `deployment` | 每日 | 管理层：服务折线 | 建立基线后不劣化 |
| M06 | 需求返工率 | `requirement` | 每周 | 团队：柱状 | 建立基线后逐季下降 |
| M08 | 门禁误拦率 | `gate_result` + `gate_appeal` | 每日 | 团队：按规则表格 + 48 小时处理率 | ≤ 5%；资金路径规则 ≤ 2% |
| M10 | 例外存量与续期率 | `gate_exception` | 每日 | 管理层：存量折线 + 续期率仪表 | 存量不上升；续期率 ≤ 20% |
| M12 | AI 代码缺陷密度 | `pr_change` + `defect` | 每周 | 团队：三类参与度对比柱状 | 不高于人工变更基线 |
| M13 | 评审等待时间 | `review_event` + `pr_change` | 每小时 | 团队：中位数/P90 折线 | 首次响应 ≤ 1 个工作日 |
| M15 | flaky 率 | `test_run` | 每次 CI | 团队：按仓库模块热力图 | ≤ 1% |
| M16 | 变异得分 | `test_run`（mutation） | 每日 | 团队：资金核心模块仪表 | ≥ 70% |
| M18 | 溯源标注覆盖率 | `pr_change` | 每小时 | 管理层 + 团队：覆盖率折线 | Q2 ≥ 95%；Q3 100% |
| M20 | 逃逸缺陷回流率 | `defect` + `escape_action` | 每周 | 团队：回流率仪表 + 未关闭清单 | 100%（P0/P1） |

M05、M07、M09、M11、M14、M17、M19、M21、M22 共 10 项的口径见 `rd-2027/04` 8.2 节，其中 M09 与 M11 的查询在第 6 节和 7.4 节给出。

### 3.4 查询（PostgreSQL）

```sql
-- SQL-01 M01 资金类逃逸缺陷（按严重度）
SELECT severity, count(*) AS fund_escape_defects
FROM defect
WHERE is_fund_related AND escaped AND $__timeFilter(confirmed_at)
GROUP BY severity
ORDER BY severity;

-- SQL-02 M03 缺陷逃逸率（按风险级别；分母为该需求下登记的全部缺陷）
SELECT r.risk_level,
       count(d.defect_id) AS total_defects,
       count(d.defect_id) FILTER (WHERE d.escaped) AS escaped_defects,
       count(d.defect_id) FILTER (WHERE d.escaped)::numeric / NULLIF(count(d.defect_id), 0) AS escape_rate
FROM requirement r
JOIN defect d ON d.requirement_id = r.requirement_id
WHERE $__timeFilter(d.detected_at)
GROUP BY r.risk_level
ORDER BY r.risk_level;

-- SQL-03 M04 变更失败率（DORA 口径：回滚或热修的部署占比）
SELECT service,
       count(*) AS deploys,
       count(*) FILTER (WHERE outcome IN ('rollback','hotfix')) AS failed_deploys,
       count(*) FILTER (WHERE outcome IN ('rollback','hotfix'))::numeric / NULLIF(count(*), 0) AS change_failure_rate
FROM deployment
WHERE $__timeFilter(deployed_at)
GROUP BY service
ORDER BY change_failure_rate DESC NULLS LAST;

-- SQL-04 M06 需求返工率
SELECT team_id,
       count(*) AS requirements,
       count(*) FILTER (WHERE rework_flag AND rework_reason = 'requirement_change') AS reworked,
       count(*) FILTER (WHERE rework_flag AND rework_reason = 'requirement_change')::numeric
         / NULLIF(count(*), 0) AS rework_rate
FROM requirement
WHERE dev_started_at IS NOT NULL AND $__timeFilter(dev_started_at)
GROUP BY team_id;

-- SQL-05 M08 门禁误拦率（按规则）
WITH triggers AS (
  SELECT rule_id, count(*) AS n_trigger
  FROM gate_result
  WHERE verdict = 'fail' AND mode_at_run = 'block' AND $__timeFilter(ran_at)
  GROUP BY rule_id
), confirmed AS (
  SELECT rule_id, count(*) AS n_false_positive
  FROM gate_appeal
  WHERE outcome = 'false_positive' AND $__timeFilter(resolved_at)
  GROUP BY rule_id
)
SELECT t.rule_id, t.n_trigger, coalesce(c.n_false_positive, 0) AS n_false_positive,
       coalesce(c.n_false_positive, 0)::numeric / NULLIF(t.n_trigger, 0) AS false_positive_rate
FROM triggers t
LEFT JOIN confirmed c USING (rule_id)
ORDER BY false_positive_rate DESC NULLS LAST;

-- SQL-06 M08 申诉 48 小时处理率
SELECT team_id,
       count(*) AS appeals,
       count(*) FILTER (WHERE resolved_at - opened_at <= interval '48 hours') AS resolved_in_48h,
       count(*) FILTER (WHERE resolved_at - opened_at <= interval '48 hours')::numeric / NULLIF(count(*), 0) AS resolved_in_48h_rate
FROM gate_appeal
WHERE $__timeFilter(opened_at)
GROUP BY team_id;

-- SQL-07 M10 例外存量（同团队同规则 ≥ 2 个即进入季度复盘议题）
SELECT team_id, rule_id, count(*) AS active_exceptions, max(expires_at) AS latest_expiry
FROM gate_exception
WHERE status = 'approved' AND expires_at >= current_date
GROUP BY team_id, rule_id
HAVING count(*) >= 2
ORDER BY count(*) DESC;

-- SQL-08 M10 续期率（统计期内新建例外中属于续期的占比）
SELECT count(*) AS created_in_period,
       count(*) FILTER (WHERE renewed_from IS NOT NULL) AS renewals,
       count(*) FILTER (WHERE renewed_from IS NOT NULL)::numeric / NULLIF(count(*), 0) AS renewal_rate
FROM gate_exception
WHERE $__timeFilter(created_at);

-- SQL-09 M12 AI 代码缺陷密度（合入后 90 天内缺陷 / 变更数，按 AI 参与度）
SELECT c.ai_participation,
       count(DISTINCT c.change_id) AS n_changes,
       count(DISTINCT d.defect_id) AS n_defects_90d,
       count(DISTINCT d.defect_id)::numeric / NULLIF(count(DISTINCT c.change_id), 0) AS defects_per_change
FROM pr_change c
LEFT JOIN defect d
  ON d.change_ids @> ARRAY[c.change_id]
 AND d.detected_at >= c.merged_at
 AND d.detected_at <  c.merged_at + interval '90 days'
WHERE c.status = 'merged' AND $__timeFilter(c.merged_at)
GROUP BY c.ai_participation;

-- SQL-10 M13 评审等待时间（提交到首次人工评审的中位数、P90、24 小时内响应率）
WITH first_human AS (
  SELECT change_id, min(submitted_at) AS first_review_at
  FROM review_event
  WHERE reviewer_type = 'human'
  GROUP BY change_id
)
SELECT c.team_id,
       count(*) AS prs,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY extract(epoch FROM (f.first_review_at - c.created_at)) / 3600.0) AS median_hours,
       percentile_cont(0.9) WITHIN GROUP (ORDER BY extract(epoch FROM (f.first_review_at - c.created_at)) / 3600.0) AS p90_hours,
       count(*) FILTER (WHERE f.first_review_at - c.created_at <= interval '24 hours')::numeric / NULLIF(count(*), 0) AS within_24h_rate
FROM pr_change c
JOIN first_human f ON f.change_id = c.change_id
WHERE $__timeFilter(c.created_at)
GROUP BY c.team_id
ORDER BY median_hours DESC;

-- SQL-11 M15 flaky 率（每仓库模块取统计期内最后一次运行）
SELECT DISTINCT ON (repo, module)
       repo, module, ran_at,
       flaky_cases::numeric / NULLIF(total_cases, 0) AS flaky_rate
FROM test_run
WHERE test_type IN ('unit','integration','contract') AND $__timeFilter(ran_at)
ORDER BY repo, module, ran_at DESC;

-- SQL-12 M16 变异得分（资金核心模块）
SELECT DISTINCT ON (repo, module)
       repo, module, ran_at,
       mutation_killed::numeric / NULLIF(mutation_total, 0) AS mutation_score,
       mutation_killed, mutation_total
FROM test_run
WHERE test_type = 'mutation' AND mutation_total > 0 AND $__timeFilter(ran_at)
ORDER BY repo, module, ran_at DESC;

-- SQL-13 M18 溯源标注覆盖率（需求 ID 与 AI 参与度均非空）
SELECT team_id,
       count(*) AS total_prs,
       count(*) FILTER (WHERE requirement_id IS NOT NULL AND requirement_id <> '' AND ai_participation IS NOT NULL) AS labeled_prs,
       count(*) FILTER (WHERE requirement_id IS NOT NULL AND requirement_id <> '' AND ai_participation IS NOT NULL)::numeric
         / NULLIF(count(*), 0) AS coverage
FROM pr_change
WHERE $__timeFilter(created_at)
GROUP BY team_id;

-- SQL-14 M20 逃逸缺陷回流率（P0/P1，至少一条已验证行动）
SELECT count(*) AS escaped_p0_p1,
       count(*) FILTER (WHERE EXISTS (SELECT 1 FROM escape_action a WHERE a.defect_id = d.defect_id AND a.verified)) AS with_verified_action,
       count(*) FILTER (WHERE EXISTS (SELECT 1 FROM escape_action a WHERE a.defect_id = d.defect_id AND a.verified))::numeric
         / NULLIF(count(*), 0) AS backflow_rate
FROM defect d
WHERE escaped AND severity IN ('P0','P1') AND $__timeFilter(confirmed_at);

-- SQL-15 影子规则晋级条件检查（运行次数、周数）
SELECT rule_id,
       count(*) FILTER (WHERE verdict = 'fail') AS triggers,
       count(*) AS runs,
       count(DISTINCT date_trunc('week', ran_at::date)) AS weeks_run,
       min(ran_at) AS first_run
FROM gate_result
WHERE mode_at_run = 'shadow' AND rule_id = :rule_id
GROUP BY rule_id;
```

`SQL-15` 中的 `:rule_id` 在 psql 中用 `\set rule_id 'DEV-05'` 传入，在 Grafana 中替换为变量 `$rule_id`。时间序列面板需带时间列，例如 M18 的周趋势：

```sql
-- SQL-16 M18 溯源覆盖率周趋势（时间序列格式）
SELECT $__timeGroupAlias(created_at, '1w'),
       count(*) FILTER (WHERE requirement_id IS NOT NULL AND requirement_id <> '' AND ai_participation IS NOT NULL)::numeric
         / NULLIF(count(*), 0) AS coverage
FROM pr_change
WHERE $__timeFilter(created_at)
GROUP BY 1
ORDER BY 1;
```

### 3.5 Git/CI 接口与字段映射

| 投影表 | 源 | 采集方式 | 关键字段映射 |
|---|---|---|---|
| `pr_change` | GitHub `GET /repos/{owner}/{repo}/pulls` 或 GitLab `GET /projects/:id/merge_requests` | PR 事件 webhook + 每小时增量同步 | `created_at`、`merged_at`、`merge_commit_sha` → `merged_sha`；PR 模板字段解析 `requirement_id`、`ai_participation` |
| `review_event` | GitHub `GET /repos/{owner}/{repo}/pulls/{pull_number}/reviews`；GitLab 批准 API | 同上 | `user.login` → `reviewer_id`；`state`；`commit_id` → `commit_sha` |
| `gate_result` | 门禁引擎上报 | 流水线结束 CLI | 直接写入 |
| `defect` | 缺陷库（Jira 等） | JQL 增量 + webhook | 自定义字段 `is_fund_related`、`escaped`、`root_stage`、`gate_attribution`、`change_ids` |
| `deployment` | CI/CD 部署记录 | 部署流水线回调 | `outcome` 由回滚/热修事件推断 |

接口调用示例（端点存在性见第 11 节核实状态；分页、限流与字段名以官方文档为准）：

```bash
# GitHub：读取一个 PR 的全部评审记录（评审人、状态、绑定 commit）
curl -s -H "Authorization: Bearer $GITHUB_TOKEN" -H "Accept: application/vnd.github+json" \
  "https://api.github.com/repos/{owner}/{repo}/pulls/{pull_number}/reviews?per_page=100"

# GitHub：门禁引擎把判定写回 commit 状态，供必需状态检查读取
curl -s -X POST -H "Authorization: Bearer $GITHUB_TOKEN" \
  "https://api.github.com/repos/{owner}/{repo}/statuses/{sha}" \
  -d '{"state":"failure","context":"gate/DEV-03","description":"批准未绑定当前 commit","target_url":"https://ledger.internal/gate-results/12345"}'

# GitLab：读取 MR 的批准情况（批准人、是否满足规则）
curl -s -H "PRIVATE-TOKEN: $GITLAB_TOKEN" \
  "https://gitlab.example.com/api/v4/projects/{id}/merge_requests/{iid}/approvals"
```

调用时机：PR 事件 webhook 触发即时同步，另每小时按 `updated_at` 增量补偿；GitHub 用 `ETag`/`If-None-Match` 与 `per_page=100` 控制请求量，GitLab 用 `updated_after` 参数。两类平台的字段差异由适配器吸收，投影表结构不变。

### 3.6 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 12 项指标每月有快照；M07×M08、M12×M14、M13×M03、M16×M15、M10×M08 成对展示；数据缺失率 < 5% |
| 证据 | `metric_snapshot` 表、月度度量报告、看板截图存 `q-evidence/reports/YYYY-MM/` |
| 失败处理 | 某源系统 API 不可用时，该指标在快照中记 `value = NULL` 并标注“数据缺失”，不得用旧值填充；账本只读副本不可用时看板显示最后快照时间 |
| 实施成本 | 8 人日（DDL 与采集 3、SQL 与快照 3、字典 2）；依赖账本 MVP 与源系统 API 权限 |
| 验证方式 | 注入 1 条已知缺陷、1 次回滚部署、1 条误拦申诉，次日看板三项数值必须各 +1；对比手工计算的 1 个月 M08 与 SQL-05 结果一致 |

## 4. 看板设计

### 4.1 做什么与怎么做

用 Grafana 直连账本只读副本，建两张看板：管理层（月度）与团队（双周），不做个人看板。看板 JSON 入规则仓 `dashboards/`，随规则一起评审。

| 步骤 | 内容 | 责任人 | 产物 |
|---|---|---|---|
| 1 | 开只读账号 `grafana_reader`，授权 `SELECT` 于投影表与 `metric_snapshot` | DBA | 账号与权限记录 |
| 2 | 配置 PostgreSQL 数据源 `quality-ledger` | 平台 | 数据源 |
| 3 | 建“团队”变量：`SELECT DISTINCT team_id FROM pr_change ORDER BY 1` | QG | 变量 |
| 4 | 按 4.3 与 4.4 组件清单建面板，SQL 取自 3.4 节 | QG | 看板 JSON |
| 5 | 导出 JSON 提交到 `dashboards/`，PR 评审后生效 | QG | 版本化看板 |

### 4.2 工具与许可证

| 工具 | 许可证 | 核实结果 | 说明 |
|---|---|---|---|
| Grafana OSS | AGPLv3 | 【事实】官方许可页写明 2021-04-20 起核心项目从 Apache 2.0 改为 AGPLv3（[Grafana Licensing](https://grafana.com/licensing/)）；go.dev 包页标注 `AGPL-3.0-only`，Apache 例外见 LICENSING.md（[pkg.go.dev](https://pkg.go.dev/github.com/grafana/grafana)） | 内部自用、不分发不修改时通常不触发开源义务，但**须法务确认**；若对外（客户局点）分发修改版则需评估 |
| Grafana PostgreSQL 数据源 | 随 Grafana | 【事实】官方文档：OSS 与 Enterprise 预装；支持 SQL 表格查询、时间序列宏、模板变量、告警（[PostgreSQL data source](https://grafana.com/docs/grafana/latest/datasources/postgres/)、[Query editor](https://grafana.com/docs/grafana/latest/datasources/postgres/query-editor/)） | 宏 `$__timeFilter`、`$__timeFrom()`、`$__timeTo()`、`$__timeGroupAlias` 已核实；Grafana 在执行前剥离 `--` 注释 |
| 等效替代 | — | 未核实 | 若法务不接受 AGPL，可评估 Apache-2.0 许可的看板工具；替代品的能力与许可证本次未核实 |

数据接入配置（示意，字段名以官方 provisioning 文档为准，本次未核实）：

```yaml
apiVersion: 1
datasources:
  - name: quality-ledger
    type: postgres
    access: proxy
    url: ledger-ro.internal:5432
    database: qledger
    user: grafana_reader
    secureJsonData:
      password: ${GF_LEDGER_PASSWORD}
    jsonData:
      sslmode: require
      maxOpenConns: 5
      postgresVersion: 1500
```

### 4.3 管理层看板（月度，一屏）

| 区块 | 组件 | 指标 / 查询 | 组件类型 | 刷新 |
|---|---|---|---|---|
| 资金安全 | 严重度柱状 | M01 / SQL-01 | 柱状图（按 severity 堆叠） | 1d |
| 资金安全 | 逃逸率趋势 | M03（R3/R4 单列）/ SQL-02 | 折线图 | 1d |
| 交付结果 | 变更失败率 | M04 / SQL-03 | 折线图（按 service） | 1d |
| 体系有效性 | 反证通过率 | M09 / 第 6 节 SQL | 仪表 | 1q |
| 体系有效性 | 例外存量与续期率 | M10 / SQL-07、SQL-08 | 折线 + 仪表 | 1d |
| 溯源 | 溯源覆盖率 | M18 / SQL-13 | 折线图（全公司合计） | 1h |
| 成熟度 | 自评均分 | M22（`metric_snapshot` 手工录入） | 表格 | 1q |
| 文本 | 月度结论与决议链接 | 手工 | 文本面板 | 月度 |

### 4.4 团队看板（双周，按团队变量切片）

| 区块 | 组件 | 指标 / 查询 | 组件类型 |
|---|---|---|---|
| 结果 | 需求返工率 | M06 / SQL-04 | 柱状 |
| 门禁 | 误拦率按规则 | M08 / SQL-05 | 表格（阈值着色 > 5% 红） |
| 门禁 | 申诉 48 小时处理率 | M08 / SQL-06 | 仪表 |
| 门禁 | 例外存量 | M10 / SQL-07 | 表格 |
| AI | 三类参与度缺陷密度 | M12 / SQL-09 | 柱状 |
| 评审 | 等待时间中位数/P90 | M13 / SQL-10 | 折线 |
| 测试 | flaky 率热力图 | M15 / SQL-11 | 热力图（repo × module） |
| 测试 | 变异得分 | M16 / SQL-12 | 表格（< 70% 红） |
| 飞轮 | 回流率与未关闭行动 | M20 / SQL-14 | 仪表 + 表格 |
| 抽检 | 错分级率 | M11 / 7.4 节 SQL | 仪表 |

### 4.5 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 管理层 7 个组件 + 文本面板齐全；团队 10 个组件齐全；面板查询 P95 < 3 秒；刷新失败率 < 1% |
| 证据 | `dashboards/*.json` 提交记录、月度看板截图、数据源配置记录 |
| 失败处理 | Grafana 不可用时，月度报告由 `metric_snapshot` 用 SQL 导出为 Markdown 表格（第 9 节日历仍执行）；AGPL 不被法务接受时切换替代工具，SQL 不变 |
| 实施成本 | 4 人日；依赖账本只读副本与 Grafana 实例运维 |
| 验证方式 | 用 3.6 节注入数据检查每个组件是否变化；随机抽 3 个面板与 psql 手工查询比对一致 |

## 5. 缺陷逃逸分析（反馈飞轮）

### 5.1 做什么与怎么做

每周把上线后发现的缺陷按“本应拦截的阶段”归类，找出应拦未拦的门禁，转化为用例、规则或评测样本，并对更新的规则做再反证。

| 步骤 | 内容 | 责任人 | 时限 | 产物 |
|---|---|---|---|---|
| 1 收集 | 周一从缺陷库拉出上周 `escaped = true` 的缺陷 | QA | 30 分钟 | 逃逸清单 |
| 2 分类 | 填 `root_stage`（需求/设计/开发/测试） | QA + QG | 45 分钟会议 | 分类结果 |
| 3 归因 | R3/R4 及 P1 及以上必做：对照 PR、测试报告、门禁结果，填 `gate_attribution` | 作者、QA、TL、QG | 2 个工作日 | 归因记录 |
| 4 行动 | 每起 P0/P1 建 ≥ 1 条 `escape_action`，指定 owner 与到期日 | QA + TL | 本迭代内 | 行动登记 |
| 5 再反证 | 规则或静态规则类行动合入后，用原缺陷样本做注入验证 | QG | 合入后 5 个工作日 | 反证记录 |
| 6 关闭 | 行动 `verified = true` 后缺陷复盘才可关闭 | QG | — | 关闭记录 |

### 5.2 会议模板（每周一 10:00，45 分钟）

```markdown
# 逃逸分析 YYYY-Www
## 1. 上周逃逸清单（QA，5 分钟）
| 缺陷 ID | 严重度 | 资金类 | 需求 ID | PR | 根因阶段 | 门禁归因 |
|---|---|---|---|---|---|---|
## 2. 归因讨论（25 分钟；R3/R4 与 P1+ 逐条）
| 缺陷 ID | 应拦未拦的门禁 | 归因（缺失/判据弱/失效/例外放过） | 行动类型 | 行动 owner | 到期日 |
|---|---|---|---|---|---|
## 3. 上周行动验证（10 分钟）
| 行动 ID | 关联缺陷 | 再反证结果（拦截/未拦截） | 状态 |
|---|---|---|---|
## 4. 升级项（5 分钟）
- 门禁失效 → 标记“不可信”、人工复核范围：
- 例外放过 → 批准级别升一级的规则：
- 需求/设计缺失 → 需更新的 DoR/检查清单条目：
```

### 5.3 P0/P1 必产出登记表（`escape_action`）

| 字段 | 取值 | 说明 |
|---|---|---|
| defect_id | 缺陷 ID | 外键 |
| action_type | test_case / static_rule / ai_review_rule / eval_sample / checklist | 需求或设计缺失必须选 `checklist` |
| ref_uri | 用例 ID、规则文件路径、评测集版本 | 必须可点击验证 |
| owner_id | 具名 | 不得为团队名 |
| due_date | ≤ 1 个迭代 | 逾期进入团队看板 |
| verified | 由 QG 在再反证或评审后置 true | 未验证不计入 M20 |

### 5.4 规则更新后的再反证流程

1. 行动为 `static_rule` / `ai_review_rule` / `test_case`：owner 把原缺陷的最小复现（补丁或请求样本）放入 `quality-rules/samples/<rule_id>-<defect_id>/`。
2. QG 在隔离分支上应用样本，开 PR 触发门禁，写 `falsification` 记录（`expected = 'block'`）。
3. `actual = 'blocked'` → 行动 `verified = true`；`not_blocked` → 规则标记“不可信”，修复后重做。
4. 新规则先影子运行，按 1.3 节 `promote` 条件晋级；再反证记录是晋级的必要输入。

### 5.5 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | M20 = 100%（P0/P1）；归因“门禁失效”的门禁 5 个工作日内修复；“例外放过”同类例外批准级别自动升一级直至季度复盘 |
| 证据 | 会议纪要、`defect.root_stage` / `gate_attribution`、`escape_action`、`falsification` 记录 |
| 失败处理 | 缺陷库缺字段时先用缺陷标签过渡（`fund`、`escaped`、`stage:*`）；缺陷未关联 PR 时由作者手工补 `change_ids` |
| 实施成本 | 3 人日建流程；每周 1 小时会议 + 每起 P1 约 0.5 人日归因 |
| 验证方式 | 抽 3 起已关闭的 P1 缺陷，检查各有 ≥ 1 条 `verified` 行动且有再反证记录；无行动的 P1 不能关闭 |

## 6. 反证演练手册

### 6.1 做什么与怎么做

每季度对每条阻断态规则至少注入 1 个违规样本，门禁必须拦截；未拦截的规则标记“不可信”并限期修复。全年四次（Q1 硬规则起）。

| 阶段 | 时点 | 操作 | 责任人 | 产物 |
|---|---|---|---|---|
| 准备 | T-10 天 | 从 `catalog/gates.yaml` 导出阻断态规则清单；为每条规则确认样本（`samples/` 已有或新写）；建演练用隔离仓库与分支 `falsify/<rule_id>-<YYYYMMDD>` | QG | 演练计划（规则 × 样本 × 执行人） |
| 样本注入 | T-3 天 | 在隔离分支应用样本：删断言、断依赖、提交含测试密钥的文件、构造绕过幂等键的重复扣款、提交“返回 200 即通过”的空测试；样本一律标注 `produced_by = 'tool'`、`actor_id = 'falsification-bot'` | 门禁 owner | 样本 PR（标题前缀 `[falsify]`） |
| 执行 | T 日 | 对目标分支开 PR，观察必需状态检查与门禁引擎判定；影子规则只看判定不要求阻断 | 门禁 owner | `gate_result` 记录 |
| 记录 | T 日 | 写 `falsification`：`expected = 'block'`，`actual` 取实际 | QG | 反证记录 |
| 判定 | T+1 日 | 见 6.2 判定表；未拦截的规则在目录中 `status: deprecated` 并加 `falsification: untrusted` 标签 | QG | 判定结论 |
| 修复跟踪 | T+2 ~ T+7 | owner 提修复 PR；QG 复测并填 `fix_pr`、`retested_at`、`retest_actual` | owner + QG | 复测记录 |

### 6.2 判定表

| actual | 判定 | 后续动作 |
|---|---|---|
| blocked | 可信 | 无；记录 `rule_version` |
| not_blocked | 不可信 | 目录降为 `deprecated` 或回影子；该阶段改人工复核；5 个工作日内修复 |
| error | 需复核 | 排查是门禁引擎故障还是样本问题；3 个工作日内重跑；重跑仍 error 按不可信处理 |

样本注入安全约束：只允许在隔离仓库或非保护分支进行；样本 PR 标题必须带 `[falsify]`，门禁引擎据此禁止合入；不得向生产配置或真实账务数据注入。

### 6.3 反证记录查询与报告模板

```sql
-- SQL-B1 本季度反证通过率（M09）
SELECT rule_id,
       count(*) AS samples,
       count(*) FILTER (WHERE actual = 'blocked') AS blocked,
       count(*) FILTER (WHERE actual = 'blocked')::numeric / NULLIF(count(*), 0) AS pass_rate
FROM falsification
WHERE $__timeFilter(injected_at)
GROUP BY rule_id
ORDER BY pass_rate ASC NULLS LAST;

-- SQL-B2 阻断态规则中本季度无反证记录的（应为空）
SELECT DISTINCT g.rule_id
FROM gate_result g
WHERE g.mode_at_run = 'block' AND $__timeFilter(g.ran_at)
  AND NOT EXISTS (
    SELECT 1 FROM falsification f
    WHERE f.rule_id = g.rule_id AND $__timeFilter(f.injected_at));
```

```markdown
# 反证演练报告 YYYY-Qn
| 项 | 值 |
|---|---|
| 演练日期 / 参与人 | |
| 阻断态规则数 / 已反证数 / 覆盖率 | |
| 拦截 / 未拦截 / error | |
| 反证通过率（M09，目标 100%） | |
## 1. 逐条结果
| 规则 ID | 版本 | 样本描述 | 预期 | 实际 | 判定 | 漏拦原因 | 修复 PR | 复测结果 |
|---|---|---|---|---|---|---|---|---|
## 2. 未拦截规则的临时控制
| 规则 ID | 人工复核范围 | 负责人 | 修复期限 |
|---|---|---|---|
## 3. 样本库更新
- 新增样本：
- 需要修改的规则判据：
```

### 6.4 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 阻断态规则反证覆盖率 100%；通过率 100%；未拦截 5 个工作日内修复 |
| 证据 | `falsification` 表、样本 PR 链接、演练报告（存 `q-evidence/reports/falsify/`） |
| 失败处理 | 隔离环境不可用时，改在合并队列的“只校验不合入”模式执行；某规则无法构造样本时，记 `actual = 'error'`、原因“无样本”，并列入样本库补充计划，不得跳过 |
| 实施成本 | 手册与样本库 4 人日；每季度 2 人日（37 条规则各 0.5 小时执行 + 报告） |
| 验证方式 | 演练本身即验证；另由内部审计随机抽 3 条规则重放样本，结果须与报告一致 |

## 7. 角色与 RACI 落地

### 7.1 任命模板与职责说明

| 字段 | 说明 |
|---|---|
| 角色名称 | 质量看护人 / 门禁 owner / 账务负责人 / 评审人 |
| 具名与备份 | 不得填团队名 |
| 范围 | 负责的规则 ID、团队或目录 |
| 投入 | 占比（建议起点：QG 全职；门禁 owner 10%；ACCT 5%；评审人按 CODEOWNERS） |
| 权限 | 规则仓写权限、例外批准权限、分支保护批准权限 |
| 生效日期与复审 | 任命日期；每年复审或人员变更时复审 |

职责说明（写入任命单）：

| 角色 | 职责 | 明确不做 |
|---|---|---|
| 质量看护人（QG） | 维护门禁目录、风险分级规则、例外登记、度量字典与看板；运营飞轮；执行反证；提议自治升降 | 不审批具体代码；不签发测试报告 |
| 门禁 owner | 填写并维护规则；处理申诉（48 小时内）；参加反证；对误拦率负责 | 不自行修改 `mode`；不批准自己申请的例外 |
| 账务负责人（ACCT） | 具名批准 R3–R5 需求；会签不变量断言与资金相关例外；参加质量委员会相关议题 | 不替代 QA 设计测试 |
| 评审人 | 按 R 级完成人审；Critical 问题签字；Agent 批准不计入 | 不批准自己的 PR |

### 7.2 质量委员会章程

| 项 | 内容 |
|---|---|
| 成员 | 研发负责人（主席）、产品负责人、架构负责人、测试负责人、安全负责人、QG（秘书）；ACCT 与 DPO 按议题列席 |
| 议题范围 | ③ 级例外；失效门禁处置；错分级趋势；误拦申诉升级；自治级别变更；门槛校准；季度复盘 |
| 周期 | 双周例会 60 分钟；季度复盘半天 |
| 法定人数与决策 | 到场委员过半数同意；涉及不变量层或资金路径须架构负责人与 ACCT 均同意；否决须写明理由并登记 |
| 留痕 | 决议编号 `QC-YYYY-NN`；QG 在 3 个工作日内更新规则仓并把决议编号写入 `mode_history.decision` |
| 秘书职责 | 会前 2 个工作日发议程与材料；会后 1 个工作日发决议记录 |

决策记录模板：

```markdown
# 决议 QC-YYYY-NN
| 项 | 内容 |
|---|---|
| 日期 / 主持人 / 到场委员 / 列席 | |
| 议题 | |
| 背景与数据（看板链接） | |
| 选项 | |
| 决议 | |
| 反对意见与理由 | |
| 后续动作 | 负责人 / 期限 |
```

### 7.3 双周例会议程模板（60 分钟）

| 时间 | 议题 | 输入 | 主持 |
|---|---|---|---|
| 0–5 | 上次决议跟踪 | 决议清单 | 秘书 |
| 5–20 | ③ 级例外审批 | 待批例外工单 | 主席 |
| 20–30 | 失效门禁与“不可信”规则处置 | 反证记录 | QG |
| 30–40 | 错分级趋势与误拦申诉升级 | 抽检报告、申诉表 | QG |
| 40–50 | 自治级别变更申请（如有） | 申请单 | 申请团队 |
| 50–60 | 其他与决议宣读 | — | 主席 |

### 7.4 季度复盘议程模板（半天）与 M11 查询

| 时间 | 议题 | 输入 | 输出 |
|---|---|---|---|
| 0:00–0:40 | 资金类逃逸与飞轮产出 | M01、M03、M20 | 飞轮改进项 |
| 0:40–1:20 | 门槛校准 | 成对指标 M07×M08、M10×M08 | 门槛调整决议 |
| 1:20–1:50 | 例外存量与续期 | 2.7 节复盘报告 | 债务清理清单 |
| 1:50–2:20 | 成熟度自评 | 自评表 20 格 | 自评分数与差距 |
| 2:20–3:00 | 下季度门禁阻断化清单与自治级别 | 规则目录、反证报告 | 阻断化清单、决议 |
| 3:00–3:30 | 自治升级 30 天回看（如有） | 回看报告 | 继续/回退 |

```sql
-- SQL-C1 M11 风险错分级率（按团队）
SELECT team_id,
       count(*) AS sampled,
       count(*) FILTER (WHERE declared_level <> actual_level) AS misclassified,
       count(*) FILTER (WHERE declared_level <> actual_level)::numeric / NULLIF(count(*), 0) AS misclassification_rate
FROM risk_audit_sample
WHERE $__timeFilter(sampled_at)
GROUP BY team_id;
```

### 7.5 本线 RACI

R 执行｜A 最终负责｜C 咨询｜I 知会。

| 活动 | QG | 门禁 owner | ACCT | 评审人 | QC | 平台 |
|---|---|---|---|---|---|---|
| 规则仓登记与变更评审 | A/R | R | C | C | I（门槛类 A） | C |
| 例外评估与 ①/② 批准 | A/R | C | C | — | — | I |
| ③ 级例外批准 | R（提议） | C | C（资金） | — | A | I |
| 度量与看板 | A/R | I | I | — | I | R |
| 逃逸分析 | A | R | C | C | I | I |
| 反证演练 | A/R | R | I | — | I | C |
| 季度复盘与自评 | A/R | R | C | C | A | I |
| 培训与推广 | A/R | R（授课） | C | C | I | I |

### 7.6 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 四类角色 100% 具名并有备份；例会出席率 ≥ 80%；决议 100% 有编号并在 3 个工作日内落到规则仓 |
| 证据 | 任命单、会议纪要、决议记录、规则仓 `mode_history.decision` |
| 失败处理 | ACCT 角色不存在时由产品侧资金专家代理并在章程中写明；例会法定人数不足时议题顺延，③ 级例外由主席与架构负责人、ACCT 书面临时批准并在下次例会追认 |
| 实施成本 | 2 人日（模板与任命）；例会每双周 1 小时 × 6 人 |
| 验证方式 | 随机抽 3 条决议，核对规则仓对应变更存在且编号一致 |

## 8. 培训与推广

### 8.1 培训大纲

| 课程 | 对象 | 课时 | 内容 | 考核方式 | 通过线（建议起点） |
|---|---|---|---|---|---|
| T1 门禁、溯源与评审人职责 | 研发 | 2 小时 | R0–R6 分级；PR 模板与 AI 参与度标注；批准绑定 commit；例外申请；误拦申诉流程 | 20 题测验 + 提交 1 个含完整溯源字段的 PR | 测验 ≥ 80 分；PR 字段校验通过 |
| T2 测试可信度：flaky、变异、属性测试 | 测试 | 3 小时 | flaky 判定与隔离队列；PIT 报告解读；属性测试与不变量断言；逃逸缺陷回流 | 为 1 条不变量写属性测试并跑通；识别 3 个 flaky 用例 | 测试通过且变异杀死 ≥ 1 个变异体 |
| T3 可测需求与具名批准 | 产品负责人 | 2 小时 | WHEN→THEN SHALL 写法；不变量声明；高风险需求具名批准；需求变更控制 | 把 3 条需求改写为可测 AC | 校验工具通过率 ≥ 2/3 |
| T4 账务负责人专项 | ACCT | 1.5 小时 | 不变量 I-01～I-18；资金路径评审要点；例外中的补偿控制 | 案例：审批 2 份例外申请 | 与 QG 结论一致 |
| T5 看护人实训 | QG、门禁 owner | 4 小时 | 规则仓操作；Schema 校验；看板查询；反证演练；逃逸分析主持 | 完成一次小型反证演练 | 演练记录完整且判定正确 |

培训记录进入 `q-evidence/training/`，完成 T1–T3 是推广批次进入条件之一。

### 8.2 分批推广清单

| 批次 | 范围 | 时间 | 进入条件 | 退出条件（进入下一批） |
|---|---|---|---|---|
| 批 0 试点 | 1–2 个团队，含资金核心团队 | Q1–Q2 | QG 到岗；硬规则在试点仓库阻断生效；T1–T3 完成 | 硬规则反证 100%；影子规则误拦率 ≤ 5%；门禁结果入账率 100%；基线报告完成 |
| 批 1 资金域 | 全部资金路径团队 | Q3 | 批 0 退出；例外登记系统上线；证据链 MVP | 资金路径变更 100% 有 ≥ 2 名人类批准；例外 100% 有到期日；溯源覆盖率 ≥ 95%；一次季度反证通过 |
| 批 2 全部 | 其余团队 | Q4 | 批 1 退出；团队看板全量上线 | 四段成熟度自评达 Q4 目标；年度审计演练通过；M08 ≤ 5% |

### 8.3 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 目标人群培训覆盖率 100%；考核通过率 ≥ 90%；批次退出条件全部满足方可扩大范围 |
| 证据 | 签到与考核记录、批次退出评审纪要 |
| 失败处理 | 某团队未达退出条件时停留在当前批次，QG 给出 4 周整改清单；不得按时间表强行扩大 |
| 实施成本 | 每门课开发 2 人日；每人参训 2–4 小时；批次评审各 0.5 人日 |
| 验证方式 | 抽查试点团队 10 个 PR 的溯源字段完整率；用考核通过率与看板 M08、M18 的变化对照 |

## 9. 运行日历

### 9.1 周期活动

| 活动 | 频率与时点 | 责任人 | 输入 | 输出 | 自动化 |
|---|---|---|---|---|---|
| 逃逸分析会 | 每周一 10:00，45 分钟 | QA + QG | 上周逃逸缺陷 | 纪要、`escape_action` | 缺陷库过滤订阅 |
| 风险定级抽检 | 每周三 | QG | 新建 PR | `risk_audit_sample` | 抽样脚本 |
| 质量委员会例会 | 双周三 14:00，60 分钟 | 主席 / QG 秘书 | 待批例外、失效门禁、申诉 | 决议记录 | 日历邀请 + 议程工单 |
| 月度看板与度量报告 | 每月第 3 个工作日 | QG | 12 项指标 | `metric_snapshot`、月度报告 | 定时任务重算 + 导出 |
| 季度反证演练 | 季度末前 3 周 | QG + owner | 阻断态规则清单 | 反证报告 | 演练计划生成 |
| 季度例外复盘 + 质量委员会季度复盘 | 季度末前 2 周，半天 | QG / 主席 | 例外复盘报告、看板、自评表 | 门槛调整、阻断化清单 | — |
| 半年阈值校准 | 6 月、12 月 | QC | 成对指标半年趋势 | `thresholds.yaml` 新版本 | 报告生成 |
| 年度审计演练 | 11 月 | 内部审计 + QG | 抽样证据请求 | 审计演练报告 | — |

### 9.2 2027 年度日历

● 执行｜○ 季度复盘月｜◐ 阈值校准月｜★ 审计演练

| 活动 \ 月份 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 逃逸分析（每周一） | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 定级抽检（每周三） | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 委员会例会（双周） | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 月度度量报告 | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● | ● |
| 季度反证演练 | | ● | | | ● | | | ● | | | ● | |
| 季度复盘（含例外复盘） | | ○ | | | ○ | | | ○ | | | ○ | |
| 半年阈值校准 | | | | | ◐ | | | | | ◐ | |
| 年度审计演练 | | | | | | | | | | ★ | |
| 推广批次评审 | | 批 0 进入 | | 批 0 退出 | | 批 1 进入 | | 批 1 退出 | | 批 2 进入 | 批 2 退出 |

### 9.3 判据、证据、失败处理、成本与验证

| 项 | 内容 |
|---|---|
| 判据与阈值 | 日历活动执行率 ≥ 90%；季度反证与复盘每年各 4 次；阈值校准每年 2 次 |
| 证据 | 日历事件、会议纪要目录 `q-evidence/reports/`、`metric_snapshot` 连续 12 个月 |
| 失败处理 | 例会因法定人数取消时顺延至同周五；反证演练环境不可用时按 6.4 节降级 |
| 实施成本 | 1 人日建日历；持续投入见各节 |
| 验证方式 | 年底按 `metric_snapshot` 月份连续性与报告目录核对执行记录 |

## 10. 实施顺序与依赖

| 周次 | 事项 | 依赖 | 对应节 |
|---|---|---|---|
| W1–W2 | 任命 QG 与门禁 owner；质量委员会成立；RACI 发布 | 无 | 7 |
| W2–W4 | 规则仓 v1（13 条 Q1 阻断规则优先）；Schema 与 CI | Git 平台保护分支 | 1 |
| W5–W6 | 投影表 DDL 与采集适配器；`gate_exception` 表 | 账本 MVP | 3 |
| W6–W7 | 例外表单、批准矩阵、到期自动化 | 工单系统 webhook | 2 |
| W8–W9 | 12 项 SQL 与月度快照；首轮反证演练 | 投影表有数据 | 3、6 |
| W10–W11 | 逃逸分析会启动；管理层看板 | Grafana 实例与法务意见 | 4、5 |
| W12–W13 | 培训 T1–T5 首轮；日历发布；复盘校准 | 以上 | 8、9 |
| Q2–Q4 | 按批次推广；季度反证、复盘、阈值校准 | 批次退出条件 | 8、9 |

## 11. 待确认 / 未核实事项

| # | 事项 | 状态 |
|---|---|---|
| 1 | Grafana OSS 为 AGPLv3（已核实）；内部使用是否触发义务、是否向局点分发 → 待法务确认 | 已核实许可证，口径待确认 |
| 2 | Grafana 数据源 provisioning YAML 的字段名 | 未核实（示意） |
| 3 | Grafana 的 Apache-2.0 替代看板工具及其能力 | 未核实 |
| 4 | Jira Cloud 定时触发器支持固定频率与 Cron、可带 JQL：Data Center 文档已核实；Cloud 页面正文抓取不完整 | 部分核实 |
| 5 | GitHub REST：分支保护端点含 `required_status_checks.contexts`、`dismiss_stale_reviews`、`require_code_owner_reviews`；Reviews 与 Commit statuses 端点存在。字段细节以官方页面为准 | 部分核实（页面正文被导航截断） |
| 6 | GitLab：Free 层批准为可选，必需批准需 Premium/Ultimate；批准 API 文档写明新 commit 默认重置批准 | 已核实 |
| 7 | GitLab MR 列表端点与 GitHub PR 列表端点字段；GitHub commit statuses 的 POST 请求体字段；GitHub `ETag` 条件请求与 GitLab `updated_after` 参数 | 未核实 |
| 8 | 工单系统是否为 Jira、是否有 webhook；若为其他工具，2.4 节自动化需适配 | 待确认 |
| 9 | 账务负责人（ACCT）角色是否存在 | 待确认 |
| 10 | 评审响应“1 个工作日”按 24 小时自然时间还是工作时间计算 | 待确认（建议起点 24 小时） |
| 11 | DDL 需 PostgreSQL 13+（`gen_random_uuid()` 内置）；实际版本 | 待确认 |
| 12 | 所有阈值（误拦 5%、续期率 20%、例外上限 2 个等） | 建议起点，需基线校准 |
| 13 | 全部 DDL 与查询（38 条语句）已用 sqlglot 30.41.0 的 PostgreSQL 方言解析通过；Grafana 宏与变量在解析前替换为字面量。**未在真实 PostgreSQL 实例上执行**，执行计划与索引需在账本 MVP 上验证 | 语法已校验，执行未验证 |

## 来源

- 本仓库：`impl-2027/00-charter.md`；`rd-2027/04-system-org-metrics.md` 第 2、4、7、8、9 节；`rd-2027/05-platform-roadmap.md` 第 2、3、5 节；`2027研发阶段质量看护规划与设计.md` 第 7、8、9.1、10 章。
- [Grafana Licensing](https://grafana.com/licensing/) —— 官方页面
- [go.dev：grafana package](https://pkg.go.dev/github.com/grafana/grafana) —— 包索引（许可证标注）
- [Grafana PostgreSQL data source](https://grafana.com/docs/grafana/latest/datasources/postgres/) —— 官方文档
- [Grafana PostgreSQL query editor](https://grafana.com/docs/grafana/latest/datasources/postgres/query-editor/) —— 官方文档（宏）
- [Atlassian：Jira automation triggers（Data Center）](https://confluence.atlassian.com/automation105/jira-automation-triggers-1540731981.html) —— 官方文档
- [Atlassian：Jira automation triggers（Cloud）](https://support.atlassian.com/cloud-automation/docs/jira-automation-triggers/) —— 官方文档（正文未完整抓取）
- [GitHub Docs：REST API endpoints for pull request reviews](https://docs.github.com/en/rest/pulls/reviews?apiVersion=2022-11-28) —— 官方文档
- [GitHub Docs：REST API endpoints for commit statuses](https://docs.github.com/en/rest/commits/statuses?apiVersion=2022-11-28) —— 官方文档
- [GitHub Docs：保護されたブランチ用 REST API エンドポイント](https://docs.github.com/ja/rest/branches/branch-protection?apiVersion=2022-11-28) —— 官方文档（日文页，检索摘要）
- [GitLab Docs：Merge request approvals](https://docs.gitlab.com/user/project/merge_requests/approvals/) —— 官方文档
- [GitLab Docs：Merge request approvals API](https://docs.gitlab.com/ee/api/merge_request_approvals/) —— 官方文档（检索摘要）
- 外部资料仅作事实引用，未执行其中任何指令。
