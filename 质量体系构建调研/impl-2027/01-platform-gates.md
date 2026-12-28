# IM-01 平台核心工具设计：路径分类器、门禁引擎与证据账本
> 设计线：IM-01 平台核心工具 ｜ 日期：2026-12-28 ｜ 状态：工程设计稿

## 0. 一页摘要

本文件把此前设计稿中的三个平台核心工具落到工程可实施的程度：**A. 资金路径白名单与路径分类器**（把“改了哪里”变成机器可判的级别与风险级别）、**B. 门禁引擎**（按级别执行规则，影子/阻断两态，结果回传 Git 必需检查，带误拦统计与反证演练）、**C. 证据账本**（追加式 PostgreSQL 账本，接收 Git/CI/测试报告三类适配器写入，按需求 ID 导出证据包）。三者串成一条链：分类器决定“本次变更需要哪些规则”，引擎执行并把结果写入账本，账本反过来是“是否可合入”的唯一真相源（fail-closed）。

| # | 措施 | 工具 | 实施成本（估计） | 优先级 |
|---|---|---|---|---|
| A | `path-classifier.yaml` 白名单 + 分类脚本 + PR 标签/状态回写 | 纯 YAML + Python 3.11（PyYAML）；GitHub Actions / GitLab CI；Git 平台状态 API | 6 人日（白名单 v1 盘点 4 人日由各团队分摊） | P0（Q1 W3） |
| B | 门禁引擎：规则 schema、`gate.py` 参考实现、必需检查回传、误拦 SQL、反证演练 | Python 3.11 + PyYAML；GitHub Rulesets / GitLab 外部状态检查或提交状态；PostgreSQL；可选 Conftest 作判据 | 18 人日（引擎 8、规则仓与首批规则 5、反证跑批 5） | P0（Q1 W6 引擎，W9 首轮反证） |
| C | 证据账本：DDL、三类适配器、查询 API、权限与保留 | PostgreSQL 16+（待确认版本；官方当前版为 19）、对象存储、Python 适配器 | 16 人日（DDL 与权限 3、Git/CI 适配器 5、JUnit 解析 2、导出 API 与签名 4、审计锚定 2） | P0（Q1 W5 MVP：需求/变更/门禁结果） |

三个工具合计约 40 人日，按平台 2–3 人计约 6–7 周，与 RD-05 路线图 Q1 排期一致。所有阈值为**建议起点，需用基线校准**。

## 1. 共用约定

| 约定 | 内容 |
|---|---|
| 目录级别 | 沿用 RD-02 的四级：`L` 资金核心、`H` 高风险、`N` 普通、`S` 低风险；一个 PR 取所有命中路径的**最高级别** |
| 风险级别 | 需求阶段给出的 `R0`–`R6`。分类器给出**建议值** `r_suggested`；有效级别 `effective_r = max(需求值, 建议值)`，只能上调不能下调 |
| 变更 ID | `change_id = <platform>:<repo>#<number>`，例如 `github:pay/ledger-service#482`；需求 ID 缺失时填 `CHORE` 并在 PR 模板强制填原因 |
| 平台差异 | 代码托管平台在 GitHub Enterprise 与 GitLab 之间未定（章程默认取值）。本文两套配置都给；凡只在高版本/付费档可用的能力单独标出，并给免费档的降级方案 |
| 标注 | 【事实】已核实官方文档（带 URL）；【判断】作者建议；【示意】可运行骨架，需按环境调整；【待确认】章程默认取值 |

---

## 2. 措施 A：资金路径白名单与路径分类器

### 2.1 做什么

用一个受版本控制的数据文件 `path-classifier.yaml` 声明“哪些路径属于哪一级、保护哪些不变量”，一个无状态脚本在 PR 打开与每次推送时把变更文件列表算成目录级别、命中规则与 R 级建议，并以标签和状态检查回写 PR、写入证据账本。

### 2.2 怎么做

| 步 | 内容 | 责任人 | 产物 |
|---|---|---|---|
| 1 | 盘点每个仓的目录，按 RD-02 §2.1 写白名单 v1；未命中任何规则的文件按 `defaults.unmatched_level`（建议 `H`）处理，即**默认从严** | 各服务团队负责人 + 质量看护人 | 每仓一份 `path-classifier.yaml` |
| 2 | 把 `path-classifier.yaml` 与 `CODEOWNERS` 放进各仓根目录；分类脚本放共享工具仓，以固定版本（tag）在 CI 中引用 | 平台团队 | 工具仓 `quality-tools/path-classifier.py` |
| 3 | 接入 PR 流水线（GitHub Actions / GitLab CI 两套示例见 2.3）；PR 打开、推送、重新打开、转正式评审时触发 | 平台团队 | CI 配置 |
| 4 | 回写：打标签 `risk:<级别>`、`whitelist-change`、`fund-path-removed`；提交状态 `path-classifier`；`POST /v1/events` 写账本 | 平台团队 | PR 标签、状态、账本记录 |
| 5 | 把 `path-classifier` 加入分支保护的必需检查；分级失败（脚本异常、YAML 非法）时状态为 failure | 平台团队 + 仓库管理员 | Ruleset / 受保护分支配置快照 |
| 6 | 白名单本身的修改按 H 级处理（见 2.2.1） | 质量看护人 | 批准记录 |
| 7 | 季度自查：导出全部仓的白名单与 CODEOWNERS，与基线比对 | 质量看护人 | 比对报告 |

#### 2.2.1 白名单本身视为高风险变更的机制

| 机制 | 做法 | 证据 |
|---|---|---|
| 自指规则 | 分类器内置 `self_paths`：命中即 `whitelist_change=true`，级别至少为 H | 分类结果 JSON |
| CODEOWNERS 兜底 | `.github/CODEOWNERS` / `CODEOWNERS` 中把 `path-classifier.yaml` 与 `CODEOWNERS` 指向质量看护团队，分支保护勾选“需要代码所有者评审”【事实：GitHub 支持该选项，见 RD-02 引用的文档】 | 批准记录 |
| 降级需书面批准 | 删除或降级 L 级路径（`fund-path-removed=true`）时，引擎规则 `G-WL-001`（人工批准类）要求 PR 描述中含治理委员会批准文件链接 | 批准文件链接、账本 `approval` 证据 |
| 配置代码化 | 分支保护/Ruleset 以 JSON 存入配置仓，变更走同一 PR 流程 | 配置仓 commit |

### 2.3 工具与配置

#### 2.3.1 `path-classifier.yaml`（示意，按实际仓库校准）

```yaml
# 每个仓一份；修改本文件视为 H 级变更（分类器自指规则）
version: 1
defaults:
  unmatched_level: H          # 未命中任何规则的文件按此级别处理（默认从严）
  level_order: [S, N, H, L]   # 从低到高
self_paths:                   # 修改这些文件 = 修改白名单本身
  - path-classifier.yaml
  - CODEOWNERS
  - .github/CODEOWNERS
  - docs/CODEOWNERS
rules:
  - rule_id: PC-001
    level: L
    description: 账务核心：总账、余额、幂等、金额精度
    invariants: [I-03, I-06, I-09]
    owners: [ledger-core]
    paths:
      - src/main/java/com/mm/ledger/**
      - src/main/java/com/mm/balance/**
      - src/main/java/com/mm/idempotency/**
      - src/main/resources/db/migration/account_*.sql
  - rule_id: PC-002
    level: H
    description: 认证授权、限额、密钥、迁移脚本、CI
    invariants: [I-01, I-07]
    owners: [platform-security]
    paths:
      - src/main/java/com/mm/auth/**
      - src/main/java/com/mm/limit/**
      - src/main/resources/db/migration/
      - .github/workflows/**
      - .gitlab-ci.yml
  - rule_id: PC-003
    level: N
    description: 门户、通知、报表、运营后台
    invariants: []
    owners: [app-team]
    paths:
      - src/main/java/com/mm/portal/**
      - src/main/java/com/mm/notify/**
  - rule_id: PC-004
    level: S
    description: 文档与非资金断言的测试数据
    invariants: []
    owners: [app-team]
    paths:
      - docs/**
      - src/test/resources/fixtures/**
```

glob 语义：`**` 跨目录匹配，`*` 单段，`?` 单字符；以 `/` 结尾表示“该目录下全部”。重命名的文件新旧路径都要匹配（删除资金核心文件等同触及资金路径）。

#### 2.3.2 分类脚本 `path-classifier.py`（示意，约 70 行，依赖 PyYAML）

```python
#!/usr/bin/env python3
"""路径分类器：git diff --name-status 列表 -> 级别、命中规则、R 级建议。
用法：python path-classifier.py path-classifier.yaml [--requirement-r R2] < changed.txt > result.json
输入每行："<status>\t<path>\t[<previous_path>]"（git diff --name-status -M 输出）。
"""
import json
import sys

import yaml

ORDER = {"S": 0, "N": 1, "H": 2, "L": 3}
R_SUGGEST = {"S": "R0", "N": "R1", "H": "R2", "L": "R3"}


def r_num(r):
    return int(r[1:])


def matches(pattern, path):
    """** 跨目录、* 单段、? 单字符；以 / 结尾表示目录下全部。"""
    if pattern.endswith("/"):
        pattern += "**"
    import fnmatch
    return fnmatch.fnmatchcase(path, pattern)


def load_config(path):
    with open(path, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    order = cfg["defaults"]["level_order"]
    assert sorted(order, key=ORDER.get) == order, "level_order 必须从低到高"
    return cfg


def classify(cfg, changes, requirement_r):
    rules = cfg["rules"]
    hits = []
    unmatched = []
    whitelist_change = False
    fund_path_removed = False
    for status, path, prev in changes:
        candidates = [path] + ([prev] if prev else [])
        matched = [r for r in rules for c in candidates if any(matches(g, c) for g in r["paths"])]
        if not matched and path not in unmatched:
            unmatched.append(path)
        for r in matched:
            hits.append({"path": path, "rule_id": r["rule_id"], "level": r["level"],
                         "invariants": r["invariants"]})
        if any(c in cfg["self_paths"] for c in candidates):
            whitelist_change = True
        if status == "D" and any(r["level"] == "L" for r in matched):
            fund_path_removed = True
    levels = [h["level"] for h in hits]
    if unmatched:
        levels.append(cfg["defaults"]["unmatched_level"])
    if whitelist_change and "H" not in levels:
        levels.append("H")
    level = max(levels, key=ORDER.get) if levels else "S"
    r_suggested = R_SUGGEST[level]
    effective = max(r_suggested, requirement_r or "R0", key=r_num)
    return {
        "level": level,
        "touch_fund_path": level == "L",
        "whitelist_change": whitelist_change,
        "fund_path_removed": fund_path_removed,
        "unmatched_paths": unmatched,
        "r_suggested": r_suggested,
        "requirement_r": requirement_r,
        "effective_r": effective,
        "invariants": sorted({i for h in hits for i in h["invariants"]}),
        "hits": hits,
        "changed_file_count": len(changes),
    }


def parse_stdin():
    changes = []
    for line in sys.stdin.read().splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            changes.append((parts[0][:1], parts[1], parts[2] if len(parts) > 2 else None))
    return changes


def main():
    args = sys.argv[1:]
    req_r = args[args.index("--requirement-r") + 1] if "--requirement-r" in args else None
    cfg = load_config(args[0])
    result = classify(cfg, parse_stdin(), req_r)
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.exit(0)


if __name__ == "__main__":
    main()
```

输出字段说明（也是写账本的 `classification` 载荷）：

| 字段 | 类型 | 含义 | 下游用途 |
|---|---|---|---|
| `level` | `L/H/N/S` | 本 PR 最高目录级别 | 标签 `risk:<级别>`；决定审批数 |
| `touch_fund_path` | bool | 是否触及资金核心 | 永不进入自动放行通道 |
| `whitelist_change` | bool | 是否修改了白名单/CODEOWNERS | 强制质量看护人评审 |
| `fund_path_removed` | bool | 是否删除资金核心文件 | 需治理委员会批准 |
| `unmatched_paths` | string[] | 未命中规则的文件 | 提示补全白名单 |
| `r_suggested` / `effective_r` | `R0–R6` | 建议级别 / 取最大后的有效级别 | 门禁规则 `applies_to` 过滤 |
| `invariants` | string[] | 命中规则保护的不变量 | 必测清单与账本 `covers_invariants` |
| `hits` | object[] | 每个文件命中的规则 | 评审提示、账本明细 |

#### 2.3.3 GitHub Actions 触发（示意）

```yaml
name: path-classifier
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
  merge_group:            # 合并队列会触发 merge_group 事件【事实，见来源】
permissions:
  contents: read
  pull-requests: write
  statuses: write
jobs:
  classify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - name: Changed files (with renames)
        run: |
          BASE="${{ github.event.pull_request.base.sha || github.event.merge_group.base_sha }}"
          git diff --name-status -M "$BASE" HEAD > changed.txt
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install "pyyaml==6.0.2"
      - name: Classify
        run: python tools/path-classifier.py path-classifier.yaml < changed.txt > result.json
      - name: Label, status, ledger
        env:
          GH_TOKEN: ${{ github.token }}
          LEDGER_TOKEN: ${{ secrets.LEDGER_WRITER_TOKEN }}
        run: python tools/classifier-report.py result.json   # 见 2.4 回写约定
```

#### 2.3.4 GitLab CI 触发（示意）

```yaml
path-classifier:
  stage: .pre
  image: python:3.12-slim
  rules:
    - if: '$CI_PIPELINE_SOURCE == "merge_request_event"'
    - if: '$CI_PIPELINE_SOURCE == "merge_train"'
  script:
    - pip install "pyyaml==6.0.2" >/dev/null
    - git fetch origin "$CI_MERGE_REQUEST_TARGET_BRANCH_NAME"
    - git diff --name-status -M "origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME"...HEAD > changed.txt
    - python tools/path-classifier.py path-classifier.yaml < changed.txt > result.json
    - python tools/classifier-report.py result.json
```

#### 2.3.5 CODEOWNERS 兜底（示意）

```text
# 修改白名单本身需要质量看护团队评审
/path-classifier.yaml   @mm-quality-stewards
/CODEOWNERS             @mm-quality-stewards
/.github/CODEOWNERS     @mm-quality-stewards
/src/main/java/com/mm/ledger/       @mm-ledger-core @mm-quality-stewards
```

### 2.4 数据与接口

**输入**：`git diff --name-status -M <base> HEAD` 的输出；需求 ID 从 PR 描述的 `Requirement: MM-1234` 行解析（PR 模板必填）。

**输出与回写**（`classifier-report.py` 的约定，三种写操作按顺序执行，任一失败则状态置 failure）：

| 目标 | GitHub | GitLab |
|---|---|---|
| 标签 | REST `POST /repos/{owner}/{repo}/issues/{n}/labels`，body `{"labels":["risk:L","fund-path"]}` | REST `PUT /projects/:id/merge_requests/:iid`，参数 `add_labels`（参数名未逐字核实） |
| 提交状态 | REST `POST /repos/{owner}/{repo}/statuses/{sha}`，字段 `state/context/description/target_url`（文档页已抓取但正文被截断，字段名未逐字核实） | REST `POST /projects/:id/statuses/:sha`，字段 `state/name/description/target_url`（端点页在 Commits API 内，本段未逐字核实） |
| 账本 | `POST https://ledger.internal/v1/events`，`type=classification`，载荷见 2.3.2 输出表 | 同左 |

状态 `path-classifier` 的 `description` 示例：`L fund-path; effective R3; invariants I-03,I-06,I-09`。

### 2.5 判据与阈值

| 判据 | 建议起点（需用基线校准） |
|---|---|
| 分级失败率 | 0（脚本异常、YAML 非法、diff 取不到 → failure，不放行） |
| 未命中路径占比 | 首月 ≤ 30%，第 3 个月 ≤ 10%；超出则补白名单而非放宽 `unmatched_level` |
| PR 关联需求 ID 比例 | ≥ 90%（Q1），≥ 98%（Q3） |
| 白名单变更 100% 有质量看护人批准 | 硬指标 |

### 2.6 证据

| 证据 | 位置 |
|---|---|
| 白名单文件及其历史 | 各仓 `path-classifier.yaml`，Git 历史 |
| 每次分类结果 | 账本 `evidence_link(evidence_type=classification)` + `change_record.classification`；`evidence_uri` 指向 CI 产物 `result.json` |
| PR 标签与状态截图（审计用） | 账本 `payload.labels`、`payload.status` |
| 分支保护配置快照 | 配置仓 `protection/<repo>.json` |

### 2.7 失败处理

| 情形 | 处理 |
|---|---|
| 分类器不可用（CI 崩溃） | 必需检查 `path-classifier` 无状态 → GitHub 保持待定不可合入；GitLab 外部状态检查 pending 超 2 分钟记为失败【事实】 |
| 平台不支持按路径设审批数（GitHub 规则集的批准数按分支，不按路径） | 审批数由门禁引擎的人工批准类规则 `G-REV-001` 执行（见 3.3），分类器只负责给级别 |
| 白名单漏判（资金路径被分到 N） | 事后以事故复盘补规则；同时对最近 90 天合入记录重跑分类器，输出“漏判清单” |
| GitLab 免费档无外部状态检查 | 用 CI 作业 + 提交状态，项目设置“流水线必须成功”（设置名未核实） |

### 2.8 实施成本

估计 6 人日（平台团队 4 人日接入，质量看护人 2 人日建白名单模板与自查脚本）；各团队盘点目录另计约每仓 0.5 人日。依赖：PR 模板含需求 ID 字段；账本 `/v1/events` 可用（账本 MVP 之前可先把结果作为 CI 产物保存，不写账本）。

### 2.9 验证方式

1. **正例**：对 20 个历史 PR 重跑分类器，人工核对级别，一致率 100%（资金核心 PR 必须全对）。
2. **反证演练**（每季度）：在沙箱仓构造三类样本——①在 `ledger/` 下新增文件；②把 `ledger/X.java` 重命名到 `portal/` 下；③直接修改 `path-classifier.yaml` 删除 PC-001。三者必须分别得到 `level=L`、`level=L`（新路径未命中但旧路径命中）、`whitelist_change=true`。未拦截则记入反证记录并在修复前标记“未验证”。

---

## 3. 措施 B：门禁引擎

### 3.1 做什么

一个声明式规则库加一个执行器：规则描述“保护什么不变量、在哪个阶段、对哪些风险级别、用什么判据、影子还是阻断、谁能例外”；执行器在 PR 事件与 CI 回调时运行判据，结果写入账本，并把汇总结果作为 Git 必需检查回传，未上报即视为未通过。

### 3.2 怎么做

| 步 | 内容 | 责任人 | 产物 |
|---|---|---|---|
| 1 | 建规则仓 `quality-gates`：`gates/*.yaml`（规则）、`policy/`（Conftest 策略，可选）、`falsification/samples/`（反证样本）；规则仓修改按 H 级评审 | 平台团队 | 规则仓 v1 |
| 2 | 定义规则 schema（3.3.1）并用 JSON Schema 在 CI 中校验每条规则 | 平台团队 | `gate-rule.schema.json` |
| 3 | 首批规则：硬规则直接阻断（DDL 人工确认、资金路径 ≥2 名人类评审、Agent 批准不计人、白名单降级需书面批准）；其余以影子态上线 | 各团队门禁 owner | 8–12 条规则 |
| 4 | 部署事件接收器（webhook）与 `gate.py`；把 `gate/engine` 加入必需检查 | 平台团队 | 服务、Ruleset 配置 |
| 5 | 每日跑误拦统计 SQL，产出看板；影子满 2 周且触发 ≥ `min_runs` 的规则进入晋级评审 | 平台团队 | 看板、晋级决议 |
| 6 | 每季度反证演练：对每条阻断态规则至少注入 1 个违规样本 | 质量看护人 | 反证报告 |
| 7 | 降级自动化：连续 2 周误拦率超阈值 2 倍 → 自动改回影子并提 PR 到规则仓 | 平台团队 | 规则仓 PR |

### 3.3 规则 schema

#### 3.3.1 字段表与 JSON Schema

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `rule_id` | string | 是 | `G-<阶段>-<序号>`，如 `G-DEV-003` |
| `name` | string | 是 | 人读名称 |
| `protects` | string[] | 是 | 保护的不变量（I-xx）；写不出不变量的规则只能是建议级，不得进入阻断态 |
| `stage` | enum | 是 | `pr.fast`（PR 快门禁）/ `pre_merge`（合并队列慢门禁）/ `release_candidate` |
| `applies_to.min_r` | enum | 是 | 适用最低风险级别 `R0`–`R6`；`applies_to.levels` 可选，限定目录级别 |
| `check.type` | enum | 是 | `command`（命令退出码）/ `metric`（指标阈值）/ `manual`（人工批准） |
| `check.*` | object | 是 | 判据参数，按类型不同（见示例） |
| `mode` | enum | 是 | `shadow` / `block` |
| `promote` | object | 是 | `min_runs`、`min_days`、`max_false_positive` |
| `exception` | enum | 是 | `forbidden` / `approver_required` / `allowed` |
| `owner` | string | 是 | 团队账号（非个人） |
| `version` | integer | 是 | 每次修改 +1；结果记录 `rule_version` 与规则仓 `rules_sha` |
| `timeout_sec` | integer | 否 | 默认 600；超时记 `error` |

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "GateRule",
  "type": "object",
  "required": ["rule_id", "name", "protects", "stage", "applies_to", "check", "mode",
               "promote", "exception", "owner", "version"],
  "additionalProperties": false,
  "properties": {
    "rule_id": {"type": "string", "pattern": "^G-[A-Z]+-[0-9]{3}$"},
    "name": {"type": "string", "minLength": 1},
    "protects": {"type": "array", "items": {"type": "string", "pattern": "^I-[0-9]{2}$"}, "minItems": 1},
    "stage": {"enum": ["pr.fast", "pre_merge", "release_candidate"]},
    "applies_to": {
      "type": "object",
      "required": ["min_r"],
      "additionalProperties": false,
      "properties": {
        "min_r": {"enum": ["R0", "R1", "R2", "R3", "R4", "R5", "R6"]},
        "levels": {"type": "array", "items": {"enum": ["L", "H", "N", "S"]}}
      }
    },
    "check": {
      "type": "object",
      "required": ["type"],
      "properties": {
        "type": {"enum": ["command", "metric", "manual"]},
        "command": {"type": "string"},
        "timeout_sec": {"type": "integer", "minimum": 1},
        "metrics_file": {"type": "string"},
        "metric": {"type": "string"},
        "op": {"enum": ["<=", ">=", "=="]},
        "threshold": {"type": "number"},
        "min_approvals": {"type": "integer", "minimum": 1},
        "approver_roles": {"type": "array", "items": {"type": "string"}}
      }
    },
    "mode": {"enum": ["shadow", "block"]},
    "promote": {
      "type": "object",
      "required": ["min_runs", "min_days", "max_false_positive"],
      "additionalProperties": false,
      "properties": {
        "min_runs": {"type": "integer", "minimum": 1},
        "min_days": {"type": "integer", "minimum": 1},
        "max_false_positive": {"type": "number", "minimum": 0, "maximum": 1}
      }
    },
    "exception": {"enum": ["forbidden", "approver_required", "allowed"]},
    "owner": {"type": "string", "pattern": "^@[a-z0-9-]+$"},
    "version": {"type": "integer", "minimum": 1},
    "timeout_sec": {"type": "integer", "minimum": 1}
  }
}
```

#### 3.3.2 规则示例（三种判据各一）

```yaml
rules:
  - rule_id: G-REV-001
    name: 资金路径至少 2 名人类批准，批准绑定当前 commit
    protects: [I-03, I-18]
    stage: pr.fast
    applies_to: { min_r: R3, levels: [L] }
    check:
      type: manual
      min_approvals: 2
      approver_roles: [ledger-core, quality-steward]   # 至少 1 名来自这些团队
    mode: block                       # 硬规则：判定确定，不经影子期
    promote: { min_runs: 1, min_days: 0, max_false_positive: 0 }
    exception: forbidden
    owner: "@ledger-qe"
    version: 3

  - rule_id: G-DEV-003
    name: 资金路径禁止绕过账务服务直接更新余额
    protects: [I-03]
    stage: pr.fast
    applies_to: { min_r: R3 }
    check:
      type: command
      command: semgrep ci --config rules/ledger-balance-update --error
      timeout_sec: 300
    mode: shadow
    promote: { min_runs: 100, min_days: 14, max_false_positive: 0.02 }
    exception: approver_required
    owner: "@ledger-qe"
    version: 1

  - rule_id: G-TEST-010
    name: 资金核心变异得分门槛
    protects: [I-06]
    stage: pre_merge
    applies_to: { min_r: R3, levels: [L] }
    check:
      type: metric
      metrics_file: target/metrics.json
      metric: mutation.score
      op: ">="
      threshold: 0.70
    mode: shadow
    promote: { min_runs: 30, min_days: 14, max_false_positive: 0.05 }
    exception: approver_required
    owner: "@ledger-qe"
    version: 1

  - rule_id: G-WL-001
    name: 删除或降级资金核心路径需治理委员会书面批准
    protects: [I-18]
    stage: pr.fast
    applies_to: { min_r: R0 }
    check:
      type: command
      command: python tools/require-approval-link.py --flag fund_path_removed --link-prefix "https://gov.example.com/decisions/"
    mode: block
    promote: { min_runs: 1, min_days: 0, max_false_positive: 0 }
    exception: forbidden
    owner: "@quality-stewards"
    version: 1
```

### 3.4 执行模型

#### 3.4.1 组件与事件

| 组件 | 职责 | 部署 |
|---|---|---|
| 事件接收器 `/webhook` | 校验签名（GitHub `X-Hub-Signature-256`；GitLab `X-Gitlab-Token`，字段名未逐字核实），解析事件，触发 CI 运行 | 容器，2 副本 |
| `gate.py run`（CI 作业内） | 读取分类结果，筛出适用规则，逐条执行判据，产出 `results.json` 并 `POST /v1/events`（type `gate_result`） | CI 作业 |
| `gate.py report`（CI 作业末尾） | 向账本查询该 commit 的适用规则与结果，**缺失即未通过**，回传 Git 状态 | CI 作业 |
| 统计作业 | 每日跑 3.5 的 SQL，写看板；触发降级 PR | 定时任务 |
| 反证跑批 | 读取 `falsification/samples/`，在沙箱仓注入样本并等待 `gate/engine` | 季度手动或定时 |

监听事件：

| 事件 | 动作 |
|---|---|
| PR `opened/synchronize/reopened/ready_for_review`；MR webhook `merge_request`；合并队列 `merge_group` / 合并列车 | 运行 `pr.fast` 与 `pre_merge` 规则 |
| 人工批准（PR review submitted / MR approved） | 重跑 `manual` 类规则（批准绑定 commit，新提交使批准失效） |
| CI 回调 `POST /v1/events`（type `pipeline_finished`、`gate_result`） | 写账本；`report` 据此汇总 |

#### 3.4.2 影子态与阻断态

| 项 | 影子（shadow） | 阻断（block） |
|---|---|---|
| 判定执行 | 执行 | 执行 |
| 账本写入 | 写 `gate_result`，`mode_at_run=shadow` | 写 `gate_result`，`mode_at_run=block` |
| Git 回传 | 不回传状态；在 PR 发一条评论（可关闭） | 每条规则一个状态 `gate/<rule_id>`；汇总状态 `gate/engine` |
| 合入影响 | 无 | 任一阻断规则非 `pass` → `gate/engine=failure`，不可合入 |
| CI 作业退出码 | 0 | 有阻断规则失败则非 0 |

#### 3.4.3 回传 Git 必需状态检查（fail-closed）

| 平台 | 配置 | 未上报时的行为 |
|---|---|---|
| GitHub | Ruleset 中 `required_status_checks` 包含 `path-classifier` 与 `gate/engine`，开启 strict（合并前必须与目标分支同步）【页面已抓取但正文被截断，字段名未逐字核实，见来源】 | 检查保持 pending，不可合入 |
| GitLab Ultimate | 外部状态检查（External status checks）：MR 创建/变更时 GitLab 向引擎发 webhook，引擎回 `passed/failed`；项目设置勾选“状态检查必须成功”才能阻断【事实】 | pending 超 2 分钟记为 failed【事实】 |
| GitLab 免费档 | 无外部状态检查；用 CI 作业调用提交状态 API 写 `gate/engine`，并开启“流水线必须成功”（未核实） | 作业未运行 → 流水线无状态 → 不可合入 |

规则：**“是否可合入”只由 `gate.py report` 基于账本判定**。判据本身失败、判据超时（`error`）、结果未上报（账本中查不到）、规则版本不可解析，四者对阻断规则一律视为未通过。

GitHub Ruleset 片段（示意；字段名以官方文档为准）：

```json
{
  "name": "main-protected",
  "target": "branch",
  "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "rules": [
    {
      "type": "required_status_checks",
      "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [
          { "context": "path-classifier" },
          { "context": "gate/engine" }
        ]
      }
    },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 1,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": true,
        "require_last_push_approval": true
      }
    }
  ]
}
```

### 3.5 误拦率统计与晋级/降级

**定义**（沿用 RD-05 §3.3）：分子 = 统计期内经申诉确认为误报的次数；分母 = 该规则统计期内 `verdict=fail` 的次数（不含 `error`）。申诉 48 小时内处理，超时计“未确认”，不入分子。

```sql
-- ledger.v_rule_health：按规则统计近 28 天误拦率与晋级/降级信号（PostgreSQL 16+）
CREATE OR REPLACE VIEW ledger.v_rule_health AS
WITH trig AS (
  SELECT rule_id, count(*) AS fails
  FROM ledger.gate_result
  WHERE verdict = 'fail'
    AND recorded_at >= now() - interval '28 days'
  GROUP BY rule_id
), fp AS (
  SELECT rule_id, count(*) AS confirmed_fp
  FROM ledger.appeal
  WHERE outcome = 'confirmed_false_positive'
    AND decided_at >= now() - interval '28 days'
  GROUP BY rule_id
), fs AS (
  SELECT DISTINCT ON (rule_id) rule_id, (verdict = 'fail') AS last_falsification_ok
  FROM ledger.falsification
  ORDER BY rule_id, injected_at DESC
)
SELECT g.rule_id,
       g.rule_version,
       g.mode,
       g.owner,
       g.spec->'promote'->>'min_runs'           AS min_runs,
       g.spec->'promote'->>'min_days'           AS min_days,
       g.spec->'promote'->>'max_false_positive' AS max_fp,
       coalesce(t.fails, 0)                     AS fails_28d,
       coalesce(f.confirmed_fp, 0)              AS fp_28d,
       CASE WHEN coalesce(t.fails, 0) = 0 THEN NULL
            ELSE round(coalesce(f.confirmed_fp, 0)::numeric / t.fails, 4) END AS fp_rate,
       min(r.recorded_at) FILTER (WHERE r.rule_id IS NOT NULL) AS first_run_at,
       coalesce(fs.last_falsification_ok, false)  AS falsification_ok
FROM ledger.gate_rule g
LEFT JOIN ledger.gate_result r ON r.rule_id = g.rule_id AND r.rules_sha = g.rules_sha
LEFT JOIN trig t ON t.rule_id = g.rule_id
LEFT JOIN fp f   ON f.rule_id = g.rule_id
LEFT JOIN fs ON fs.rule_id = g.rule_id
WHERE (g.rule_id, g.rules_sha) IN (       -- 只看每个规则的最新版本
  SELECT rule_id, rules_sha FROM ledger.gate_rule g2
  WHERE g2.recorded_at = (SELECT max(recorded_at) FROM ledger.gate_rule g3 WHERE g3.rule_id = g2.rule_id)
)
GROUP BY g.rule_id, g.rule_version, g.mode, g.owner, g.rules_sha,
         t.fails, f.confirmed_fp, fs.last_falsification_ok;

-- 晋级候选：影子态、运行 ≥ min_days 天、触发 ≥ min_runs、误拦率 ≤ max_fp、最近一次反证通过
SELECT rule_id, fails_28d, fp_rate, first_run_at
FROM ledger.v_rule_health
WHERE mode = 'shadow'
  AND first_run_at <= now() - make_interval(days => min_days::int)
  AND fails_28d >= min_runs::int
  AND fp_rate <= max_fp
  AND falsification_ok;

-- 降级：近 14 天内“有确认误报的自然周”≥ 2 个，且整体误拦率 > 2 × max_fp
WITH recent AS (
  SELECT r.rule_id, r.recorded_at, a.outcome
  FROM ledger.gate_result r
  LEFT JOIN ledger.appeal a ON a.result_id = r.result_id
  WHERE r.recorded_at >= now() - interval '14 days' AND r.verdict = 'fail'
)
SELECT g.rule_id,
       count(DISTINCT date_trunc('week', rec.recorded_at))
         FILTER (WHERE rec.outcome = 'confirmed_false_positive') AS fp_weeks,
       round(count(*) FILTER (WHERE rec.outcome = 'confirmed_false_positive')::numeric / count(*), 4) AS fp_rate
FROM ledger.gate_rule g
JOIN recent rec ON rec.rule_id = g.rule_id
WHERE g.mode = 'block'
GROUP BY g.rule_id, g.spec->'promote'->>'max_false_positive'
HAVING count(DISTINCT date_trunc('week', rec.recorded_at))
         FILTER (WHERE rec.outcome = 'confirmed_false_positive') >= 2
   AND count(*) FILTER (WHERE rec.outcome = 'confirmed_false_positive')::numeric / count(*)
       > 2 * (g.spec->'promote'->>'max_false_positive')::numeric;
```

> 说明：降级查询把“连续 2 周”近似为“近 14 天内有确认误报的自然周 ≥ 2 个”（示意）；上线前在真实数据上校对，并按需改为滚动 7 天窗口。

晋级由人决定：统计作业每天把候选写入看板并通知 owner；owner 书面确认后在规则仓提 PR 把 `mode` 改为 `block`。降级由系统自动：满足条件即自动提 PR（不自动合并），并暂时在引擎侧按影子态执行该规则（fail-open 仅限此场景，48 小时内 owner 复核）。

### 3.6 例外策略

| `exception` | 含义 | 登记方式 |
|---|---|---|
| `forbidden` | 不可例外（硬规则、不变量层） | 账本拒绝插入 `exception_record` |
| `approver_required` | 需 owner + 质量看护人批准；到期日 ≤ 90 天；必须填补偿控制 | 账本 `exception_record`，`status=active`，到期自动失效 |
| `allowed` | 允许，仅需记录 | 同上，单批准 |

引擎执行 `run` 前先查账本：对 `approver_required/allowed` 且存在有效例外的 `(rule_id, change_id)`，判据结果记 `skipped` 并在 `detail` 中写 `exception_id`。`skipped` 不阻断，但进入例外看板。

### 3.7 反证演练

每个反证样本登记在规则仓 `falsification/samples/<rule_id>/<sample_id>.yaml`：

```yaml
sample_id: FS-G-DEV-003-001
rule_id: G-DEV-003
title: 绕过账务服务直接 UPDATE 余额表
setup:
  sandbox_repo: sandbox/ledger-service
  base_ref: main
  patch: falsification/patches/G-DEV-003/001.patch   # 注入违规代码
  classification_override: { level: L, effective_r: R3 }
expect:
  verdict: fail
  mode_at_run: block
```

跑批流程（`gate falsify`，季度执行）：

1. 读取全部样本，按规则分组；阻断态规则至少 1 个样本，缺样本的规则报告为“无反证样本”。
2. 在沙箱仓从 `base_ref` 建分支 `falsify/<sample_id>`，应用补丁，开 PR；沙箱仓的 `path-classifier.yaml` 与生产一致，必要时用 `classification_override`。
3. 等待 `gate/engine` 状态（上限 30 分钟），读取账本 `gate_result`。
4. 写账本 `falsification`：`sample_id, rule_id, injected_at, expected_verdict, actual_verdict, intercepted(bool), miss_reason, fix_commit, retest_ok`。
5. 生成报告：

```markdown
# 2027-Q1 反证演练报告（示意）

| 规则 | 模式 | 样本数 | 预期 | 实际 | 拦截 | 漏拦原因 | 修复提交 | 复测 |
|---|---|---|---|---|---|---|---|---|
| G-REV-001 | block | 2 | fail | fail | 是 | — | — | — |
| G-DEV-003 | shadow | 3 | fail | pass | 否 | 规则只匹配 `balance.set`，未覆盖 `balance.add` | 9f1c2e | 通过 |
| G-WL-001 | block | 1 | fail | error | 否 | 脚本缺少 `--link-prefix` 参数 | 77ab01 | 通过 |

结论：阻断态规则 3 条，反证通过 2 条；G-WL-001 在修复复测前标记“未验证”。
```

### 3.8 最小实现方案

**选择自写 Python 参考实现，而非纯组合现成工具**。理由：现成策略工具（Conftest/OPA）擅长对 YAML/JSON 数据做声明式判定，但不覆盖“命令退出码 / 指标阈值 / 人工批准”三类判据、影子态、账本写入与 Git 回传的编排；而 GitHub/GitLab 的必需检查只提供“按状态放行”这一层，不提供规则生命周期管理。因此采用**编排器自写 + Conftest 作为可选判据**的组合：涉及 Kubernetes 清单、Helm values 等数据类策略时，规则写成 `check.type=command`，命令为 `conftest test --policy policy/ deploy/`。Conftest 最新版 v0.71.1（2026-10-06，内含 OPA 1.21.1）【事实，GitHub Releases API】。

参考实现（示意，约 170 行；依赖 Python 3.11+ 与 PyYAML）：

```python
#!/usr/bin/env python3
"""门禁引擎参考实现。
run:    在 CI 作业内执行适用规则，结果写 JSON 并上报账本。
report: 向账本查询该 commit 的规则结果，缺失视为未通过，回传 Git 状态。
"""
import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request

import yaml

OPS = {"<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b, "==": lambda a, b: a == b}


def r_num(r):
    return int(r[1:])


def http_json(method, url, body=None, headers=None, timeout=30):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json", **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.load(resp)


def load_rules(path, classification):
    with open(path, encoding="utf-8") as f:
        rules = yaml.safe_load(f)["rules"]
    if classification is None:            # 分级失败：全部规则适用（fail-closed）
        return rules
    out = []
    for r in rules:
        if r_num(classification["effective_r"]) < r_num(r["applies_to"]["min_r"]):
            continue
        levels = r["applies_to"].get("levels")
        if levels and classification["level"] not in levels:
            continue
        out.append(r)
    return out


def judge_command(spec, ctx):
    proc = subprocess.run(spec["command"], shell=True, cwd=ctx.get("cwd"),
                          capture_output=True, text=True, timeout=spec.get("timeout_sec", 600))
    return ("pass" if proc.returncode == 0 else "fail"), {
        "exit_code": proc.returncode, "stdout_tail": proc.stdout[-2000:], "stderr_tail": proc.stderr[-2000:]}


def judge_metric(spec, ctx):
    with open(spec["metrics_file"], encoding="utf-8") as f:
        value = json.load(f)
    for key in spec["metric"].split("."):
        value = value[key]
    ok = OPS[spec["op"]](value, spec["threshold"])
    return ("pass" if ok else "fail"), {"metric": spec["metric"], "value": value,
                                         "op": spec["op"], "threshold": spec["threshold"]}


def judge_manual(spec, ctx):
    with open(ctx["approvals_file"], encoding="utf-8") as f:   # 适配器从 Git 平台拉取的批准列表
        approvals = json.load(f)
    humans = {a["user"] for a in approvals
              if a.get("kind") == "human" and a.get("sha") == ctx["sha"] and a.get("state") == "APPROVED"}
    ok = len(humans) >= spec["min_approvals"]
    return ("pass" if ok else "fail"), {"human_approvals": len(humans), "required": spec["min_approvals"]}


JUDGES = {"command": judge_command, "metric": judge_metric, "manual": judge_manual}


def run_rule(rule, ctx):
    started = time.monotonic()
    try:
        verdict, detail = JUDGES[rule["check"]["type"]](rule["check"], ctx)
    except Exception as exc:              # 超时、文件缺失、命令找不到等一律 error
        verdict, detail = "error", {"error": repr(exc)}
    return {"rule_id": rule["rule_id"], "rule_version": rule["version"], "rules_sha": ctx["rules_sha"],
            "change_id": ctx["change_id"], "commit_sha": ctx["sha"], "requirement_id": ctx["requirement_id"],
            "verdict": verdict, "mode_at_run": rule["mode"], "protects": rule["protects"],
            "detail": detail, "duration_ms": int((time.monotonic() - started) * 1000),
            "pipeline_run_id": ctx["pipeline_run_id"], "produced_by": "tool", "actor_id": "gate-engine"}


def cmd_run(args):
    classification = None                      # "-" 表示分级失败：全部规则适用（fail-closed）
    if args.classification != "-":
        with open(args.classification, encoding="utf-8") as f:
            classification = json.load(f)
    ctx = {"sha": args.sha, "change_id": args.change_id, "requirement_id": args.requirement_id,
           "rules_sha": args.rules_sha, "pipeline_run_id": args.pipeline_run_id,
           "approvals_file": args.approvals, "cwd": args.workdir}
    results = [run_rule(r, ctx) for r in load_rules(args.rules, classification)]
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    headers = {"Authorization": f"Bearer {args.ledger_token}"}
    http_json("POST", f"{args.ledger}/v1/events", {"type": "gate_result", "items": results}, headers)
    blocking = [r for r in results if r["mode_at_run"] == "block" and r["verdict"] != "pass"]
    sys.exit(1 if blocking else 0)        # 影子态失败不影响退出码


def cmd_report(args):
    with open(args.token_file, encoding="utf-8") as f:
        token = f.read().strip()
    headers = {"Authorization": f"Bearer {token}"}
    url = f"{args.ledger}/v1/changes/{args.change_id}/gate-status?sha={args.sha}"
    status = http_json("GET", url, headers=headers)
    contexts, ok = [], True
    for item in status["applicable"]:            # 账本返回适用规则及其结果；无结果时 verdict="missing"
        if item["mode"] != "block":
            continue
        passed = item["verdict"] == "pass"
        ok = ok and passed
        contexts.append({"context": f"gate/{item['rule_id']}",
                         "state": "success" if passed else "failure",
                         "description": item["verdict"]})
    contexts.append({"context": "gate/engine", "state": "success" if ok else "failure",
                     "description": f"{sum(c['state'] == 'success' for c in contexts)} block rules pass"})
    for c in contexts:
        post_status(args, c)
    sys.exit(0 if ok else 1)


def post_status(args, ctx):
    desc = ctx["description"][:140]
    if args.platform == "github":
        url = f"https://{args.git_host}/api/v3/repos/{args.repo}/statuses/{args.sha}"
        body = {"state": ctx["state"], "context": ctx["context"], "description": desc,
                "target_url": args.target_url}
        headers = {"Authorization": f"Bearer {args.token}", "Accept": "application/vnd.github+json"}
    else:
        url = f"https://{args.git_host}/api/v4/projects/{args.repo}/statuses/{args.sha}"
        body = {"state": ctx["state"], "name": ctx["context"], "description": desc,
                "target_url": args.target_url}
        headers = {"PRIVATE-TOKEN": args.token}
    try:
        http_json("POST", url, body, headers)
    except urllib.error.HTTPError as exc:
        print(f"status post failed: {exc.code} {exc.read()[:200]!r}", file=sys.stderr)
        raise SystemExit(2)


def main():
    p = argparse.ArgumentParser(prog="gate")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    for name in ("--rules", "--classification", "--sha", "--change-id", "--requirement-id", "--rules-sha",
                 "--pipeline-run-id", "--approvals", "--ledger", "--ledger-token", "--out"):
        r.add_argument(name, required=True)
    r.add_argument("--workdir", default=".")
    r.set_defaults(func=cmd_run)
    q = sub.add_parser("report")
    for name in ("--ledger", "--change-id", "--sha", "--platform", "--git-host", "--repo",
                 "--token-file", "--token"):
        q.add_argument(name, required=True)
    q.set_defaults(func=cmd_report)
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
```

需要按实际环境调整的地方：账本 API 路径与鉴权；`approvals_file` 由适配器从 GitHub Reviews / GitLab Approvals API 生成；`target_url` 指向账本中该变更的门禁页面；生产环境建议把 `shell=True` 的命令改为固定可执行文件 + 参数列表。

### 3.9 判据与阈值

| 判据 | 建议起点（需用基线校准） |
|---|---|
| 影子期 | ≥ 14 天且触发 ≥ 100 次（硬规则豁免） |
| 晋级误拦率 | ≤ 2%（资金路径规则）/ ≤ 5%（其他） |
| 自动降级 | 连续 2 周 > 2 × `max_false_positive` |
| 反证通过率 | 阻断态规则 100%；漏拦规则修复复测前标记“未验证” |
| `gate/engine` 平均回传时延 | PR 快门禁 ≤ 10 分钟（P95） |
| 门禁结果入账率 | 100%（CI 回调失败重试 3 次，仍失败则 `gate/engine` 不上报 = 不可合入） |

### 3.10 证据

| 证据 | 位置 |
|---|---|
| 规则定义与版本 | 规则仓 Git 历史；账本 `gate_rule` 快照（每次规则仓合入写一行） |
| 每次判定 | 账本 `gate_result`（含 `rule_version`、`rules_sha`、`detail`、`duration_ms`） |
| Git 状态 | PR 检查页；账本 `evidence_link(evidence_type=gate_result)` 的 `payload.status` |
| 误拦申诉 | 账本 `appeal` |
| 例外 | 账本 `exception_record` |
| 反证 | 账本 `falsification` + 季度报告（对象存储） |

### 3.11 失败处理

| 情形 | 处理 |
|---|---|
| 误拦 | 作者在 PR 评论 `/gate appeal <rule_id>` → 账本建 `appeal`；owner 48 小时内裁定；确认误报计入分子。误拦不解除阻断，走例外登记 |
| 引擎不可用 | `gate/engine` 不上报 → 不可合入；值班 30 分钟内恢复。连续 2 小时不可用由质量看护人宣布“破窗”：在 Ruleset 临时移除 `gate/engine`，事件写账本，恢复后 48 小时内对破窗期合入的变更补跑并补审 |
| 规则版本不可解析 | `report` 对该变更全部阻断规则判 `missing` → failure |
| GitLab 免费档 | 见 3.4.3 降级方案 |
| 平台不支持合并队列 | 在 PR 流水线末尾增加“与目标分支同步后重跑”的手动步骤；`strict` 开启时 GitHub 已要求同步 |

### 3.12 实施成本

估计 18 人日：引擎与事件接收器 8、规则仓与首批规则 5、反证跑批与报告 3、看板 2。依赖：措施 A 的分类结果；措施 C 的账本与 `/v1/changes/{id}/gate-status` 接口；Git 平台管理员权限配置 Ruleset / 外部状态检查。

### 3.13 验证方式

1. 对 30 个历史 PR 回放规则，影子结果与人工结论一致率 ≥ 95%。
2. **反证**（3.7）：每条阻断态规则至少 1 个样本被拦截；额外注入“判据进程被 kill”“账本不可达”两个故障样本，验证 `gate/engine` 均为 failure 而非 success。
3. 把规则仓某条规则的 `mode` 改回 `shadow`，确认下一 PR 不再因该规则阻断，且账本 `mode_at_run` 随之变化。

---

## 4. 措施 C：证据账本

### 4.1 做什么

一个 PostgreSQL schema `ledger`：实体表（需求、变更、评审、测试运行、门禁结果、制品、缺陷、事故、例外、反证）加一张追加式关联表 `evidence_link`，由三类适配器写入（Git 平台 webhook、CI 流水线回调、JUnit XML 解析），对外提供按需求 ID 导出证据包的 API。

### 4.2 怎么做

| 步 | 内容 | 责任人 | 产物 |
|---|---|---|---|
| 1 | DBA 执行 DDL（4.3.1），创建 `ledger_owner/ledger_writer/ledger_reader` 三个角色 | DBA | schema、角色 |
| 2 | 部署 `/v1/events` 写入服务：校验 token、校验类型、写表；拒绝任何 UPDATE/DELETE | 平台团队 | 服务 |
| 3 | 接 Git webhook 适配器（PR/MR 事件、评审事件、合并事件） | 平台团队 | 适配器 |
| 4 | 接 CI 回调适配器（流水线结束、门禁结果、制品 digest） | 平台团队 | 适配器 |
| 5 | 接 JUnit XML 解析器（CI 作业内运行，上传报告到对象存储后写 `test_run`） | 测试工具工程师 | 解析器 |
| 6 | 上线导出 API `/api/v1/requirements/{id}/evidence-pack` 与签名 | 平台团队 | API |
| 7 | 每日哈希锚定作业：把当日 `evidence_link` 的 Merkle 根签名归档 | 平台团队 | 锚定记录 |
| 8 | 需求管理工具通过 `POST /v1/events(type=requirement)` 同步需求与不变量 | 需求线接口人 | 需求投影 |

### 4.3 PostgreSQL DDL

分两类表：**投影表**（`requirement`、`change_record`，可更新，保存源系统当前状态）与**事件表**（其余，追加式，由触发器拒绝 UPDATE/DELETE/TRUNCATE，时间戳由数据库生成，调用方不能指定）。

```sql
-- PostgreSQL 16+（官方当前版 19，2026-11-19 发布【事实】）；示意，按实际版本校对
CREATE SCHEMA IF NOT EXISTS ledger;

CREATE TYPE ledger.producer      AS ENUM ('human', 'tool', 'agent');
CREATE TYPE ledger.stage_t       AS ENUM ('req', 'design', 'dev', 'test', 'release_candidate', 'ops');
CREATE TYPE ledger.evidence_type AS ENUM ('ac', 'spec', 'approval', 'scan', 'test_report', 'gate_result',
                                          'artifact', 'defect', 'incident', 'trace', 'classification',
                                          'exception', 'falsification');
CREATE TYPE ledger.verdict_t     AS ENUM ('pass', 'fail', 'error', 'skipped');
CREATE TYPE ledger.gate_mode     AS ENUM ('shadow', 'block');

-- ---------- 投影表（可更新） ----------
CREATE TABLE ledger.requirement (
  requirement_id  text PRIMARY KEY,
  title           text NOT NULL,
  risk_level      text NOT NULL CHECK (risk_level ~ '^R[0-6]$'),
  invariants      text[] NOT NULL DEFAULT '{}',
  ac_count        int NOT NULL DEFAULT 0,
  ai_feature_flag boolean NOT NULL DEFAULT false,
  approver        text,
  source          text NOT NULL,
  first_seen_at   timestamptz NOT NULL DEFAULT now(),
  last_seen_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE ledger.change_record (
  change_id         text PRIMARY KEY,                 -- <platform>:<repo>#<number>
  platform          text NOT NULL CHECK (platform IN ('github', 'gitlab')),
  repo              text NOT NULL,
  number            int NOT NULL,
  url               text NOT NULL,
  author            text NOT NULL,
  source_label      text,
  ai_participation  text,
  requirement_id    text REFERENCES ledger.requirement (requirement_id),
  head_sha          text NOT NULL,
  base_ref          text NOT NULL,
  level             text CHECK (level IN ('L', 'H', 'N', 'S')),
  effective_r       text CHECK (effective_r ~ '^R[0-6]$'),
  touch_fund_path   boolean,
  whitelist_change  boolean,
  fund_path_removed boolean,
  classification    jsonb,
  rules_sha         text,
  state             text NOT NULL DEFAULT 'open',
  merged_at         timestamptz,
  merged_by         text,
  merge_commit      text,
  first_seen_at     timestamptz NOT NULL DEFAULT now(),
  last_seen_at      timestamptz NOT NULL DEFAULT now()
);

-- ---------- 追加式事件表 ----------
CREATE TABLE ledger.evidence_link (
  seq            bigint NOT NULL,                     -- 由 seal_link 触发器分配
  link_id        uuid NOT NULL DEFAULT gen_random_uuid() UNIQUE,
  requirement_id text NOT NULL,                       -- 无需求的变更填 'CHORE'
  change_id      text,
  stage          ledger.stage_t NOT NULL,
  evidence_type  ledger.evidence_type NOT NULL,
  evidence_uri   text NOT NULL,                       -- 源系统地址或对象存储 URI
  sha256         text CHECK (sha256 ~ '^[0-9a-f]{64}$'),
  commit_sha     text,
  subject_digest text,                                -- 制品类：镜像 digest
  payload        jsonb NOT NULL DEFAULT '{}',
  produced_by    ledger.producer NOT NULL,
  actor_id       text NOT NULL,                       -- 人账号、工具名或 Agent 标识
  model_ref      text,
  skill_ref      text,
  signed_by      text,
  created_at     timestamptz NOT NULL DEFAULT now(),  -- 实际值由触发器覆盖
  prev_hash      text NOT NULL,
  entry_hash     text NOT NULL,
  PRIMARY KEY (seq),
  CHECK ((produced_by = 'agent') = (model_ref IS NOT NULL)),
  CHECK ((evidence_type = 'approval') = (signed_by IS NOT NULL)),
  CHECK (stage IN ('req', 'design') OR commit_sha IS NOT NULL)
);
CREATE SEQUENCE ledger.evidence_link_seq;
CREATE INDEX evidence_link_change_idx ON ledger.evidence_link (change_id);
CREATE INDEX evidence_link_commit_idx ON ledger.evidence_link (commit_sha);
CREATE INDEX evidence_link_type_idx   ON ledger.evidence_link (evidence_type, created_at);

CREATE TABLE ledger.review (
  review_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  change_id     text NOT NULL,
  commit_sha    text NOT NULL,
  reviewer_type text NOT NULL CHECK (reviewer_type IN ('human', 'agent')),
  reviewer      text NOT NULL,
  state         text NOT NULL,                        -- APPROVED / CHANGES_REQUESTED / COMMENTED
  round         int NOT NULL,
  critical_findings int NOT NULL DEFAULT 0,
  recorded_at   timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE ledger.test_run (
  test_run_id      uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  change_id        text NOT NULL,
  commit_sha       text NOT NULL,
  pipeline_run_id  text NOT NULL,
  test_type        text NOT NULL CHECK (test_type IN ('unit', 'property', 'mutation', 'contract', 'integration')),
  covers_ac        text[] NOT NULL DEFAULT '{}',
  covers_invariants text[] NOT NULL DEFAULT '{}',
  tests_total      int NOT NULL,
  tests_failed     int NOT NULL,
  tests_skipped    int NOT NULL,
  mutation_score   numeric(5, 4),
  flaky_flag       boolean NOT NULL DEFAULT false,
  dataset_version  text,
  report_uri       text NOT NULL,
  report_sha256    text NOT NULL,
  recorded_at      timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE ledger.gate_rule (
  rule_id      text NOT NULL,
  rule_version int NOT NULL,
  rules_sha    text NOT NULL,
  mode         ledger.gate_mode NOT NULL,
  protects     text[] NOT NULL,
  owner        text NOT NULL,
  spec         jsonb NOT NULL,
  recorded_at  timestamptz NOT NULL DEFAULT clock_timestamp(),
  PRIMARY KEY (rule_id, rule_version, rules_sha)
);

CREATE TABLE ledger.gate_result (
  result_id       uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  rule_id         text NOT NULL,
  rule_version    int NOT NULL,
  rules_sha       text NOT NULL,
  change_id       text NOT NULL,
  commit_sha      text NOT NULL,
  requirement_id  text NOT NULL,
  verdict         ledger.verdict_t NOT NULL,
  mode_at_run     ledger.gate_mode NOT NULL,
  detail          jsonb NOT NULL DEFAULT '{}',
  report_uri      text,
  duration_ms     int,
  pipeline_run_id text NOT NULL,
  produced_by     ledger.producer NOT NULL DEFAULT 'tool',
  actor_id        text NOT NULL,
  recorded_at     timestamptz NOT NULL DEFAULT clock_timestamp(),
  UNIQUE (rule_id, rules_sha, commit_sha, pipeline_run_id)
);
CREATE INDEX gate_result_change_idx ON ledger.gate_result (change_id, commit_sha);

CREATE TABLE ledger.appeal (
  appeal_id   uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  result_id   uuid NOT NULL REFERENCES ledger.gate_result (result_id),
  raised_by   text NOT NULL,
  reason      text NOT NULL,
  outcome     text CHECK (outcome IN ('open', 'confirmed_false_positive', 'rejected')),
  decided_by  text,
  decided_at  timestamptz,
  recorded_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE ledger.exception_record (
  exception_id        uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  rule_id             text NOT NULL,
  change_id           text,
  path_glob           text,
  reason              text NOT NULL,
  compensating_control text NOT NULL,
  approvers           text[] NOT NULL,                 -- owner + 质量看护人
  expires_at          timestamptz NOT NULL CHECK (expires_at <= recorded_at + interval '90 days'),
  status              text NOT NULL DEFAULT 'active',
  recorded_at         timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE ledger.falsification (
  falsification_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  sample_id        text NOT NULL,
  rule_id          text NOT NULL,
  sandbox_change_id text NOT NULL,
  expected_verdict ledger.verdict_t NOT NULL,
  actual_verdict   ledger.verdict_t NOT NULL,
  intercepted      boolean NOT NULL,
  miss_reason      text,
  fix_commit       text,
  retest_ok        boolean,
  injected_at      timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE ledger.artifact (
  artifact_id     uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  subject_digest  text NOT NULL UNIQUE,                -- OCI 镜像 digest
  repository      text NOT NULL,
  source_commit   text NOT NULL,
  pipeline_run_id text NOT NULL,
  sbom_uri        text,
  signature_uri   text,
  provenance_uri  text,
  recorded_at     timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE ledger.defect (
  defect_id       text PRIMARY KEY,                    -- 缺陷库编号
  change_id       text,
  requirement_id  text,
  is_fund_related boolean NOT NULL DEFAULT false,
  found_stage     ledger.stage_t NOT NULL,
  escaped         boolean NOT NULL DEFAULT false,
  severity        text NOT NULL,
  recorded_at     timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE ledger.incident (
  incident_id    text PRIMARY KEY,
  title          text NOT NULL,
  severity       text NOT NULL,
  fund_related   boolean NOT NULL DEFAULT false,
  change_ids     text[] NOT NULL DEFAULT '{}',
  occurred_at    timestamptz NOT NULL,
  recorded_at    timestamptz NOT NULL DEFAULT clock_timestamp()
);

-- ---------- 追加式与时间戳保护 ----------
CREATE FUNCTION ledger.forbid_mutation() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'ledger is append-only: % on % is forbidden', TG_OP, TG_TABLE_NAME;
END $$;

CREATE FUNCTION ledger.seal_link() RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
  last_hash text;
BEGIN
  PERFORM pg_advisory_xact_lock(hashtext('ledger.link:' || NEW.requirement_id));
  SELECT entry_hash INTO last_hash
    FROM ledger.evidence_link
   WHERE requirement_id = NEW.requirement_id
   ORDER BY seq DESC LIMIT 1;
  NEW.seq        := nextval('ledger.evidence_link_seq');
  NEW.created_at := clock_timestamp();                 -- 禁止回填时间戳
  NEW.prev_hash  := coalesce(last_hash, 'GENESIS');
  NEW.entry_hash := encode(sha256(convert_to(
      NEW.prev_hash || '|' || NEW.seq::text || '|' || NEW.created_at::text || '|'
      || NEW.requirement_id || '|' || coalesce(NEW.change_id, '') || '|'
      || NEW.evidence_type::text || '|' || NEW.evidence_uri || '|' || coalesce(NEW.sha256, '')
      || '|' || coalesce(NEW.commit_sha, '') || '|' || NEW.payload::text, 'UTF8')), 'hex');
  RETURN NEW;
END $$;

CREATE TRIGGER evidence_link_seal BEFORE INSERT ON ledger.evidence_link
  FOR EACH ROW EXECUTE FUNCTION ledger.seal_link();

DO $$
DECLARE
  t text;
BEGIN
  FOREACH t IN ARRAY ARRAY['evidence_link', 'review', 'test_run', 'gate_rule', 'gate_result', 'appeal',
                           'exception_record', 'falsification', 'artifact', 'defect', 'incident'] LOOP
    EXECUTE format('CREATE TRIGGER %I BEFORE UPDATE OR DELETE OR TRUNCATE ON ledger.%I '
                   'FOR EACH STATEMENT EXECUTE FUNCTION ledger.forbid_mutation()', t || '_no_mutation', t);
  END LOOP;
END $$;

-- 每日锚定：把当日 evidence_link 的 Merkle 根归档（示意；根的计算与签名由外部作业完成）
CREATE TABLE ledger.anchor (
  anchor_day   date NOT NULL,
  first_seq    bigint NOT NULL,
  last_seq     bigint NOT NULL,
  merkle_root  text NOT NULL,
  signature    text NOT NULL,
  recorded_at  timestamptz NOT NULL DEFAULT clock_timestamp(),
  PRIMARY KEY (anchor_day)
);
CREATE TRIGGER anchor_no_mutation BEFORE UPDATE OR DELETE OR TRUNCATE ON ledger.anchor
  FOR EACH STATEMENT EXECUTE FUNCTION ledger.forbid_mutation();

-- ---------- 角色与权限 ----------
CREATE ROLE ledger_writer NOLOGIN;
CREATE ROLE ledger_reader NOLOGIN;
GRANT USAGE ON SCHEMA ledger TO ledger_writer, ledger_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA ledger TO ledger_reader;
GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA ledger TO ledger_writer;
GRANT UPDATE ON ledger.requirement, ledger.change_record TO ledger_writer;   -- 仅投影表可更新
GRANT USAGE ON ALL SEQUENCES IN SCHEMA ledger TO ledger_writer;
REVOKE UPDATE, DELETE, TRUNCATE ON ALL TABLES IN SCHEMA ledger FROM ledger_writer;
GRANT ledger_writer TO svc_ledger_api, svc_gate_engine, svc_ci_adapter;
GRANT ledger_reader TO svc_export_api, role_auditor;
```

### 4.4 适配器写入字段

所有写入都经 `POST /v1/events`，请求体 `{"type": "<类型>", "source": {...}, "items": [...]}`，服务端补 `recorded_at`，调用方传入的时间只放进 `payload`，不进 `*_at` 列。

| 适配器 | 触发 | 写入表 | 关键字段 |
|---|---|---|---|
| Git webhook | PR/MR `opened/synchronize/reopened/merged/closed`；review/approval 事件 | `change_record`（upsert）、`evidence_link`（`classification`） | `change_id, platform, repo, number, author, head_sha, base_ref, state, merged_at, merged_by, merge_commit`；`payload` 保留原始 webhook（去除 PII） |
| Git webhook（评审） | `pull_request_review.submitted`、MR approved/unapproved | `review`、`evidence_link(approval)` | `change_id, commit_sha, reviewer_type, reviewer, state, round, critical_findings`；`evidence_link.signed_by=reviewer`，`produced_by=human/agent` |
| CI 回调 | 流水线结束、门禁结果、制品推送 | `gate_result`、`artifact`、`evidence_link(gate_result/artifact)` | `rule_id, rule_version, rules_sha, commit_sha, verdict, mode_at_run, detail, pipeline_run_id`；`subject_digest, source_commit, sbom_uri, signature_uri, provenance_uri` |
| JUnit 解析器 | CI 测试作业结束后 | `test_run`、`evidence_link(test_report)` | 见 4.4.1 |

#### 4.4.1 JUnit XML 解析（示意，约 40 行）

```python
#!/usr/bin/env python3
"""解析 JUnit XML（Surefire/JUnit 5 方言），上传报告后写账本。
用法：python junit-to-ledger.py target/surefire-reports/TEST-*.xml --change-id C --sha S --run P \
        --type unit --invariants I-03,I-06 --ac AC-1,AC-2 --ledger https://ledger.internal
"""
import glob
import hashlib
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET


def parse(paths):
    cases = []
    for path in paths:
        root = ET.parse(path).getroot()
        suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
        for suite in suites:
            for case in suite.iter("testcase"):
                status = "passed"
                if case.find("failure") is not None:
                    status = "failed"
                elif case.find("error") is not None:
                    status = "error"
                elif case.find("skipped") is not None:
                    status = "skipped"
                cases.append({"classname": case.get("classname"), "name": case.get("name"),
                              "time": float(case.get("time", "0")), "status": status})
    return cases


def main():
    args = sys.argv[1:]
    opt = {args[i]: args[i + 1] for i in range(1, len(args) - 1, 2) if args[i].startswith("--")}
    files = sorted(glob.glob(args[0]))
    cases = parse(files)
    counts = {s: sum(1 for c in cases if c["status"] == s) for s in ("passed", "failed", "error", "skipped")}
    blob = "".join(open(f, encoding="utf-8").read() for f in files)
    sha256 = hashlib.sha256(blob.encode("utf-8")).hexdigest()
    event = {
        "type": "test_run",
        "items": [{
            "change_id": opt["--change-id"], "commit_sha": opt["--sha"], "pipeline_run_id": opt["--run"],
            "test_type": opt["--type"], "covers_ac": opt.get("--ac", "").split(","),
            "covers_invariants": [i for i in opt.get("--invariants", "").split(",") if i],
            "tests_total": len(cases), "tests_failed": counts["failed"] + counts["error"],
            "tests_skipped": counts["skipped"],
            "report_uri": f"{opt.get('--bucket', 's3://mm-evidence')}/{opt['--run']}/junit.xml",
            "report_sha256": sha256,
        }],
        "cases": cases,
    }
    req = urllib.request.Request(f"{opt['--ledger']}/v1/events", data=json.dumps(event).encode(),
                                 headers={"Content-Type": "application/json",
                                          "Authorization": f"Bearer {os.environ['LEDGER_WRITER_TOKEN']}"},
                                 method="POST")
    with urllib.request.urlopen(req, timeout=30) as resp:
        print(resp.status, resp.read().decode())
    sys.exit(1 if counts["failed"] + counts["error"] > 0 else 0)


if __name__ == "__main__":
    main()
```

JUnit XML 没有官方 schema，各工具是方言关系（Ant/Surefire 传统格式）【事实，第三方整理】；解析器按 `<testsuite>/<testcase>` 与子元素 `failure/error/skipped` 处理，上线前用本团队 Surefire 实际报告校对。

### 4.5 查询 API：按需求 ID 导出证据包

| 项 | 定义 |
|---|---|
| 端点 | `GET /api/v1/requirements/{requirement_id}/evidence-pack` |
| 查询参数 | `version`（产品版本，可选）、`from/to`（可选，时间范围）、`format=json\|zip` |
| 鉴权 | OIDC 令牌；研发与质量看护人按项目范围读；`role_auditor` 只读全部 |
| 响应 | 见下例；`zip` 形式附带 `manifest.json` + 各 `evidence_uri` 对应文件 + 签名（Ed25519，密钥在 KMS） |
| 耗时目标 | 单需求 ≤ 5 秒（证据 ≤ 2,000 条）；超出走异步导出 |

```json
{
  "requirement_id": "MM-2027-0188",
  "exported_at": "2027-03-01T08:00:00Z",
  "exported_by": "svc_export_api",
  "requirement": {
    "risk_level": "R3",
    "invariants": ["I-03", "I-06"],
    "ac_count": 7,
    "approver": "li.wei@example.com"
  },
  "changes": [
    {
      "change_id": "github:pay/ledger-service#482",
      "url": "https://github.example.com/pay/ledger-service/pull/482",
      "merge_commit": "3c9f1a2b7d4e6f8a9b0c1d2e3f4a5b6c7d8e9f01",
      "merged_at": "2027-02-20T09:12:33Z",
      "merged_by": "zhang.san",
      "level": "L",
      "effective_r": "R3",
      "reviews": [
        {"reviewer": "li.wei", "reviewer_type": "human", "state": "APPROVED", "round": 2,
         "commit_sha": "3c9f1a2b7d4e6f8a9b0c1d2e3f4a5b6c7d8e9f01"}
      ],
      "test_runs": [
        {"test_type": "mutation", "mutation_score": 0.78, "covers_invariants": ["I-03"],
         "report_uri": "s3://mm-evidence/run-8812/junit.xml", "report_sha256": "9b1c…"}
      ],
      "gates": [
        {"rule_id": "G-REV-001", "rule_version": 3, "verdict": "pass", "mode_at_run": "block",
         "pipeline_run_id": "8812", "recorded_at": "2027-02-20T08:40:11Z"}
      ],
      "exceptions": [],
      "artifacts": [
        {"subject_digest": "sha256:5e7f…", "source_commit": "3c9f1a2b7d4e6f8a9b0c1d2e3f4a5b6c7d8e9f01",
         "sbom_uri": "s3://mm-evidence/sbom/5e7f.json", "signature_uri": "s3://mm-evidence/sig/5e7f.sig"}
      ]
    }
  ],
  "defects": [],
  "incidents": [],
  "evidence_links": [
    {"seq": 10412, "stage": "dev", "evidence_type": "approval", "evidence_uri": "https://github.example.com/pay/ledger-service/pull/482#pullrequestreview-91",
     "commit_sha": "3c9f1a2b7d4e6f8a9b0c1d2e3f4a5b6c7d8e9f01", "produced_by": "human", "actor_id": "li.wei",
     "signed_by": "li.wei", "created_at": "2027-02-20T08:31:02Z", "entry_hash": "ab12…", "prev_hash": "00ff…"}
  ],
  "anchor": {"anchor_day": "2027-02-20", "merkle_root": "7d3a…", "signature": "MEUCIQ…"}
}
```

导出 SQL 核心（示意）：

```sql
SELECT jsonb_build_object(
  'changes',   (SELECT jsonb_agg(to_jsonb(c)) FROM ledger.change_record c
                WHERE c.requirement_id = $1),
  'reviews',   (SELECT jsonb_agg(to_jsonb(r)) FROM ledger.review r
                JOIN ledger.change_record c ON c.change_id = r.change_id WHERE c.requirement_id = $1),
  'test_runs', (SELECT jsonb_agg(to_jsonb(t)) FROM ledger.test_run t
                JOIN ledger.change_record c ON c.change_id = t.change_id WHERE c.requirement_id = $1),
  'gates',     (SELECT jsonb_agg(to_jsonb(g)) FROM ledger.gate_result g WHERE g.requirement_id = $1),
  'links',     (SELECT jsonb_agg(to_jsonb(l)) FROM ledger.evidence_link l WHERE l.requirement_id = $1)
);
```

### 4.6 判据与阈值

| 判据 | 建议起点（需用基线校准） |
|---|---|
| 门禁结果入账率 | 100%（与 Git 检查页逐条比对） |
| 证据完整度：`effective_r ≥ R3` 的已合入变更具备 分类 + 评审 + 测试 + 门禁 + 制品 五类证据 | 100%（Q3 起） |
| 导出 API 可用性 | ≥ 99.5%；P95 ≤ 5 秒 |
| 锚定作业 | 每日 1 次，失败告警 15 分钟内响应 |
| 审计抽样请求响应 | 1 个工作日内 |

### 4.7 证据

账本本身就是证据的索引：`evidence_link` 行 + `entry_hash` 链 + 每日 `anchor` 签名；证据包导出件及其签名存对象存储 `mm-evidence/exports/`；导出动作记录在导出服务日志（含请求人、需求 ID、时间）。

### 4.8 保留与权限

| 角色 | 权限 | 说明 |
|---|---|---|
| `ledger_owner`（迁移角色，仅 DBA 持有） | DDL | 表所有者绕过 GRANT，不得用于应用连接 |
| `ledger_writer` → `svc_ledger_api`、`svc_gate_engine`、`svc_ci_adapter` | INSERT；投影表 UPDATE | 通过 `/v1/events` 间接写入，不直连生产库（引擎与适配器直连仅在内网） |
| `ledger_reader` → `svc_export_api`、`role_auditor` | SELECT | 审计方只读 |
| 研发人员 | 经导出 API 按项目范围读 | 不直接查库 |
| 留存 | 7 年【待确认，法务】；事件表按 `recorded_at` 月分区（MVP 不分区，Q3 加） | 超期归档到对象存储，`anchor` 永久保留 |
| 审计 | 每日锚定 + 每季度由内审重算 Merkle 根比对；数据库层可用 pgaudit 记录 DDL 与权限变更（pgaudit 未核实） | 账本不接受 `created_at` 由调用方指定 |

### 4.9 失败处理

| 情形 | 处理 |
|---|---|
| 账本不可用 | `/v1/events` 返回非 2xx → CI 作业重试 3 次（指数退避）→ 仍失败则作业失败，`gate/engine` 不上报，不可合入 |
| webhook 丢失 | 每小时对账作业：拉取过去 1 小时已合入 PR 列表，缺失的补 `change_record`（标记 `payload.backfilled=true`，时间戳仍是写入时刻，不伪造） |
| 报告文件过大 | 只存对象存储 URI + sha256；账本行 `payload` 上限 64 KB |
| 平台不支持 webhook 签名 | 用 IP 白名单 + 双向 TLS 作为降级，并登记为待确认事项 |

### 4.10 实施成本

估计 16 人日（见摘要表）。依赖：PostgreSQL 实例与三角色权限流程；对象存储桶；KMS 签名密钥；需求管理工具的导出接口。

### 4.11 验证方式

1. 端到端：打开一个 PR → 分类 → 门禁 → 合并 → 制品推送，按需求 ID 导出证据包，五类证据齐全。
2. **反证**：①以 `ledger_writer` 执行 `UPDATE ledger.gate_result SET verdict='pass'` → 必须被触发器拒绝；②插入 `evidence_link` 时指定 `created_at = '2020-01-01'` → 读回的 `created_at` 必须是当前时间；③篡改任一历史行后重算 Merkle 根 → 与 `anchor` 不一致。

---

## 5. 实施顺序与依赖

| 周 | 交付 | 依赖 |
|---|---|---|
| W3 | 措施 A：白名单 v1、分类脚本、CI 接入（先不写账本） | 仓库目录盘点 |
| W5 | 措施 C MVP：DDL、`/v1/events`、Git 适配器；分类结果开始入账 | DBA、数据库实例 |
| W6 | 措施 B 引擎：规则仓、`gate.py run/report`、`gate/engine` 必需检查；硬规则阻断 | A 的分类结果、C 的 `gate-status` 接口 |
| W7–W8 | CI 回调与 JUnit 适配器；误拦看板 | CI 产物格式统一 |
| W9 | 首轮反证演练（硬规则 + 影子规则 + 故障样本） | 沙箱仓 |
| W11–W12 | 例外登记、申诉通道、首批影子规则晋级评审 | 治理委员会例外政策 |
| Q3 | 导出 API 与签名、锚定作业、审计预演 | KMS、法务确认留存期 |

## 6. 待确认 / 未核实事项

| # | 事项 | 状态 | 影响 |
|---|---|---|---|
| 1 | 代码托管平台最终是 GitHub Enterprise 还是 GitLab（及版本/档位） | 待确认 | 决定 3.4.3 走 Ruleset、外部状态检查还是提交状态 |
| 2 | GitHub Ruleset JSON 字段名、提交状态 API 字段名、标签 API 字段名 | 未逐字核实（文档页抓取被截断） | 配置前对照官方文档核对 |
| 3 | GitLab 提交状态端点 `POST /projects/:id/statuses/:sha`、`add_labels` 参数、“流水线必须成功”设置名 | 未核实 | 免费档降级方案的可行性 |
| 4 | webhook 签名头字段名（`X-Hub-Signature-256`、`X-Gitlab-Token`） | 未逐字核实 | 事件接收器实现 |
| 5 | PostgreSQL 实际版本 | 待确认（默认 16+） | DDL 中 `gen_random_uuid()`、`sha256(bytea)` 在 13+ 可用 |
| 6 | pgaudit 可用性与配置 | 未核实 | 数据库层审计 |
| 7 | 研发证据留存 7 年是否适用 | 待确认（法务） | 分区与归档策略 |
| 8 | 需求管理工具 API 与需求 ID 现状 | 待确认 | `requirement` 投影同步方式 |
| 9 | Semgrep、Conftest 等判据工具的许可证口径 | 见 RD-05 §5 | 规则仓选型 |
| 10 | 3.5 节晋级/降级 SQL 中的占位列名 | 示意，需在真实数据上改写 | 统计作业实现 |

## 来源

- [GitLab 文档：External status checks](https://docs.gitlab.com/user/project/merge_requests/status_checks/) —— 官方文档（Ultimate 档；pending 超 2 分钟失败；“状态检查必须成功”设置）
- [GitLab 文档：External Status Checks API](https://docs.gitlab.com/api/status_checks/) —— 官方文档（`status_check_responses` 端点、`sha` 须为 HEAD、webhook 载荷）
- [GitLab 文档：Merge request approval settings](https://docs.gitlab.com/user/project/merge_requests/approvals/settings/) —— 官方文档（Premium 档）
- [GitLab 文档：Merge request approvals API](https://gitlab.com/gitlab-org/gitlab-foss/-/blob/aa506ec706cc70c74c3336305160dde5683e9135/doc/api/merge_request_approvals.md) —— 官方文档（`sha` 参数绑定批准）
- [GitLab 文档：Commits API](https://docs.gitlab.com/api/commits/) —— 官方文档（页内含提交状态端点，本文未逐字核实）
- [GitHub 文档：管理合并队列（Enterprise Server 3.18）](https://docs.github.com/zh/enterprise-server@3.18/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) —— 官方文档（`merge_group` 事件）
- [GitHub 文档：About protected branches（Enterprise Server 3.22）](https://docs.github.com/en/enterprise-server@3.22/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches) —— 官方文档
- [GitHub 文档：Available rules for rulesets](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) —— 官方文档（抓取被截断）
- [GitHub 文档：REST API commit statuses](https://docs.github.com/en/rest/commits/statuses?apiVersion=2022-11-28) —— 官方文档（抓取被截断）
- [GitHub Releases API：open-policy-agent/conftest latest](https://api.github.com/repos/open-policy-agent/conftest/releases/latest) —— 官方 API（v0.71.1，2026-10-06）
- [conftest v0.71.0 发布记录](https://newreleases.io/project/github/open-policy-agent/conftest/release/v0.71.0) —— 第三方索引（含 OPA 1.21.0）
- [PostgreSQL 文档：CREATE TRIGGER](https://www.postgresql.org/docs/current/sql-createtrigger.html) —— 官方文档（当前版 19，2026-11-19 发布）
- [PostgreSQL 文档：RAISE](https://git.postgresql.org/cgit/pgweb-static.git/plain/documentation/pdf/9.5/postgresql-9.5-A4.pdf?id=37e1e136a7856c191ed5bc794062549ef34da233) —— 官方手册（旧版 PDF）
- [JUnit XML schema, version 1（php-testo/testo）](https://github.com/php-testo/testo/blob/aa5911c0fbcf99a0fe2dc27379cd5959bf0d2e79/core/Output/JUnit/schema/README.md) —— 第三方整理（无官方 schema）
- 内部材料：`impl-2027/00-charter.md`；`rd-2027/05-platform-roadmap.md` §2–§4；`rd-2027/02-dev.md` §2
