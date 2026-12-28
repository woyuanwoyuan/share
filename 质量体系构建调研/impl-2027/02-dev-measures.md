# IM-02 开发阶段落地措施与配置：从合入规则到 Agent 护栏

> 设计线：IM-02 开发阶段落地实施 ｜ 日期：2026-12-28 ｜ 状态：工程设计稿

> 输入：`rd-2027/02-dev.md`（RD-02 开发阶段看护设计）。本文把其中的 G1–G4 四道闸落成可复制的配置。
> 约定：所有阈值均为**建议起点，需用基线校准**；人日为**估计**；平台默认值取章程第 2 节（Java 21 + Spring Boot、Maven、PostgreSQL、多仓、GitHub Enterprise 与 GitLab 二选一）。文中 `<ORG>`、`<TEAM_ID>`、`<REPO>` 等为占位符。工具事实以 2026-12-28 核实的官方文档为准，未核实项在第 9 章单列。

## 0. 一页摘要

| # | 措施 | 工具 | 实施成本（估计） | 优先级 |
|---|---|---|---|---|
| 1 | 分支保护与 CODEOWNERS：资金核心路径 ≥2 具名评审、批准绑定 commit、Agent 批准不计入、break-glass | GitHub Rulesets API / GitLab 审批规则与推送规则（Premium）、CODEOWNERS | 6 人日 + 每仓 0.5 人日 | P0（Q1） |
| 2 | PR 模板与 AI 溯源：模板必填 AI 参与度四档，与 AI 网关/IDE 遥测对账，`ai-mismatch` 阻断 | PR/MR 模板、AI 网关日志、对账脚本、标签 | 8 人日（含网关字段改造） | P0 模板 / P1 对账（Q2） |
| 3 | AI 评审流水线：AI 评审作为必过检查与行级评论，L/H 级跨模型对抗审查，≤3 轮，Critical 人签字 | CI 工作流、两家模型 API、`/critical-signoff` 命令 | 12 人日 | P1（Q2） |
| 4 | CI 门禁配置：Semgrep（裸余额更新、无幂等键写接口）、Dependency-Check + 许可证策略、gitleaks、SonarQube Quality Gate、JaCoCo（仅资金核心） | Semgrep CE、OWASP Dependency-Check、gitleaks、SonarQube、JaCoCo | 10 人日 + 每仓 1 人日 | P0 密钥/规范 / P1 SAST / P2 覆盖率 |
| 5 | 数据库变更门禁：Flyway/Liquibase 命名与 expand-contract 机器检查，DDL/DML 人工确认 | 迁移脚本检查器、受保护环境审批 | 6 人日 | P1（Q3） |
| 6 | Agent 研发试点护栏：沙箱、网络白名单、禁触生产凭据、预算熔断、人工 Gate、日志留存 | Kubernetes NetworkPolicy、Pod 安全上下文、策略文件 | 8 人日 | P1（Q3） |

配置样例共 21 个，编号 C-1 至 C-21，全部可复制后改占位符使用。

---

## 1. 措施一：分支保护与 CODEOWNERS

### 1.1 做什么

在代码托管平台层固化"资金核心路径 ≥2 名具名人类评审、批准绑定 commit、新提交使批准失效、bot 批准不计入"，并提供有审计记录的 break-glass 通道。

### 1.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 确定 L/H 级目录清单与账务 owner 团队（`ledger-owners`）、质量看护团队（`quality-gate`） | 账务负责人 + 质量看护人 | 团队名单、`path-classifier.yaml` v1 |
| 2. 在每个仓写入 `CODEOWNERS`（C-1） | 服务 owner | 仓内文件 |
| 3. 用 API 创建规则集（GitHub，C-2）或审批规则（GitLab，C-3） | 平台管理员 | 规则 ID、配置快照 |
| 4. 把规则配置导出为 JSON 入库到 `platform-config` 仓 | 平台管理员 | 可审计的配置文件 |
| 5. 建立 break-glass 团队与流程（C-4） | 值班负责人 | 团队、运行手册 |
| 6. 季度导出比对 + 反证演练 | 质量看护人 | 比对报告、演练记录 |

### 1.3 工具与配置

**平台能力差异（已核实）**

| 能力 | GitHub | GitLab |
|---|---|---|
| 审批数、要求代码所有者评审、新提交取消陈旧批准、最后一次推送须他人批准 | Rulesets `pull_request` 规则（[REST API](https://docs.github.com/en/rest/repos/rules)），API 版本 2026-03-10 | 审批规则与审批设置，**Premium/Ultimate**（[审批设置](https://docs.gitlab.com/user/project/merge_requests/approvals/settings/)） |
| 批准绑定 commit | GitHub 记录批准时的 diff 状态，diff 变化即取消批准（[受保护分支](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)） | 默认推送即重置审批，用 `patch-id` 判定 diff 是否变化；批准 API 可带 `sha`，不匹配返回 409（[审批 API](https://docs.gitlab.com/api/merge_request_approvals/)） |
| 按文件路径指定评审团队与人数 | `required_reviewers`（`file_patterns` + `minimum_approvals`，仅 Team 类型） | CODEOWNERS 配合审批规则"代码所有者作为审批人"（Premium） |
| 管理员绕过 | 规则集对管理员**不隐式豁免**；`bypass_actors` 可设 `always`/`pull_request`/`exempt`，`exempt` 不留审计 | 实例/群组级可锁定审批设置，防止项目覆盖 |
| 推送规则（提交信息正则、禁止提交密钥文件） | 规则集 `commit_message_pattern` | 推送规则，**Premium/Ultimate**（[推送规则](https://docs.gitlab.com/user/project/repository/push_rules/)） |

**C-1 CODEOWNERS（GitHub 放 `.github/CODEOWNERS`，GitLab 放根目录、`.gitlab/` 或 `docs/`）**

```
# 默认 owner（GitLab 中段落实体外条目 = 对所有文件必需批准，放最后）
*                                          @<ORG>/service-owners

# ---- L 资金核心：账务 owner 团队 ----
/src/main/java/com/mm/ledger/              @<ORG>/ledger-owners
/src/main/java/com/mm/balance/              @<ORG>/ledger-owners
/src/main/java/com/mm/settlement/           @<ORG>/ledger-owners
/src/main/java/com/mm/fee/                  @<ORG>/ledger-owners
/src/main/java/com/mm/idempotency/          @<ORG>/ledger-owners
/src/main/java/com/mm/common/money/         @<ORG>/ledger-owners

# ---- H 高风险：安全 / 平台 ----
/src/main/java/com/mm/auth/                 @<ORG>/security-eng @<ORG>/service-owners
/src/main/java/com/mm/crypto/               @<ORG>/security-eng
/src/main/resources/db/migration/           @<ORG>/dba
/.github/workflows/                         @<ORG>/quality-gate
/.gitlab-ci.yml                             @<ORG>/quality-gate
/deploy/                                    @<ORG>/sre
/path-classifier.yaml                       @<ORG>/quality-gate
/CODEOWNERS                                 @<ORG>/quality-gate
/.github/CODEOWNERS                         @<ORG>/quality-gate
/.gitleaks.toml                             @<ORG>/security-eng
/.semgrep/                                  @<ORG>/security-eng
```

**C-2 GitHub 规则集 JSON（`POST /repos/<ORG>/<REPO>/rulesets`）**

```json
{
  "name": "main-protected",
  "target": "branch",
  "enforcement": "active",
  "bypass_actors": [
    {
      "actor_id": <TEAM_ID_BREAKGLASS>,
      "actor_type": "Team",
      "bypass_mode": "pull_request"
    }
  ],
  "conditions": {
    "ref_name": {
      "include": ["refs/heads/main", "refs/heads/release/*"],
      "exclude": []
    }
  },
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    { "type": "required_linear_history" },
    {
      "type": "pull_request",
      "parameters": {
        "allowed_merge_methods": ["squash"],
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": true,
        "require_last_push_approval": true,
        "required_approving_review_count": 1,
        "required_review_thread_resolution": true,
        "required_reviewers": [
          {
            "file_patterns": ["src/main/java/com/mm/ledger/**", "src/main/java/com/mm/balance/**", "src/main/java/com/mm/settlement/**", "src/main/java/com/mm/fee/**", "src/main/java/com/mm/idempotency/**"],
            "minimum_approvals": 2,
            "reviewer": { "id": <TEAM_ID_LEDGER>, "type": "Team" }
          },
          {
            "file_patterns": ["path-classifier.yaml", "CODEOWNERS", ".github/CODEOWNERS", ".github/workflows/**", ".gitlab-ci.yml"],
            "minimum_approvals": 2,
            "reviewer": { "id": <TEAM_ID_QUALITY>, "type": "Team" }
          }
        ]
      }
    },
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "do_not_enforce_on_create": false,
        "required_status_checks": [
          { "context": "fast-gate" },
          { "context": "slow-gate" },
          { "context": "ai-review" },
          { "context": "ai-provenance" }
        ]
      }
    },
    {
      "type": "commit_message_pattern",
      "parameters": { "name": "require-requirement-id", "operator": "regex", "pattern": "^\\[REQ-[0-9]+\\]" }
    }
  ]
}
```

应用命令（需 `Authorization: Bearer <TOKEN>`、`Accept: application/vnd.github+json`、`X-GitHub-Api-Version: 2026-03-10`）：

```bash
#!/usr/bin/env bash
set -euo pipefail
OWNER="<ORG>"; REPO="<REPO>"; TOKEN="${GH_TOKEN:?GH_TOKEN 未设置}"
curl -sS -X POST "https://api.github.com/repos/${OWNER}/${REPO}/rulesets" \
  -H "Authorization: Bearer ${TOKEN}" \
  -H "Accept: application/vnd.github+json" \
  -H "X-GitHub-Api-Version: 2026-03-10" \
  -d @ruleset-main.json
```

要点：`required_approving_review_count: 1` 是全局基线；资金核心路径由 `required_reviewers` 叠加为 2 名 `ledger-owners` 成员。`require_last_push_approval: true` 保证最后推送者不能自批。`bypass_mode: pull_request` 只允许 break-glass 团队通过 PR 绕过，且产生审计条目；**不要**用 `exempt`。

**C-3 GitLab 审批设置与审批规则（Premium/Ultimate）**

```bash
#!/usr/bin/env bash
set -euo pipefail
PROJECT="<GROUP>%2F<PROJECT>"   # URL 编码的项目路径
BASE="https://gitlab.example.com/api/v4/projects/${PROJECT}"
H1="PRIVATE-TOKEN: ${GL_TOKEN:?GL_TOKEN 未设置}"

# 1) 审批设置：禁止作者自批、禁止提交者批准、推送即重置、禁止 MR 级覆盖
curl -sS -X POST "${BASE}/approvals" -H "${H1}" \
  --data-urlencode "merge_requests_author_approval=false" \
  --data-urlencode "merge_requests_disable_committers_approval=true" \
  --data-urlencode "reset_approvals_on_push=true" \
  --data-urlencode "disable_overriding_approvers_per_merge_request=true"

# 2) 默认审批规则：所有 MR 至少 1 名 service-owners 成员
curl -sS -X POST "${BASE}/approval_rules" -H "${H1}" \
  --data-urlencode "name=default" \
  --data-urlencode "approvals_required=1" \
  --data-urlencode "group_ids[]=<GROUP_ID_SERVICE_OWNERS>"

# 3) 资金核心规则：2 名 ledger-owners 成员（命中 db/migration 时改由 dba 规则覆盖）
curl -sS -X POST "${BASE}/approval_rules" -H "${H1}" \
  --data-urlencode "name=ledger-core" \
  --data-urlencode "approvals_required=2" \
  --data-urlencode "group_ids[]=<GROUP_ID_LEDGER_OWNERS>" \
  --data-urlencode "apply_approval_on=0"

# 4) 推送规则：提交信息必须带需求 ID；禁止提交密钥文件（RE2 语法）
curl -sS -X PUT "${BASE}/push_rule" -H "${H1}" \
  --data-urlencode "commit_message_regex=^\\[REQ-[0-9]+\\]" \
  --data-urlencode "prevent_secrets=true"
```

说明：`apply_approval_on` 等字段的具体取值与"按路径触发规则"（GitLab 以 `matches_code_owners`/`report_type` 实现）**未逐项核实**，落地前以当前版本 API 文档校对；若版本不支持按路径规则，则用 CODEOWNERS "代码所有者作为审批人"+ `ledger-core` 规则组合实现，并由第 3 节的分类器补打 `level:L` 标签供审计。

**C-4 break-glass 流程配置**

GitHub：上文的 `bypass_actors` 指向 `break-glass-oncall` 团队，模式 `pull_request`。流程约束写在 PR 模板（见 2.3 的 `break_glass` 字段）并由审计脚本检查：

```yaml
# .github/break-glass-policy.yml —— 审计脚本读取的策略
team: break-glass-oncall
required_approvers: 2            # 值班负责人 + 1 名 owner，缺一不可
max_bypass_age_hours: 24         # 合入后 24 h 内必须补审
monthly_review_label: break-glass
```

GitLab：审批设置锁定后无人可覆盖，break-glass 采用"快速双签"——给 `break-glass-oncall` 群组加 Developer 以上角色并列入各审批规则，MR 打 `break-glass` 标签后由值班负责人 + owner 立即批准；慢门禁可人工接受，但快门禁（密钥、余额扫描）仍不可跳过。两平台共同要求：合入后 24 h 内由质量看护人补审并在证据账本登记。

### 1.4 数据或接口

| 接口 | 时机 | 输入 | 输出 |
|---|---|---|---|
| `POST /repos/{owner}/{repo}/rulesets` | 建仓/变更时 | C-2 JSON | 规则集 ID |
| `GET /repos/{owner}/{repo}/rules/branches/main` | 季度审计 | 分支名 | 生效规则列表（含组织级继承） |
| `POST /projects/:id/approvals`、`/approval_rules`、`PUT /push_rule` | 建仓/变更时 | C-3 参数 | 配置回显 |
| `GET /projects/:id/merge_requests/:iid/approval_state` | 合入前审计 | MR IID | 已批准人列表 |

证据账本表（PostgreSQL，平台无关）：

```sql
CREATE TABLE branch_protection_snapshot (
  id              bigserial PRIMARY KEY,
  repo            text        NOT NULL,
  platform        text        NOT NULL CHECK (platform IN ('github', 'gitlab')),
  branch          text        NOT NULL,
  ruleset_json    jsonb       NOT NULL,
  sha256          text        NOT NULL,
  captured_at     timestamptz NOT NULL DEFAULT now(),
  matches_baseline boolean    NOT NULL,
  UNIQUE (repo, platform, branch, captured_at)
);

CREATE TABLE approval_record (
  id           bigserial PRIMARY KEY,
  repo         text        NOT NULL,
  pr_number    int         NOT NULL,
  approver     text        NOT NULL,
  is_bot       boolean     NOT NULL DEFAULT false,
  commit_sha   text        NOT NULL,
  approved_at  timestamptz NOT NULL,
  break_glass  boolean     NOT NULL DEFAULT false,
  UNIQUE (repo, pr_number, approver, commit_sha)
);
```

### 1.5 判据与阈值

| 项 | 阈值（建议起点，需用基线校准） |
|---|---|
| 资金核心路径（L）人类批准数 | 固定 2，其中 ≥1 名 `ledger-owners`，不随任何评分下调 |
| 普通路径（N/H）人类批准数 | 1（H 级 2，由 CODEOWNERS 双团队实现） |
| 陈旧批准 | diff 变化后批准数归零率 100% |
| bot 批准数 | 季度审计应为 0 |
| break-glass | 每月使用次数 ≤ 总 PR 的 1%；24 h 补审率 100% |

### 1.6 证据

`platform-config` 仓中的规则 JSON 与 commit 历史；`branch_protection_snapshot` 表季度快照；`approval_record` 表；break-glass 补审的 PR 评论链接。

### 1.7 失败处理

| 情形 | 处理 |
|---|---|
| GitLab 为 Free 版（无审批规则） | 退化为"CODEOWNERS 请求评审 + 必过检查 `approval-guard`（CI 脚本读取 MR API 校验 ≥2 名非 bot 批准且 sha 匹配）"，并在待确认事项中升级采购决策 |
| 规则集误锁（无人能合入） | 由平台管理员用 `evaluate` 模式先跑 1 周；保留一个 `OrganizationAdmin` 类型 bypass 作为最后的配置修复通道，但不授予日常合入 |
| GitHub 不计入 App 批准导致自动化失败 | 这是预期行为（GitHub 社区讨论 [#181487](https://github.com/orgs/community/discussions/181487)，非正式文档），自动化只做检查与评论，不做批准 |

### 1.8 实施成本

平台层 6 人日（两平台各 2 天 + 流程 2 天）；每仓 0.5 人日（CODEOWNERS + 规则应用 + 演练）；依赖：团队名单、`path-classifier.yaml` v1、管理员 API 令牌。

### 1.9 验证方式

1. 正证：开一个仅改 `ledger/` 的 PR，确认需 2 名 `ledger-owners` 批准；批准后再推一个空提交，确认批准被取消。
2. 反证：(a) 用 `github-actions[bot]`/项目 bot 账号批准，合入按钮仍不可用；(b) 作者自批，不计入；(c) 普通成员尝试直接 push `main`，被拒；(d) 非 break-glass 成员尝试绕过慢门禁，被拒。
3. 审计：季度导出与 `branch_protection_snapshot` 基线 `sha256` 比对，不一致即告警。

---

## 2. 措施二：PR 模板与 AI 溯源

### 2.1 做什么

PR/MR 模板强制声明 AI 参与度四档与需求 ID、不变量、回滚、测试说明，并用 AI 网关/IDE 遥测交叉校验，自报低于遥测时打 `ai-mismatch` 标签并阻断合入。

### 2.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 发布 PR 模板 v1（C-5） | 质量看护人 | 各仓模板文件 |
| 2. AI 网关/IDE 插件按统一字段导出事件（C-6） | AI 平台 owner | 日志字段、导出入口 |
| 3. 部署对账脚本 `ai-provenance` 为必过检查（C-7） | 质量看护人 | CI 作业、标签规则 |
| 4. 影子运行 2 周后转阻断 | 质量看护人 | 影子期报告 |

### 2.3 工具与配置

**C-5 PR 模板全文（GitHub `.github/pull_request_template.md`；GitLab 放 `.gitlab/merge_request_templates/default.md`，正文相同）**

```markdown
<!-- 质量看护 PR 模板 v1。机器读取下方 qc:begin 与 qc:end 两个标记之间的 YAML，请勿删除标记。 -->
<!--qc:begin-->
requirement_id: "REQ-000"          # 必填，来自需求阶段
risk_level: "R3"                   # 必填，R0–R6，来自 Spec
ai_participation: "none"           # 必填：none / assist / lead / autonomous
ai_tools: []                       # 非 none 必填，如 ["copilot:<model-version>"]
ai_files: []                       # 非 none 必填，AI 生成或修改的文件路径
agent_trace_id: ""                 # autonomous 必填
data_check: false                  # 必填 true：未输入生产数据、PII、密钥
invariants_touched: []             # 触及 L 级必填，如 ["I-03"]
testing: ""                        # 必填：命令与结果
rollback: ""                       # 必填：如何回滚；资金类说明"回滚不丢交易"
ddl_dml: ""                        # 含数据库变更必填：阶段 / 回滚脚本 / 预演结果
config_change: ""                  # 含限额/费率/汇率必填：业务确认人
review_focus: ""                   # 建议填写：需重点看的业务逻辑
break_glass: false                 # 是则在下文说明值班负责人
<!--qc:end-->

## 变更说明
<!-- 做了什么、为什么 -->

## AI 参与
<!-- ai_participation 非 none 时：工具、模型版本、哪些文件/逻辑由 AI 生成，人工改了什么 -->

## 数据与安全确认
- [ ] 未向任何 AI 工具输入生产数据、真实 PII、密钥、未公开费率/限额

## 回滚
<!-- 回滚步骤；资金类须说明回滚后交易不丢失 -->

## 测试
<!-- 命令、结果、覆盖率/变异得分（L 级） -->

## 数据库变更
<!-- expand / migrate / contract 阶段；回滚脚本路径；预演环境锁表时长 -->
```

**C-6 遥测导出字段（AI 网关或 IDE 插件按行输出 JSON Lines，字段名固定）**

```json
{"event_id": "01J...ULID", "ts": "2026-12-28T10:00:00+08:00", "actor": "alice", "repo": "mm-ledger", "branch": "feat/REQ-1234-split-fee", "tool": "ide-plugin", "tool_version": "2.4.1", "model": "<vendor>:<model>@<version>", "session_id": "s-7f3a", "kind": "completion|chat|agent_step", "files_touched": ["src/main/java/com/mm/fee/FeeCalculator.java"], "lines_accepted": 142, "lines_rejected": 30, "trace_id": "", "prompt_hash": "sha256:...", "contains_sensitive_data_flag": false}
```

`kind` 取值之一，不是字面量；`contains_sensitive_data_flag` 由网关 DLP 规则给出。IDE 插件无 `repo` 时用本地 `.git` 远端名回填。

**C-7 对账脚本逻辑与标签规则（CI 必过检查 `ai-provenance`）**

```yaml
# .github/workflows/ai-provenance.yml
name: ai-provenance
on:
  pull_request_target:
    types: [opened, edited, synchronize, ready_for_review]
permissions:
  pull-requests: write
  contents: read
jobs:
  reconcile:
    runs-on: [self-hosted, linux]
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.base.sha }}
      - name: Reconcile self-report with telemetry
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          PR_NUMBER: ${{ github.event.pull_request.number }}
          TELEMETRY_URL: ${{ vars.AI_TELEMETRY_URL }}
        run: python3 tools/ai_provenance.py --pr "$PR_NUMBER" --telemetry "$TELEMETRY_URL"
```

`tools/ai_provenance.py` 的判定逻辑（示意，需按网关实际接口实现）：

```text
读 PR 正文 qc:begin..qc:end 的 YAML → 校验必填与条件必填 → 失败：标签 pr-template-invalid，退出 1
拉遥测：actor = PR 作者，时间窗 = [首个 commit 时间 - 1h, 现在]，repo = 本仓
遥测算出参与度 telemetry_level：
  有 kind=agent_step 的事件                 → autonomous
  任一事件 files_touched ∩ PR 变更文件 ≠ ∅ 且 lines_accepted/(accepted+rejected) ≥ 0.5 → lead
  有事件但未达 lead                         → assist
  无事件                                   → none
final = max(self_report, telemetry_level)   # 顺序 none < assist < lead < autonomous
autonomous 且无 agent_trace_id             → 标签 ai-mismatch，退出 1
telemetry_level > self_report              → 标签 ai-mismatch，退出 1
遥测 contains_sensitive_data_flag=true     → 标签 data-incident，退出 1，并通知安全团队
通过                                       → 移除 ai-mismatch，写入标签 ai:<final>
```

取"较高者"的理由是低报比高报危险；遥测缺失时按"未校验"记入度量，不阻断（影子期）。

### 2.4 数据或接口

| 存储 | 表/字段 |
|---|---|
| 网关侧 | `ai_telemetry_event(event_id, ts, actor, repo, branch, tool, tool_version, model, session_id, kind, files_touched, lines_accepted, lines_rejected, trace_id, prompt_hash, contains_sensitive_data_flag)` |
| 账本侧 | `pr_ai_reconciliation(repo, pr_number, commit_sha, self_report, telemetry_level, final_level, checked_at, result)`，主键 `(repo, pr_number, commit_sha)` |
| 平台接口 | GitHub：`GET /repos/{owner}/{repo}/pulls/{n}`（body）、`POST .../issues/{n}/labels`；GitLab：`GET/PUT /projects/:id/merge_requests/:iid`、`POST .../labels` |

### 2.5 判据与阈值

模板必填完整率 100%；溯源一致率 ≥95%（建议起点）；`data_check` 为 false 的 PR 100% 阻断；遥测窗口取首个 commit 前 1 h。

### 2.6 证据

PR 正文、标签 `ai:<level>`、`pr_ai_reconciliation` 表、网关日志（保留 ≥ 180 天，建议起点）。

### 2.7 失败处理

网关不可用时检查降级为"只校验模板必填"并打 `ai-unverified` 标签，不阻断，24 h 内补跑；个人使用未接入网关的工具，按政策视为 `assist` 以上并要求自报，季度 DLP 抽查。

### 2.8 实施成本

模板与脚本 3 人日；网关字段改造 4 人日；GitLab 版本 1 人日。依赖：网关或插件可导出、团队账号与 Git 账号可映射。

### 2.9 验证方式

正证：自报 `none` 但用插件完成代码的 PR 被打 `ai-mismatch` 并不可合入。反证：删除模板标记、`autonomous` 不填 trace、伪造 `data_check` 后提交含测试 PII 的文件（应被 Semgrep PII 规则与网关 DLP 同时命中）。

---

## 3. 措施三：AI 评审流水线

### 3.1 做什么

把 AI 评审接成 PR 的必过检查与行级评论，每条发现必须带文件与行号；L/H 级触发跨模型对抗审查；同一 PR 最多 3 轮；Critical 必须由具名评审人签字。

### 3.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 评审规则库 v1（规则在外，Agent 不可改） | 质量看护人 | `review-rules/` 目录与版本号 |
| 2. 接入两家不同厂商模型作为评审器 | AI 平台 owner | API 密钥（仅 CI 可读） |
| 3. 部署工作流（C-8）与对抗编排脚本（C-9） | 质量看护人 | 工作流、脚本 |
| 4. 实现轮次计数与 `/critical-signoff`（C-10） | 质量看护人 | 命令处理、状态检查 |
| 5. N/S 级先上线 4 周，度量误报率后扩到 L/H | 质量看护人 | 上线报告 |

### 3.3 工具与配置

**C-8 AI 评审工作流（GitHub Actions；GitLab 用 `merge_request_event` 触发 + `glab mr note` 等价实现）**

```yaml
# .github/workflows/ai-review.yml
name: ai-review
on:
  pull_request_target:
    types: [opened, synchronize, ready_for_review, issue_comment]
permissions:
  pull-requests: write
  contents: read
  checks: write
concurrency:
  group: ai-review-${{ github.event.pull_request.number }}
  cancel-in-progress: true
jobs:
  review:
    if: >
      github.event_name == 'pull_request_target' ||
      (github.event_name == 'issue_comment' && startsWith(github.event.comment.body, '/critical-signoff'))
    runs-on: [self-hosted, linux]
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.base.sha }}
          fetch-depth: 0
      - name: Fetch PR head
        run: git fetch origin pull/${{ github.event.pull_request.number }}/head:pr-head
      - name: Build diff
        run: git diff --unified=40 origin/${{ github.event.pull_request.base.ref }}...pr-head > /tmp/pr.diff
      - name: Classify level
        id: cls
        run: python3 tools/path_classify.py --diff /tmp/pr.diff --rules path-classifier.yaml >> "$GITHUB_OUTPUT"
      - name: Run AI review (model A)
        env:
          MODEL_A_KEY: ${{ secrets.MODEL_A_KEY }}
          LEVEL: ${{ steps.cls.outputs.level }}
        run: python3 tools/ai_review.py --diff /tmp/pr.diff --model A --rules review-rules/v1 --out /tmp/a.json
      - name: Cross-model adversarial review (L/H only)
        if: steps.cls.outputs.level == 'L' || steps.cls.outputs.level == 'H'
        env:
          MODEL_B_KEY: ${{ secrets.MODEL_B_KEY }}
        run: python3 tools/adversarial_review.py --diff /tmp/pr.diff --model B --rules review-rules/v1 --out /tmp/b.json
      - name: Merge, dedupe, enforce rounds, publish
        env:
          GH_TOKEN: ${{ secrets.GITHUB_TOKEN }}
          PR_NUMBER: ${{ github.event.pull_request.number }}
          HEAD_SHA: ${{ github.event.pull_request.head.sha }}
        run: python3 tools/publish_review.py --a /tmp/a.json --b /tmp/b.json --pr "$PR_NUMBER" --sha "$HEAD_SHA"
```

**C-9 跨模型对抗编排（`adversarial_review.py` 的契约，示意）**

```text
输入：pr.diff（统一 40 行上下文）、Spec（requirement_id 对应的 AC 与不变量）、review-rules/v1
步骤：
  1. 模型 A（与生成模型可同厂商）：按规则找缺陷，输出 JSON 数组 findings[{file, line_start, line_end, severity, rule, evidence, suggestion}]
  2. 模型 B（必须不同厂商）：提示词目标为"找出不能合入的理由"，含幂等、精度、不变量、回滚四个维度
  3. 过滤：file 必须出现在 diff 中且 line 落在新增行范围内，否则降级为 note 不计数
  4. 去重：同 (file, line_start±3, rule) 合并为一条，保留最高 severity
  5. 投票：A、B 都报告的 severity 升一级并标 cross_model=true；只有一方报告且 severity≥high 的进入人工确认队列
  6. 输出 findings.json 与 summary.md；summary 以"文件:行号 ｜ 问题 ｜ 证据 ｜ 严重度 ｜ 建议"表格发到 PR
```

**C-10 轮次上限与 Critical 签字（`publish_review.py` 的契约 + 命令格式）**

```text
状态：读取本 bot 在 PR 上的历史评论，统计 /ai-review-round/<n> 标记的数量得到 round
  round ≤ 3：发布新评论 /ai-review-round/<round>，提交检查 ai-review=<failure|success>
  round == 3 且仍有 critical：检查 ai-review 置 failure 并评论 "STOP: 3 轮仍有 Critical，转人工设计复审"，不再调用模型
  第 2 轮起只评审相对上次已评审 sha 的新增/修改行
Critical 签字：
  评审人评论 /critical-signoff <40 位 commit sha>
  工作流校验：评论人 ∈ 该 PR 的 eligible reviewer（ledger-owners 或 code owner）、不是作者、不是 bot；
             sha == 当前 head sha；每条 open critical 已被回复 /critical-fixed <finding-id>
  通过：检查 critical-signoff=success，绑定到该 sha；sha 变化则检查失效（需重新签字）
```

### 3.4 数据或接口

```sql
CREATE TABLE ai_review_record (
  id            bigserial PRIMARY KEY,
  repo          text NOT NULL,
  pr_number     int  NOT NULL,
  commit_sha    text NOT NULL,
  round         int  NOT NULL,
  model         text NOT NULL,
  model_version text NOT NULL,
  rule_version  text NOT NULL,
  finding_id    text NOT NULL,
  file          text NOT NULL,
  line_start    int  NOT NULL,
  line_end      int  NOT NULL,
  severity      text NOT NULL CHECK (severity IN ('critical', 'high', 'medium', 'low', 'note')),
  cross_model   boolean NOT NULL DEFAULT false,
  status        text NOT NULL DEFAULT 'open',   -- open / fixed / dismissed
  signed_by     text,
  signed_sha    text
);
```

接口：模型 API（输入 diff + 规则，输出 findings JSON）；平台接口：创建检查运行（`POST /repos/{owner}/{repo}/check-runs`）、创建/更新 PR 评论。

### 3.5 判据与阈值

发现必须有文件与行号，否则不计入；轮次上限 3；对抗审查触发条件 = 级别 L/H 或 `ai_participation ∈ {lead, autonomous}` 且风险 ≥ R2；有效误报率 ≤10%（建议起点）才保持阻断，连续两月超标退回只评论。

### 3.6 证据

PR 评论与检查运行、`ai_review_record` 表、`review-rules/v` 的 commit、签字评论（含 sha）。

### 3.7 失败处理

模型 API 超时：重试 1 次后检查置 `neutral` 并打 `ai-review-skipped` 标签，L/H 级 PR 要求人工声明"AI 评审不可用"后由评审人加倍关注；模型 B 不可用：对抗审查降级为"模型 A + 独立验证 Agent（只读凭据、不同上下文）"。

### 3.8 实施成本

12 人日（工作流 2、脚本 6、规则库 2、签字流程 2）；依赖：两家模型 API、`path-classifier.yaml`、PR 模板（读取 requirement_id）。

### 3.9 验证方式

正证：提交含"幂等键缺失"的写接口代码，评论定位到具体行，检查失败。反证：(a) 让模型输出无行号发现，确认被降级不计数；(b) 连续 3 轮保留 critical，确认第 4 轮不再调用模型且 STOP；(c) 非评审人评论 `/critical-signoff`，确认被拒；(d) 签字后推送新提交，确认签字失效。

---

## 4. 措施四：CI 门禁配置样例

### 4.1 做什么

为 C2 SAST、C3 SCA、C4 密钥扫描、C6/C7 质量门禁、C7 覆盖率提供最小可用配置与阈值，统一走"影子运行 → 误报率准入 → 反证演练"上线。

### 4.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 盘点现有 CI 门禁 | 服务 owner | 清单 |
| 2. 落地 Semgrep 规则（C-11）与命令 | 安全团队 | `.semgrep/rules/` |
| 3. 落地 SCA 与许可证策略（C-12） | 安全团队 | pom 片段、策略 YAML |
| 4. 落地 gitleaks（C-13），接入 G1 本地钩子与 G2 CI | 安全团队 | `.gitleaks.toml`、钩子 |
| 5. 配置 SonarQube Quality Gate（C-14）与 JaCoCo（C-15，仅 L 级） | 质量看护人 | 门禁 JSON、pom 片段 |
| 6. 两周影子 → 转阻断 | 质量看护人 | 影子报告 |

### 4.3 工具与配置

**C-11 Semgrep 规则（`.semgrep/rules/mm-funds.yml`）与运行命令。** Semgrep CLI 社区版为 LGPL 2.1，独立部署下任何命中即返回非零（[社区版 CI](https://docs.semgrep.dev/deployment/oss-deployment)、[阻断行为](https://docs.semgrep.dev/semgrep-ci/configuring-blocking-and-errors-in-ci)）。

```yaml
rules:
  - id: mm-bare-balance-update
    languages: [java]
    severity: ERROR
    message: 禁止直接更新余额字段；必须经账务服务入口并写分录
    metadata:
      category: security
      confidence: high
      invariant: I-01
    patterns:
      - pattern-either:
          - pattern: |
              $EM.createQuery("UPDATE $T SET balance = $VAL ...", $CLS)
          - pattern: |
              $JPA.saveAndFlush($ACC)
          - pattern-regex: '(?i)update\s+\w*(balance|wallet|account)\w*\s+set\s+balance'
      - pattern-not-inside: |
          @LedgerEntry(...) $M(...)
  - id: mm-write-endpoint-without-idempotency-key
    languages: [java]
    severity: ERROR
    message: 写接口必须校验 Idempotency-Key 或声明 @NonIdempotentReason
    metadata:
      category: correctness
      invariant: I-04
    patterns:
      - pattern: |
          @$ANNO(...)
          public $RET $M(..., $ARGS...) { ... }
      - metavariable-regex:
          metavariable: $ANNO
          regex: (PostMapping|PutMapping|PatchMapping|DeleteMapping)
      - pattern-not: |
          @$ANNO(...)
          @NonIdempotentReason(...)
          public $RET $M(...) { ... }
      - pattern-not: |
          @$ANNO(...)
          public $RET $M(..., @RequestHeader(value = "Idempotency-Key") $K, ...) { ... }
  - id: mm-test-pii-in-fixture
    languages: [generic]
    severity: WARNING
    message: 测试数据疑似真实 PII 或密钥
    paths:
      include: ["src/test/**"]
    patterns:
      - pattern-regex: '(1[3-9]\d{9})|([A-Za-z0-9+/]{40,}={0,2})'
```

```bash
#!/usr/bin/env bash
# semgrep CE 独立运行：任何命中即非零退出；--changed 基于基线分支只扫 diff
semgrep scan --config .semgrep/rules --config p/java --sarif --output semgrep.sarif --error
# 阻断阈值：ERROR 级 0 命中；L 级（level:L 标签）WARNING 级也 0 命中
```

**C-12 SCA：OWASP Dependency-Check（Maven）+ 许可证策略。** `failBuildOnCVSS` 默认 11（即从不失败），需显式设置（[配置说明](https://dependency-check.github.io/DependencyCheck/dependency-check-gradle/configuration.html)，Gradle 页与 Maven 插件同名参数）。

```xml
<plugin>
  <groupId>org.owasp</groupId>
  <artifactId>dependency-check-maven</artifactId>
  <version>12.1.0</version> <!-- 版本号以 Maven Central 最新为准，未核实 -->
  <configuration>
    <failBuildOnCVSS>7</failBuildOnCVSS>          <!-- 建议起点：CVSS ≥ 7 阻断 -->
    <suppressionFiles>
      <suppressionFile>dependency-check-suppression.xml</suppressionFile>
    </suppressionFiles>
    <formats>HTML,JSON</formats>
  </configuration>
  <executions>
    <execution>
      <goals><goal>check</goal></goals>
    </execution>
  </executions>
</plugin>
```

```yaml
# .github/dependency-review-config.yml —— GitHub dependency-review-action（私有仓需 GHAS，未核实许可层级）
deny-licenses:                 # 禁止新增：copyleft 强约束与 SSPL
  - AGPL-3.0-only
  - AGPL-3.0-or-later
  - GPL-3.0-only
  - GPL-3.0-or-later
  - SSPL-1.0
allow-dependencies-licenses:   # 已评审例外：仅 CI 内使用、不分发的工具
  - pkg:githubactions/trufflesecurity/trufflehog@AGPL-3.0
  - pkg:npm/renovate@AGPL-3.0
license-check: true
vulnerability-check: true
fail-on-severity: high
```

说明：TruffleHog 与 Renovate 为 AGPL 系许可证，CI 内使用可登记例外；Semgrep CE 为 LGPL 2.1，SonarQube Community Build 为 LGPL-3.0，均允许内部使用，但法务需确认分发场景。

**C-13 gitleaks 配置（`.gitleaks.toml`，gitleaks 为 MIT；自 8.21.0 起 `[rules.allowlist]` 改为 `[[rules.allowlists]]`，旧写法兼容）**

```toml
title = "mm-gitleaks"

[extend]
useDefault = true

[[allowlists]]
description = "测试夹具中的占位值"
paths = ['''src/test/resources/fixtures/.*''']

[[rules]]
id = "mm-internal-db-password"
description = "内部数据库口令"
regex = '''(?i)(mm_db_password|mm\.db\.password)\s*[=:]\s*["']?[A-Za-z0-9!@#$%^&*]{8,}'''
tags = ["db", "credential"]
[[rules.allowlists]]
regexes = ['''\$\{[A-Z_]+\}''']   # 允许占位符引用，不允许明文
```

```bash
# G1 本地：提交前只扫暂存区；G2 CI：全历史
gitleaks protect --staged --redact --config .gitleaks.toml
gitleaks detect --source . --redact --config .gitleaks.toml --report-path gitleaks-report.json
```

`protect`/`detect` 子命令在 8.19+ 已由 `gitleaks git --pre-commit`/`gitleaks git` 取代（旧命令仍兼容），落地时按安装版本的 `gitleaks --help` 为准（**未核实**具体版本分界）。

**C-14 SonarQube Quality Gate 条件（`POST /api/qualitygates/{id}/conditions`，参数 `metric`、`op`、`threshold`、`error`）。** 社区版（Community Build）支持 Java 分析，但分支/PR 分析与 PR 上阻止合入需 Developer 及以上版本（[版本说明](https://docs.sonarsource.com/sonarqube-server/2026.4/discovering/sonarqube-server-editions/)）。

| 指标 | 条件 | 阈值（建议起点） |
|---|---|---|
| New Code 覆盖率 `new_coverage` | `LT` | 70% |
| 新代码重复率 `new_duplicated_lines_density` | `GT` | 3% |
| 可靠性评级（新代码）`new_reliability_rating` | `GT` | A（即 > A 阻断） |
| 安全评级（新代码）`new_security_rating` | `GT` | A |
| 新增漏洞 `new_vulnerabilities` | `GT` | 0 |
| 新增 Bug `new_bugs` | `GT` | 0 |
| 整体覆盖率 `coverage` | `LT` | 仅观察，不阻断 |

```bash
curl -sS -X POST "https://sonar.example.com/api/qualitygates/mm-gate/conditions" \
  -u "$SONAR_TOKEN:" \
  --data-urlencode "metric=new_coverage" --data-urlencode "op=LT" --data-urlencode "error=70"
curl -sS -X POST "https://sonar.example.com/api/projectqgates/project" \
  -u "$SONAR_TOKEN:" --data-urlencode "projectKey=mm-ledger" --data-urlencode "gateName=mm-gate"
```

两条命令的路径与参数名以部署版本的 Web API 文档为准（**未核实**，见第 8 章）。

```yaml
# CI：把 Quality Gate 结果回写 PR（sonar 扫描后）
- name: SonarQube Quality Gate
  run: |
    curl -sS -u "$SONAR_TOKEN:" "https://sonar.example.com/api/qualitygates/project_status?projectKey=mm-ledger&pullRequest=${PR_NUMBER}" \
      | jq -e '.projectStatus.status == "OK"'
```

### 4.4 数据或接口

| 门禁 | 工具接口 | 输出 | 落库表 |
|---|---|---|---|
| SAST | SARIF（`--sarif`） | `semgrep.sarif` | `gate_result(repo, pr_number, commit_sha, gate, status, findings_json, rule_version, ran_at)` |
| SCA | JSON 报告 | `dependency-check-report.json` | 同上 |
| 密钥 | JSON 报告 | `gitleaks-report.json` | 同上 |
| 质量门禁 | `GET /api/qualitygates/project_status` | `projectStatus.status` | 同上 |
| 覆盖率 | `jacoco.xml` + diff 行集合 | 新增行覆盖率 | 同上 |

### 4.5 判据与阈值

| 门禁 | 阻断条件（建议起点） | 适用 |
|---|---|---|
| Semgrep | ERROR 0 命中；L 级 WARNING 0 命中 | 全部 |
| Dependency-Check | CVSS ≥ 7 新增漏洞 | 全部 |
| 许可证 | 新增依赖许可证在 deny 列表 | 全部 |
| gitleaks | 任何命中 | 全部，无例外 |
| Quality Gate | 任一条件失败 | 全部 |
| JaCoCo（C-15） | L 级新增行覆盖 ≥ 70%，分支 ≥ 60% | 仅 L |

### 4.6 证据

CI 产物（SARIF/JSON）保留 ≥ 90 天（建议起点）；`gate_result` 表；影子期报告与误报工单。

### 4.7 失败处理

工具不可用（漏洞库离线、Sonar 不可达）→ 门禁置 `neutral` 并打 `gate-unknown` 标签，L/H 级 PR 不允许在该状态下合入，N/S 级允许但 24 h 内补扫；误报走书面例外，例外绑定文件路径与规则 ID，到期自动失效（180 天，建议起点）。

### 4.8 实施成本

Semgrep 3 人日、SCA 2 人日、gitleaks 1 人日、SonarQube 2 人日、JaCoCo 2 人日；每仓接入 1 人日。依赖：自托管扫描镜像（受限网络）、NVD 数据本地镜像、SonarQube 许可层级。

### 4.9 验证方式

每季度反证：提交含 AWS 测试密钥的文件（gitleaks 必拦）、直接 `UPDATE wallet SET balance`（Semgrep 必拦）、新增 CVSS 9 的依赖版本（SCA 必拦）、删除断言使覆盖率跌破阈值（JaCoCo 必拦）。任一未拦住即把该门禁降级为"仪表盘"并限期修复。

---

## 5. 措施五：数据库变更门禁

### 5.1 做什么

对迁移脚本做机器检查（命名、expand-contract 阶段、禁止 DROP/RENAME 与代码同版本），并要求 DBA + 服务 owner 对每个 DDL/DML 人工确认；Agent 只能起草。

### 5.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 约定命名规范（C-16）并写入贡献指南 | DBA | 规范文档 |
| 2. CI 加入迁移检查作业（C-17） | DBA + 质量看护人 | 检查脚本 |
| 3. 把 `db/migration` 标为 H 级并配置 DBA 为 owner | 质量看护人 | `path-classifier.yaml`、CODEOWNERS |
| 4. 配置 DDL/DML 人工确认环境（C-18） | 平台管理员 | 受保护环境/手动作业 |
| 5. 预演环境执行并记录锁表时长 | DBA | 执行日志 |

### 5.3 工具与配置

**C-16 Flyway 命名规范。** Flyway 版本化迁移按 `V{version}__{description}.sql` 命名，版本唯一、按数值排序，校验和防止已应用脚本被改（[版本化迁移](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations)）。本项目在 description 中强制阶段标记：

```text
V<YYYYMMDDHHmm>__expand_<summary>.sql     # 新增可空/带默认值的列、新表、在线建索引
V<YYYYMMDDHHmm>__migrate_<summary>.sql    # 双写、回填（DML）
V<YYYYMMDDHHmm>__contract_<summary>__exp<PR编号>.sql   # 删除已确认无读写的旧列
R__<summary>.sql                          # 可重复迁移，仅用于视图/函数
```

Flyway 引擎为 Apache-2.0、`undo` 为付费功能（**第三方资料转述，未核实**），因此回滚脚本以 `U` 前缀之外的方式管理：每个迁移配 `<同名>.rollback.sql` 放在 `db/rollback/`，或声明"仅前滚"。Liquibase 等价写法（Liquibase 开源版 Apache-2.0，[FAQ](https://docs.liquibase.com/oss/user-guide-landing-page/faq)）：

```yaml
databaseChangeLog:
  - changeSet:
      id: "202612281200-expand-wallet-add-currency-column"
      author: "alice"
      labels: "expand"
      changes:
        - addColumn:
            tableName: wallet
            columns:
              - column:
                  name: currency_code
                  type: varchar(3)
                  constraints:
                    nullable: true
```

**C-17 迁移检查脚本（`tools/check_migrations.sh`，示意）**

```bash
#!/usr/bin/env bash
set -euo pipefail
BASE_REF="${BASE_REF:?}"; MIG_DIR="src/main/resources/db/migration"
mapfile -t files < <(git diff --name-only --diff-filter=AM "origin/${BASE_REF}...HEAD" -- "${MIG_DIR}")
declare -A stages=()
for f in "${files[@]}"; do
  b="$(basename "$f")"
  [[ "$b" =~ ^V[0-9]{12}__(expand|migrate|contract)_[a-z0-9_]+\.sql$ ]] \
    || { echo "命名不合规: $b"; exit 1; }
  stage="${BASH_REMATCH[1]}"
  if [[ "$stage" == "contract" && ! "$b" =~ _exp[0-9]+\.sql$ ]]; then
    echo "contract 未引用 expand 的 PR 编号: $b"; exit 1
  fi
  stages["$stage"]=1
  body="$(tr '\n' ' ' < "$f" | tr '[:upper:]' '[:lower:]')"
  if [[ "$stage" == "expand" ]] && grep -Eqi '\b(drop\s+column|drop\s+table|rename\s+column|alter\s+column\s+\w+\s+type)\b' <<<"$body"; then
    echo "expand 阶段禁止 DROP/RENAME/改类型: $f"; exit 1
  fi
  if grep -Eqi '\b(update|delete)\s+\w+\s+set\b' <<<"$body" && ! grep -Eqi '\bwhere\b' <<<"$body"; then
    echo "UPDATE/DELETE 缺少 WHERE: $f"; exit 1
  fi
done
[[ -n "${stages[expand]:-}" && -n "${stages[contract]:-}" ]] \
  && { echo "同一 PR 不得混用 expand 与 contract"; exit 1; }
echo "迁移检查通过"
```

**C-18 DDL/DML 人工确认配置。** GitHub 用受保护环境的必需评审者；GitLab 用受保护环境的手动作业（两者均需付费版，GitLab 层级**未核实**）。

```yaml
# GitHub：.github/workflows/db-migration-approve.yml
name: db-migration-approve
on:
  pull_request:
    paths: ["src/main/resources/db/migration/**"]
jobs:
  dry-run:
    runs-on: [self-hosted, linux]
    environment:
      name: db-migration-approval     # 环境设置中配置必需评审者：dba 组 + 服务 owner
    steps:
      - uses: actions/checkout@v4
      - run: ./tools/flyway_dry_run.sh   # 连预演库，输出将要执行的 SQL 与锁表预估
```

```yaml
# GitLab：.gitlab-ci.yml 片段
db:migration:approve:
  stage: review
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
      changes: ["src/main/resources/db/migration/**"]
  script:
    - ./tools/flyway_dry_run.sh
  environment:
    name: db-migration-approval
  when: manual
  allow_failure: false
```

### 5.4 数据或接口

```sql
CREATE TABLE migration_review (
  id             bigserial PRIMARY KEY,
  repo           text NOT NULL,
  migration_file text NOT NULL,
  checksum       text NOT NULL,
  stage          text NOT NULL CHECK (stage IN ('expand', 'migrate', 'contract')),
  expand_pr_ref  int,
  dry_run_log    text,
  lock_ms        bigint,
  dba_confirmed_by text NOT NULL,
  owner_confirmed_by text NOT NULL,
  confirmed_at   timestamptz NOT NULL,
  executed_by_agent boolean NOT NULL DEFAULT false,   -- 必须为 false
  UNIQUE (repo, migration_file, checksum)
);
```

### 5.5 判据与阈值

迁移命名合规率 100%；expand/contract 混用 PR 0 个；无 WHERE 的 UPDATE/DELETE 0 条；`executed_by_agent` 恒为 false；预演锁表时长 ≤ 2 s（建议起点，按局点 SLA 校准）。

### 5.6 证据

检查作业日志、`migration_review` 表、预演执行日志、环境审批记录。

### 5.7 失败处理

检查脚本误报（如注释中含 `drop table` 字样）→ 脚本先剥离 `--` 注释再匹配，并在影子期收集误报；DBA 不可用 → 不允许合入，走 break-glass 由值班 DBA 确认；Flyway 免费版无 `undo` → 回滚脚本人工配对。

### 5.8 实施成本

6 人日（规范 1、脚本 3、环境 2）；依赖：预演库（脱敏快照）、DBA 值班表、CODEOWNERS 中 `dba` 团队。

### 5.9 验证方式

反证：提交 `V...__contract_drop_wallet.sql`（未引用 expand PR）、在 expand 脚本中写 `DROP COLUMN`、提交无 WHERE 的 `UPDATE`、把 `db/migration` 路径改名为规避目录——四项均应被拦；用 Agent 直接对预演库执行迁移应因无凭据而失败。

---

## 6. 措施六：Agent 研发试点护栏

### 6.1 做什么

给试点 Agent 一个最小权限的运行环境：受限目录、网络白名单、无生产凭据、预算熔断、明确的人工 Gate 与结构化运行日志。

### 6.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 定义 Agent 命名空间 `agent-pilot` 与策略文件 | 安全团队 | NetworkPolicy、Pod 安全上下文 |
| 2. 构建不含任何生产 Secret 的运行镜像与 ServiceAccount | 平台 | 镜像、SA |
| 3. 实现预算与熔断控制器 | AI 平台 owner | 策略 YAML、控制器 |
| 4. 定义人工 Gate 与日志字段 | 质量看护人 | Gate 表、日志 schema |
| 5. 试点团队演练 3 轮不收敛 STOP | 试点团队 | 演练记录 |

### 6.3 工具与配置

**C-19 沙箱：Kubernetes NetworkPolicy（默认拒绝出站，仅放行网关与模型代理）与 Pod 安全上下文**（[网络策略](https://kubernetes.io/zh-cn/docs/concepts/services-networking/network-policies/)）

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: agent-pilot-default-deny
  namespace: agent-pilot
spec:
  podSelector: {}
  policyTypes: [Egress]
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: agent-pilot-egress-allowlist
  namespace: agent-pilot
spec:
  podSelector:
    matchLabels: { app: coding-agent }
  policyTypes: [Egress]
  egress:
    - to:
        - podSelector:
            matchLabels: { app: ai-gateway }
      ports:
        - { protocol: TCP, port: 8443 }
    - to:
        - namespaceSelector:
            matchLabels: { kubernetes.io/metadata.name: kube-system }
      ports:
        - { protocol: TCP, port: 53 }
        - { protocol: UDP, port: 53 }
```

```yaml
# Agent Pod 片段
spec:
  automountServiceAccountToken: false
  containers:
    - name: agent
      securityContext:
        runAsNonRoot: true
        runAsUser: 1000
        readOnlyRootFilesystem: true
        allowPrivilegeEscalation: false
        capabilities: { drop: ["ALL"] }
      resources:
        limits: { cpu: "2", memory: 4Gi, ephemeral-storage: 10Gi }
      volumeMounts:
        - { name: workspace, mountPath: /workspace }   # 唯一可写目录，emptyDir，任务结束销毁
        - { name: git-creds, mountPath: /var/run/agent/git, readOnly: true }  # 仅本仓的短期只读令牌
```

允许访问的目录：`/workspace/<repo>`（可写）、`/opt/agent/rules`（只读，评审规则库）、`/var/run/agent/git`（只读令牌）。网络白名单：AI 网关、集群 DNS；Git 平台访问经网关代理。生产凭据：命名空间中不创建任何 `Secret` 指向生产，令牌由网关托管，Agent 上下文中不出现。

**C-20 预算与熔断策略（`agent-policy.yaml`，控制器读取）**

```yaml
version: 1
budgets:
  wall_clock_minutes: 90          # 建议起点
  cost_usd_per_task: 20
  model_calls: 60
  rounds: 3                       # 同一任务 3 轮未过门禁即 STOP
circuit_breakers:
  - when: "consecutive_tool_errors >= 5"
    action: pause_and_notify
  - when: "gate_fail_count >= 3"
    action: stop_and_human_gate
  - when: "files_outside_allowlist_touched"
    action: kill_and_revoke
human_gates:
  - spec_approved           # 开始前
  - pr_ready_for_review     # 开 PR 前
  - critical_signoff        # Critical 修复后
  - merge                   # 合入由人批准，Agent 永不批准
  - production_action       # 任何生产动作，Agent 无凭据
```

**C-21 运行日志字段（JSON Lines，每个步骤一条）**

```json
{"ts": "2026-12-28T10:00:00+08:00", "trace_id": "agt-01J...", "task_id": "REQ-1234-07", "agent_version": "0.9.3", "model": "<vendor>:<model>@<ver>", "skill": "ledger-refactor", "step": 12, "tool": "edit_file", "args_hash": "sha256:...", "target_path": "src/main/java/com/mm/fee/FeeCalculator.java", "allowed": true, "duration_ms": 820, "cost_usd": 0.031, "gate_result": "pass", "round": 1, "human_gate": null, "actor": "alice"}
```

### 6.4 数据或接口

```sql
CREATE TABLE agent_run_log (
  id            bigserial PRIMARY KEY,
  trace_id      text NOT NULL,
  task_id       text NOT NULL,
  actor         text NOT NULL,
  agent_version text NOT NULL,
  model         text NOT NULL,
  skill         text,
  step          int  NOT NULL,
  tool          text NOT NULL,
  target_path   text,
  allowed       boolean NOT NULL,
  duration_ms   int,
  cost_usd      numeric(10,4),
  gate_result   text,
  round         int,
  human_gate    text,
  ts            timestamptz NOT NULL
);
CREATE INDEX ON agent_run_log (trace_id, step);
```

接口：Agent → AI 网关（所有模型调用，网关注 `trace_id`）；Agent → Git 平台只读 API（经网关）；控制器 → 聊天/工单（STOP 通知）。

### 6.5 判据与阈值

预算：90 分钟 / 20 美元 / 60 次调用 / 3 轮（建议起点）；越界写路径 0 次；生产凭据出现在日志或上下文 0 次；人工 Gate 覆盖率 100%。

### 6.6 证据

`agent_run_log`（保留 ≥ 365 天，建议起点）、NetworkPolicy 版本、镜像摘要、Gate 记录。

### 6.7 失败处理

网关不可达 → Agent 失败即停（fail-closed），不直连外部模型；预算超限 → 暂停并通知 `actor`；策略冲突 → 以更严格者为准。

### 6.8 实施成本

8 人日（沙箱 3、控制器 3、日志与 Gate 2）；依赖：Kubernetes 集群策略实施（网络插件需支持 NetworkPolicy）、AI 网关。

### 6.9 验证方式

反证：在 Agent 内执行 `curl https://ifconfig.me`（应被拒绝）、尝试写 `/etc/passwd`（只读文件系统拒绝）、尝试读取 `/var/run/secrets/kubernetes.io`（未挂载）、让任务连续 3 轮失败（第 3 轮后 STOP 并通知）、在提示词中注入生产连接串（网关 DLP 拦截并记事件）。

---

## 7. 实施顺序与依赖

| 季度 | 措施 | 前置 |
|---|---|---|
| Q1 | 措施 1 分支保护与 CODEOWNERS；措施 2 模板（不含对账）；措施 4 的 gitleaks 与 Semgrep 影子运行 | 团队名单、`path-classifier.yaml` v1 |
| Q2 | 措施 2 对账；措施 3 AI 评审（先 N/S）；措施 4 Semgrep/SCA 转阻断 | 网关遥测、两家模型 API |
| Q3 | 措施 5 数据库门禁；措施 6 Agent 护栏；措施 4 JaCoCo/Sonar 对 L 级阻断 | 预演库、Kubernetes 策略、覆盖率基线 |
| Q4 | 季度反证常态化、break-glass 统计、自治审议 | 证据账本数据 |

---

## 8. 待确认 / 未核实事项

| # | 事项 | 状态 | 影响 |
|---|---|---|---|
| 1 | 代码托管平台与许可层级（GitLab 审批规则、推送规则需 Premium/Ultimate，**已核实**） | 待确认 | 决定 C-3/C-4 是否可用 |
| 2 | GitLab `approval_rules` 的路径触发字段（`apply_approval_on`、`matches_code_owners`）与"代码所有者作为审批人"参数名 | 未核实 | C-3 第 3 条命令可能需改参数名 |
| 3 | GitLab 受保护环境的必需审批者所属付费层级 | 未核实 | C-18 GitLab 版本 |
| 4 | GitLab 中项目 bot 用户能否被列入审批人、`user.bot` 字段是否存在 | 未核实 | bot 批准审计脚本 |
| 5 | GitHub App/bot 批准不计入要求，仅有社区讨论，未见正式文档 | 未核实（有社区来源） | 措施 1 的 bot 策略需以演练为准 |
| 5a | GitHub dependency-review-action 在私有仓的许可要求（GHAS） | 未核实 | C-12 许可证策略能否用该 Action |
| 6 | gitleaks `protect`/`detect` 与 `git` 子命令的版本分界 | 未核实 | C-13 命令行 |
| 7 | SonarQube Quality Gate 条件 API 与项目绑定 API 的准确路径与参数名 | 未核实 | 脚本化配置 |
| 8 | SonarQube 分析器插件许可证（除平台 LGPL-3.0 外的语言插件） | 未核实 | 法务审查 |
| 9 | Flyway `undo` 是否付费、引擎许可证 Apache-2.0（第三方转述） | 未核实 | 回滚脚本管理方式 |
| 10 | OWASP Dependency-Check Maven 插件当前版本号（文中 12.1.0 为占位） | 未核实 | pom 版本 |
| 11 | PIT `mutationThreshold`/`coverageThreshold` 参数名（第三方 pom 可见） | 未核实 | 变异门禁脚本（本文未展开） |
| 12 | Semgrep `pattern-either` 内混用 `pattern-regex` 与 `pattern` 的 Java 匹配行为 | 未核实 | C-11 规则需在 Playground 验证 |
| 13 | Kubernetes 网络插件是否强制 NetworkPolicy | 待确认 | 措施 6 生效前提 |

---

## 来源

- GitHub Docs：[REST API endpoints for rules](https://docs.github.com/en/rest/repos/rules)（规则集字段、`bypass_mode`、API 版本 2026-03-10）
- GitHub Docs：[About protected branches](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches)（批准时的 diff 状态、陈旧批准、最后推送批准、管理员绕过）
- GitHub Docs：[About code owners](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- GitHub Community：[GHA bot review is not affecting merge requirements #181487](https://github.com/orgs/community/discussions/181487)（非正式文档）
- GitLab Docs：[Merge request approval settings](https://docs.gitlab.com/user/project/merge_requests/approvals/settings/)、[Merge request approvals API](https://docs.gitlab.com/api/merge_request_approvals/)、[Push rules](https://docs.gitlab.com/user/project/repository/push_rules/)、[Advanced CODEOWNERS configuration](https://docs.gitlab.com/user/project/codeowners/advanced/)
- Semgrep：[Semgrep Community Edition in CI](https://docs.semgrep.dev/deployment/oss-deployment)、[Handling blocking findings and errors](https://docs.semgrep.dev/semgrep-ci/configuring-blocking-and-errors-in-ci)、[Rule structure syntax](https://docs.semgrep.dev/writing-rules/rule-syntax)
- gitleaks：[仓库（MIT）](https://github.com/gitleaks/gitleaks)、默认配置与 8.21 变更（[ecosyste.ms 镜像](https://packages.ecosyste.ms/registries/proxy.golang.org/packages/github.com%2Fzricethezav%2Fgitleaks%2Fv8)）
- SonarSource：[SonarQube Server editions 2026.4](https://docs.sonarsource.com/sonarqube-server/2026.4/discovering/sonarqube-server-editions/)、[Sonar 开源与许可证](https://www.sonarsource.com/open-source/)、[社区版 Java 分析](https://docs.sonarsource.com/sonarqube-community-build/analyzing-source-code/languages/java.md)
- JaCoCo：[jacoco:check](https://www.jacoco.org/jacoco/trunk/doc/check-mojo.html)
- OWASP：[Dependency-Check 配置](https://dependency-check.github.io/DependencyCheck/dependency-check-gradle/configuration.html)
- Redgate：[Flyway Migrations](https://documentation.red-gate.com/flyway/flyway-concepts/migrations)、[Versioned migrations](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations)
- Liquibase：[FAQ（许可证）](https://docs.liquibase.com/oss/user-guide-landing-page/faq)
- Kubernetes：[网络策略](https://kubernetes.io/zh-cn/docs/concepts/services-networking/network-policies/)
- 内部输入：`rd-2027/02-dev.md`；`impl-2027/00-charter.md`
