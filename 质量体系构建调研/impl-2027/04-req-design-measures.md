# IM-04 需求与设计阶段落地措施与工具

> 设计线：IM-04 需求与设计阶段 ｜ 日期：2026-12-28 ｜ 状态：工程设计稿

本文件把 `rd-2027/01-req-design.md`（RD-01）的门禁落到字段、脚本、CI 作业与会议流程上。默认取值沿用章程：Java 21 + Spring Boot、JUnit 5、Maven/Gradle、PostgreSQL、Kafka + Schema Registry、多仓、GitHub Enterprise 或 GitLab（两者都给配置）。所有阈值均为"建议起点，需用基线校准"。代码与配置均为设计示意，需按仓库实际路径与字段 ID 修改。

## 0. 一页摘要

| # | 措施 | 工具 | 实施成本（估计） | 优先级 |
|---|---|---|---|---|
| 1 | 需求工单字段与就绪门禁（G-R1）校验脚本 | Jira REST API v3 / 通用工单 + Webhook + Python 校验服务 | 8 人日 | P0 |
| 2 | AC Gherkin 模板与 lint（5 个钱包示例） | YAML/`.feature` 模板 + `ac_lint.py` | 3 人日 | P0 |
| 3 | 需求质量评分（六维） | 工单字段 + 校验脚本内置计分 + 度量导出 | 1 人日 | P0 |
| 4 | 设计评审检查表自动化（31 项表单 + 15 项资金不变量校验） | YAML 表单 + `design_review_lint.py` | 4 人日 | P0 |
| 5 | API 契约与兼容性检查 | oasdiff、Confluent Schema Registry REST API | 4 人日 | P0 |
| 6 | 架构守护 ArchUnit 规则（10 条） | ArchUnit 1.5.1 + FreezingArchRule | 6 人日 | P1 |
| 7 | 状态机迁移表 + TLA+ 模型检查 | YAML 迁移表 + 生成脚本 + TLC 1.8.0 | 5 人日 | P1 |
| 8 | 需求 ID 贯穿（分支 / PR / 测试标签 / 缺陷） | 分支保护 + PR 模板 + JUnit `@Tag` + `trace_lint.py` | 3 人日 | P0 |
| 9 | 评审运作（需求评审 / 设计评审） | 会议流程 + Markdown 记录模板 + 工单回写 | 2 人日 + 持续 | P0 |

合计约 36 人日（估计），不含 Jira 管理员、Schema Registry 运维的配合时间。模板 8 个：需求工单字段表、AC 模板、评审检查表 YAML、评审记录、PR 模板、状态机迁移表、ADR、设计 Spec 头部。脚本与作业 9 个：`req_gate.py`、`ac_lint.py`、`design_review_lint.py`、oasdiff CI 作业、`sr_compat.sh`、ArchUnit 规则类、`gen_state_machine.py`、`tlc_check.sh`、`trace_lint.py`。

---

## 1. 措施 1：需求工单字段与就绪门禁（G-R1）校验脚本

### 1.1 做什么

在工单系统中定义一组机器可读字段，由校验服务在"草案 → 就绪"转换时判定：缺字段、AC 不可测、账务需求未声明不变量，则不能进入就绪。

### 1.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 确认字段表 v1、需求类型枚举、R0–R6 触发项映射 | 需求负责人 + 质量看护人 | 本节字段表 |
| 2 创建自定义字段；工作流 `Draft → Ready` 转换权限收归"质量看护人"角色 | 工单系统管理员 | 字段与工作流配置 |
| 3 部署 `req-gate` 校验服务（K8s，副本 ≥ 2） | 平台开发 | 服务与规则集 `rules.yaml` |
| 4 注册 webhook：issue 创建/更新，JQL 限定需求项目与类型 | 管理员 | webhook 配置 |
| 5 每 15 分钟定时扫描兜底 | 平台开发 | cron 作业 |
| 6 用 3 条试点需求做反证演练 | 质量看护人 | 演练记录 |

### 1.3 工具与配置

**工具核实**

| 能力 | 核实结果 | 来源 |
|---|---|---|
| Jira REST v3：`POST /rest/api/3/issue/{key}/transitions` 执行转换，`expand=transitions.fields` 返回转换必填字段 | 已核实 | [Jira REST v3](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)、[Server 版参考](https://docs.atlassian.com/software/jira/docs/api/REST/8.20.26/#16) |
| Jira Cloud 搜索：`/rest/api/3/search` 自 2025-05-01 返回 410，改用 `/rest/api/3/search/jql`，`nextPageToken` 分页，须显式指定 `fields` | 经第三方 PR 转述核实，Atlassian 原始 changelog 未打开 | [serenity-core PR #3756](https://github.com/serenity-bdd/serenity-core/pull/3756) |
| Jira Webhook 可按 JQL 过滤 issue 事件并 POST JSON | 已核实（DC 文档；Cloud 同能力） | [Jira Webhooks](https://developer.atlassian.com/server/jira/platform/webhooks/) |
| Webhook 载荷字段名 `webhookEvent`、`issue.key`、`changelog` | 仅第三方来源，**官方字段名未核实** | [hookdeck 整理](https://hookdeck.com/webhooks/platforms/guide-to-jira-webhooks-features-and-best-practices.md) |
| Jira Cloud 工作流校验器能否调用外部服务 | 原生不能，需 ScriptRunner 类插件或 Automation；**插件能力未核实** | — |

**通用字段表**

| 字段 ID | 名称 | 类型 | 必填 | 校验 |
|---|---|---|---|---|
| `req_id` | 需求 ID | 文本，唯一 | 全部 | 正则 `^REQ-[A-Z0-9]{2,6}-\d{4}-\d{3,}$` |
| `req_type` | 需求类型 | 单选 | 全部 | 11 类枚举（见下） |
| `source` | 需求来源 | URL/文本 | 全部 | 非空；只允许引用 |
| `problem` | 问题陈述 | 多行文本 | 全部 | 非空，≤ 300 字 |
| `affected` | 受影响客户/局点 | 多选 | 全部 | ≥ 1 项 |
| `risk_level` | 风险级别 | 单选 | 全部 | R0–R6 |
| `risk_triggers` | 风险触发项 | 多选 | 全部 | 脚本重算最高级别 |
| `extra_tags` | 附加标签 | 多选 | 全部 | db-change / config-change / ai-feature |
| `invariants` | 保护的不变量 | 多选 | 账务类 | I-01～I-18 或"无资金影响" |
| `data_impact` | 数据影响 | 结构化 | 全部 | pii / cross_border / site_config 三项 |
| `reversibility` | 可逆性 | 多行文本 | R2+ | 非空 |
| `acs` | AC 列表 | 多行文本（YAML 块） | 全部 | 交 `ac_lint.py` |
| `quality_score` | 质量评分 | 六个子字段 0–2 | 全部 | 第 3 节 |
| `approvals` | 批准记录 | 结构化列表 | 基线前 | G-R2 |
| `req_version` | 需求版本号 | 数字，只增 | 全部 | 字段变更 +1 |

**Jira 字段定义（示意；字段 ID 以创建后实际分配为准）**

```json
[
  { "id": "customfield_10101", "name": "需求 ID", "type": "textfield" },
  { "id": "customfield_10102", "name": "风险级别", "type": "select",
    "options": ["R0", "R1", "R2", "R3", "R4", "R5", "R6"] },
  { "id": "customfield_10103", "name": "保护的不变量", "type": "multiselect",
    "options": ["I-01", "I-02", "I-03", "I-04", "I-05", "I-06", "I-07", "I-08", "I-09",
                "I-10", "I-11", "I-12", "I-13", "I-14", "I-15", "I-16", "I-17", "I-18", "无资金影响"] },
  { "id": "customfield_10104", "name": "需求类型", "type": "select",
    "options": ["转账支付", "代理存取现", "冲正退款", "调账运营工具", "汇率多币种", "限额KYC",
                "互操作", "清算结算", "升级迁移", "通知报表", "非资金"] }
]
```

**校验服务核心逻辑 `req_gate.py`（示意，Python 3.11+）**

```python
import os, re, subprocess, sys
import httpx, yaml

JIRA = os.environ["JIRA_BASE"]
AUTH = (os.environ["JIRA_USER"], os.environ["JIRA_API_TOKEN"])  # Cloud：邮箱 + API token
F = {"req_id": "customfield_10101", "risk_level": "customfield_10102",
     "invariants": "customfield_10103", "req_type": "customfield_10104"}

TYPE_INV = {  # 需求类型 → 必须声明的不变量（RD-01 §2.4）
    "转账支付": ["I-01", "I-02", "I-06", "I-07", "I-08", "I-09", "I-16"],
    "代理存取现": ["I-05", "I-13", "I-16"],
    "冲正退款": ["I-08", "I-10"],
    "调账运营工具": ["I-03", "I-15", "I-16"],
    "汇率多币种": ["I-11"],
    "限额KYC": ["I-12", "I-13"],
    "互操作": ["I-14"],
    "清算结算": ["I-01", "I-04", "I-15"],
    "升级迁移": ["I-17", "I-18"],
}
MUST = {"I-01", "I-06", "I-07", "I-18"}  # 出现即至少 R3
REQ_RE = re.compile(r"^REQ-[A-Z0-9]{2,6}-\d{4}-\d{3,}$")

async def get_issue(key: str) -> dict:
    async with httpx.AsyncClient(auth=AUTH, timeout=10) as c:
        r = await c.get(f"{JIRA}/rest/api/3/issue/{key}",
                        params={"fields": ",".join(F.values())})
        r.raise_for_status()
        return r.json()["fields"]

async def search(jql: str) -> list[str]:  # Cloud 新端点，nextPageToken 分页
    keys, token = [], None
    async with httpx.AsyncClient(auth=AUTH, timeout=10) as c:
        while True:
            body = {"jql": jql, "fields": ["key"], "maxResults": 100}
            if token: body["nextPageToken"] = token
            r = await c.post(f"{JIRA}/rest/api/3/search/jql", json=body)
            r.raise_for_status(); d = r.json()
            keys += [i["key"] for i in d.get("issues", [])]
            token = d.get("nextPageToken")
            if not token: return keys

def verdict(f: dict, ac_yaml_path: str) -> tuple[str, list[str]]:
    fails = []
    rid = f[F["req_id"]]
    if not REQ_RE.match(rid or ""): fails.append("R-01 需求 ID 格式错误")
    inv = {o["value"] for o in f.get(F["invariants"]] or []}
    rtype = (f.get(F["req_type"]) or {}).get("value")
    if rtype in TYPE_INV and not set(TYPE_INV[rtype]) <= inv:
        fails.append(f"R-04 缺不变量: {sorted(set(TYPE_INV[rtype]) - inv)}")
    if inv & MUST and f[F["risk_level"]]["value"] not in ("R3","R4","R5","R6"):
        fails.append("R-05 声明必选不变量但级别低于 R3")
    lint = subprocess.run([sys.executable, "ac_lint.py", ac_yaml_path],
                          capture_output=True, text=True)
    if lint.returncode != 0: fails.append("R-08 AC lint 未通过: " + lint.stdout.strip())
    return ("PASS", []) if not fails else ("FAIL", fails)
```

**运行方式**：webhook `jira:issue_updated` → `POST /webhook/jira`（Bearer token + 来源 IP 白名单）→ 回读字段 → 判定 → 写评论；PASS 时由脚本以"质量看护人"身份调用 transitions API 转到 Ready。每 15 分钟 `search("project = REQ AND status = Draft")` 兜底重跑。

### 1.4 数据或接口

```sql
-- 示意：判定记录表（审计 + 度量：DoR 首次通过率）
CREATE TABLE req_gate_verdict (
    id           BIGSERIAL PRIMARY KEY,
    issue_key    VARCHAR(32) NOT NULL,
    req_id       VARCHAR(40) NOT NULL,
    req_version  INTEGER     NOT NULL,
    verdict      VARCHAR(8)  NOT NULL CHECK (verdict IN ('PASS','FAIL','WARN')),
    rules_version VARCHAR(16) NOT NULL,
    failures     JSONB       NOT NULL DEFAULT '[]',
    checked_at   TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (issue_key, req_version, rules_version)
);
```

接口：`POST /webhook/jira`（入：webhook JSON；出：204）；`GET /verdict/{key}`（出：`{verdict, failures[], req_version}`）；`POST /recheck`（入：`{jql}`；出：`{checked, failed}`）。

### 1.5 判据与阈值（建议起点，需用基线校准）

| 规则 | 判据 | 级别 |
|---|---|---|
| R-01 | `req_id` 匹配正则且唯一 | 阻断 |
| R-02 | `source`、`problem` 非空，`problem` ≤ 300 字 | 阻断 |
| R-03 | `risk_level` 不低于脚本按 `risk_triggers` 重算的级别 | 阻断 |
| R-04 | 账务类 `invariants` 含类型默认映射全部项；非资金类显式"无资金影响" | 阻断 |
| R-05 | 声明 I-01/I-06/I-07/I-18 任一 ⇒ ≥ R3 | 阻断 |
| R-06 | `extra_tags` 含 db-change ⇒ ≥ R4 | 阻断 |
| R-07 | R2+ 的 `reversibility` 非空 | 阻断 |
| R-08 | AC 通过 lint 且 ≥ 1 条异常场景 AC | 阻断 |
| R-09 | 评分总分 ≥ 8；R2+ 无 0 分项 | 阻断 |
| R-10 | `data_impact` 三项均填 | 阻断 |
| R-11 | `problem` 含"尽快/尽量/一般/等" | 提示（误报率 ≤ 20% 后转阻断） |

### 1.6 证据

判定记录存 `req_gate_verdict`（保留 2 年）；工单评论 `DoR v1.x 判定：PASS/FAIL + 规则列表`；规则集在代码仓 `quality-gates/req-gate/rules.yaml`，Git 标签 `req-gate-v1.x`；反证记录在 `quality-gates/req-gate/evidence/<日期>-negative-test.md`。

### 1.7 失败处理

| 情形 | 降级 |
|---|---|
| 门禁误拦 | 规则级别热配置（阻断/提示），质量看护人 1 小时内调级并留痕；R0/R1 可"豁免单项"留痕 |
| Jira API 不可用 | 返回 WARN 不阻断，挂 `DoR-待复核` 标签，恢复后定时重跑 |
| webhook 丢失 | 15 分钟定时全量扫描 |
| Cloud 无插件 | 转换权限收归脚本账号（方案 c，零插件） |
| 非 Jira 系统 | 复用脚本，改 `F` 映射与 `get_issue` 适配层 |
| 服务故障 | 回退到评审会前人工按检查清单执行 |

### 1.8 实施成本

8 人日（估计）：字段与工作流 2、脚本与测试 4、联调与反证 2。依赖：管理员配合；K8s 命名空间；是否已购 ScriptRunner（待确认）。

### 1.9 验证方式

正向：试点域新需求 100% 有判定评论。反证：提交 (a) 转账需求缺 `invariants`、(b) AC 写"正确处理"、(c) `risk_level=R1` 却声明 I-06，三者必须被阻断且评论含规则编号。度量：人工复核后判定错误比例 ≤ 5%（建议起点）。

---

## 2. 措施 2：AC Gherkin 模板与钱包示例

### 2.1 做什么

AC 以"给定/当/则"写成结构化 YAML（或等价 `.feature`），`ac_lint.py` 保证可观测、含禁止结果、指定验证层级、引用不变量，并与测试用例共用同一份列表。

### 2.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 发布 YAML 模板与 `.feature` 模板 | 质量看护人 | 模板文件 |
| 2 实现 `ac_lint.py` 并接入 `req_gate.py` | 平台开发 | 脚本 |
| 3 试点域 3 条需求各写 ≥ 3 条 AC（含 1 条异常场景） | 需求负责人 | `acs.yaml` |
| 4 确认 `verify` 层级与 JUnit `@Tag` 映射 | 测试负责人 | 映射表 |
| 5 反证："正确处理"类 AC 被拒 | 质量看护人 | 演练记录 |

### 2.3 工具与配置

**YAML 模板与五个钱包示例（示意；含幂等、状态未知、冲正）**

```yaml
# 文件：contracts/req/REQ-P2P-2027-014/acs.yaml
- ac_id: AC-REQ-P2P-2027-014-01          # 幂等
  rule: 同一幂等键的转账请求至多产生一次资金变动
  invariants: [I-06, I-08]
  given: 交易 T-123 处于 PROCESSING，分录表已有 1 条扣款分录
  when: 客户端以同一幂等键重放请求 10 次，其中 5 路并发
  then: 系统 SHALL 全局只存在 1 笔资金变动，每次响应返回同一交易 ID 与同一终态
  and: 系统 SHALL NOT 产生第二组分录，SHALL NOT 返回"失败"诱导换新键重试
  verify: PT
- ac_id: AC-REQ-P2P-2027-014-02          # 状态未知
  rule: 外部调用未得到确定响应时进入显式 UNKNOWN 并先查再定
  invariants: [I-09, I-06]
  given: 交易 T-200 处于 PROCESSING，跨行通道响应超过 3 秒未返回
  when: 通道网关报超时
  then: 系统 SHALL 在 1 秒内将状态变为 UNKNOWN 并记录事件 TRANSFER_STATUS_UNKNOWN
  and: 系统 SHALL NOT 自动重发写操作，SHALL NOT 将交易写成失败或成功
  verify: CT
- ac_id: AC-REQ-P2P-2027-014-03          # 冲正上限
  rule: 部分冲正累计不得超过原交易金额
  invariants: [I-08, I-10]
  given: 交易 T-300 已成功，金额 10000 分，已部分冲正 6000 分
  when: 运营发起第 2 笔冲正，金额 5000 分
  then: 系统 SHALL 拒绝并返回错误码 REV_EXCEEDS_ORIGINAL
  and: 系统 SHALL NOT 新增冲正分录，SHALL NOT 改变原交易状态
  verify: PT
- ac_id: AC-REQ-P2P-2027-014-04          # 终态不可变
  rule: 终态后收到任何事件只返回既有结果
  invariants: [I-07, I-08]
  given: 交易 T-500 是一笔成功转账，已生成回单
  when: 系统重放"处理完成"Kafka 消息 3 次
  then: 系统 SHALL 对每次重放返回既有终态
  and: 系统 SHALL NOT 改变交易状态，SHALL NOT 新增分录
  verify: PT
- ac_id: AC-REQ-P2P-2027-014-05          # 对账（异常路径：部分失败）
  rule: 超时进入差错队列的交易由对账补单或冲正闭环
  invariants: [I-09, I-14]
  given: 交易 T-200 处于 UNKNOWN 且查询 3 次仍无结果
  when: 查询次数达到上限
  then: 系统 SHALL 将交易放入差错队列，并在 T+1 对账差异中体现
  and: 系统 SHALL NOT 自动标记为成功
  verify: RE
```

**Gherkin 等价形式（示意；语法见 [Cucumber Gherkin Reference](https://cucumber.io/docs/gherkin/reference/)）**

```gherkin
# language: zh-CN
功能: 转账接口重复提交防护
  @REQ-P2P-2027-014 @I-06 @I-08 @verify:PT
  场景: 同一幂等键重放只产生一次资金变动
    假如交易 T-123 已处于处理中，分录表已有 1 条扣款分录
    当客户端以同一幂等键重放请求 10 次，其中 5 路并发
    那么系统应当只存在 1 笔资金变动
    并且系统应当返回同一交易 ID 与同一终态
    但是系统不得产生第二组分录
```

### 2.4 数据或接口

`acs.yaml` 字段：`ac_id, rule, invariants[], given, when, then, and, verify`。消费者：`req_gate.py`、`trace_lint.py`（用例标签）、RTM 生成。`errcodes.yaml`（`code, http_status, retryable, meaning`）供 lint 校验错误码。

**lint 核心逻辑 `ac_lint.py`（示意）**

```python
import re, sys, yaml
AC_ID = re.compile(r"^AC-REQ-[A-Z0-9]{2,6}-\d{4}-\d{3,}-\d{2}$")
VAGUE = re.compile(r"正确|合理|及时|尽快|尽量|一般|等")
EXCEPTION = re.compile(r"重放|重复|超时|乱序|部分失败|回滚")
CODE = re.compile(r"\b[A-Z][A-Z0-9_]{3,}\b")
def lint(path: str, errcodes: set[str]) -> list[str]:
    errs, acs = [], yaml.safe_load(open(path, encoding="utf-8"))
    if not any(EXCEPTION.search(a["when"]) for a in acs):
        errs.append("AC-02 缺异常场景 AC")
    for a in acs:
        if not AC_ID.match(a["ac_id"]): errs.append(f"{a['ac_id']}: AC-01 格式错误")
        if VAGUE.search(a["then"]): errs.append(f"{a['ac_id']}: AC-03 结果不可观测")
        if a["invariants"] != ["无资金影响"] and "SHALL NOT" not in a.get("and", ""):
            errs.append(f"{a['ac_id']}: AC-04 资金 AC 缺禁止结果")
        if a["verify"] not in {"UT", "PT", "CT", "RE", "HC"}:
            errs.append(f"{a['ac_id']}: AC-05 验证层级非法")
        for c in set(CODE.findall(a["then"] + a.get("and", ""))):
            if c not in errcodes and not c.startswith(("SHALL", "NOT")):
                errs.append(f"{a['ac_id']}: AC-06 错误码 {c} 未登记")
    return errs
```

### 2.5 判据与阈值（建议起点，需用基线校准）

| 规则 | 判据 | 级别 |
|---|---|---|
| AC-01 | `ac_id` 匹配 `^AC-REQ-[A-Z0-9]{2,6}-\d{4}-\d{3,}-\d{2}$` | 阻断 |
| AC-02 | ≥ 1 条 `when` 含重复/超时/乱序/部分失败/回滚 | 阻断 |
| AC-03 | `then` 不得含"正确/合理/及时/尽快/尽量/一般/等" | 阻断 |
| AC-04 | 资金类 AC 的 `and` 含 `SHALL NOT` | 阻断 |
| AC-05 | `verify` ∈ {UT, PT, CT, RE, HC}；HC 占比 ≤ 20% | 阻断 / 提示 |
| AC-06 | `then/and` 中错误码须在 `errcodes.yaml` 登记 | 阻断 |
| AC-07 | `invariants` ⊂ I-01～I-18 或 `[无资金影响]` | 阻断 |

### 2.6 证据

`acs.yaml` 随需求提交到代码仓；lint 报告作为 G-R1 评论附件；RTM 由字段生成存 `quality-gates/rtm/<季度>.csv`。

### 2.7 失败处理

lint 规则误报时降为提示级；`.feature` 与 YAML 二选一，推荐 YAML（便于生成 RTM）。测试框架不支持 Gherkin 时只消费 YAML。

### 2.8 实施成本

3 人日（估计）。依赖：第 1 节校验服务；错误码表 v1。

### 2.9 验证方式

反证：提交 `then: 系统正确处理`、资金 AC 无 `SHALL NOT`、`verify: 手工` 三条，均须被拒。度量：AC 可测率 100%（门禁保证），AC 首次通过率按季度观察。

---

## 3. 措施 3：需求质量评分

### 3.1 做什么

六维各 0–2 分共 12 分，AI 给草案分、需求负责人确认录入，校验脚本把分数作为 G-R1 判据并导出为度量。

### 3.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 工单增加六个数值字段与 `scored_by`、`scored_at` | 管理员 | 字段 |
| 2 需求负责人写完草案后自评；AI 检查附件给出建议分 | 需求负责人 | 评分记录 |
| 3 校验脚本计算总分与 0 分项并写入判定 | 平台开发 | 规则 R-09 |
| 4 每周导出评分分布 | 质量看护人 | 度量报表 |

### 3.3 工具与配置（评分表）

| 维度 | 0 分 | 1 分 | 2 分 |
|---|---|---|---|
| 价值与必要性 | 只说"要做什么" | 说了问题与受益方 | 问题、受益方、不做的后果齐全 |
| 无歧义 | 含模糊词且无量化 | 部分数量词有数值 | 每个数量词有数值或引用规则 |
| 完整性 | 只有正常路径 | 含部分异常路径 | 含五类异常路径与各路径系统结果 |
| 可测性 | AC 无可观测结果 | 多数 AC 可判定 | 每条 AC 可判定并指定验证层级 |
| 一致性 | 未对照现有规则 | 对照了不变量 | 已对照不变量、规则库、在途需求 |
| 可追溯与定级 | 无 ID 或无风险级别 | 有 ID 缺风险级别或反之 | ID、不变量、风险级别、依赖齐全 |

### 3.4 数据或接口

工单字段 `q_value, q_ambiguity, q_completeness, q_testability, q_consistency, q_trace`（0–2），`score_total`（脚本计算，只读），`scored_by`、`scored_at`。导出视图：`SELECT req_id, req_type, risk_level, score_total, <六维> FROM jira_sync.requirement_scores`。

### 3.5 判据与阈值（建议起点，需用基线校准）

总分 ≥ 8 方可就绪；R2 及以上无 0 分项；`scored_by` 必须是具名账号，AI 建议分不计入。

### 3.6 证据

工单评分字段历史（Jira 变更记录）；`req_gate_verdict.failures` 中的 R-09 记录；季度评分分布报表。

### 3.7 失败处理

分数有争议时由质量看护人仲裁并记录；AI 建议分与自评差 ≥ 3 分时触发人工复核（提示级）。

### 3.8 实施成本

1 人日（估计）。依赖：第 1 节字段与脚本。

### 3.9 验证方式

反证：总分 7 分的需求提交就绪，必须被 R-09 阻断。度量：首次通过率、评分分布、评审周期配对呈现。

---

## 4. 措施 4：设计评审检查表自动化

### 4.1 做什么

RD-01 §3.2 的 31 项检查表转为 YAML 表单，脚本校验"无空项、每项有证据位置、A 节 15 项资金不变量无'否'"，归档到固定路径。

### 4.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 把 31 项录入 `checklist.yaml`，按风险级别标记适用范围（R2+ 全表、R1 仅 B/D/E、R0 免） | 质量看护人 | 模板 |
| 2 设计作者随设计草案填写并提交 PR | 设计作者 | `designs/<REQ-ID>/review.yaml` |
| 3 CI 运行 `design_review_lint.py` | 平台开发 | CI 作业 |
| 4 评审会逐项核对"否"与"不适用" | 评审主持人 | 评审记录 |

### 4.3 工具与配置

**表单模板（示意，节选 A1、A5、B4、D1、E2）**

```yaml
# 文件：designs/REQ-P2P-2027-014/review.yaml
req_id: REQ-P2P-2027-014
risk_level: R3
design_version: 3
review_round: 1
items:
  - id: A1
    section: A
    invariant: [I-01, I-18]
    answer: yes            # yes / no / na
    evidence: designs/REQ-P2P-2027-014/ledger.md#s3
    note: 新增在途账户 IN_TRANSIT，已纳入 Σ在途对账
  - id: A5
    section: A
    invariant: [I-06]
    answer: yes
    evidence: contracts/openapi/transfer.yaml#Idempotency-Key
    note: 幂等键由客户端生成，作用域用户+操作类型，保留 30 天，同键不同参数返回 IDEMPOTENCY_CONFLICT
  - id: B4
    section: B
    invariant: []
    answer: yes
    evidence: designs/REQ-P2P-2027-014/state-machine.yaml#timeout
  - id: D1
    section: D
    invariant: []
    answer: yes
    evidence: designs/REQ-P2P-2027-014/nfr.yaml
  - id: E2
    section: E
    invariant: []
    answer: na
    evidence: ""
    note: 本需求无消息 Schema 变更
signatures:
  - {role: 设计作者, by: 张三, at: 2027-02-10, version: 3}
  - {role: 评审主持人, by: 李四, at: 2027-02-11, version: 3}
  - {role: 账务负责人, by: 王五, at: 2027-02-11, version: 3}
```

**校验规则 `design_review_lint.py`（示意）**

```python
MANDATORY_A = {f"A{i}" for i in range(1, 16)}
def lint(doc: dict) -> list[str]:
    errs = []
    ids = {it["id"]: it for it in doc["items"]}
    if doc["risk_level"] >= "R2":                 # 字符串比较：R2..R6
        required = MANDATORY_A | {"B1","B2","B3","B4","C1","C2","C3",
                                  "D1","D2","E1","E2","E3","F1","G1","G2"}
    else:
        required = {"B1","B2","B3","B4","D1","D2","E1","E2","E3"}
    for i in sorted(required - set(ids)): errs.append(f"缺少检查项 {i}")
    for i, it in ids.items():
        if it.get("answer") not in ("yes", "no", "na"):
            errs.append(f"{i} 未作答")
        if it.get("answer") in ("yes", "no") and not it.get("evidence"):
            errs.append(f"{i} 缺证据位置")
        if i in MANDATORY_A and it.get("answer") == "no" and not it.get("adr"):
            errs.append(f"{i} 资金不变量为'否'，须附 ADR 编号")
    roles = {s["role"] for s in doc.get("signatures", [])}
    if doc["risk_level"] in ("R3", "R4") and "账务负责人" not in roles:
        errs.append("R3/R4 缺账务负责人签字")
    return errs
```

### 4.4 数据或接口

`review.yaml` 字段：`req_id, risk_level, design_version, review_round, items[{id, section, invariant[], answer, evidence, note, adr}], signatures[]`。输出：lint 报告 JSON `{errors[], item_count, answered}`，回写工单评论。

### 4.5 判据与阈值（建议起点，需用基线校准）

适用项 100% 作答；`yes/no` 项 100% 有证据位置；A 节 15 项无"否"（有 ADR 例外除外）；评审轮次 ≤ 3，超过转人工决策会；R3+ 账务负责人签字齐全。

### 4.6 证据

归档路径 `designs/<REQ-ID>/review.yaml`，命名 `review.yaml`（当前）与 `archive/review-round-<n>-<yyyyMMdd>.yaml`（历史）；评审记录 `designs/<REQ-ID>/review-record-<n>.md`；设计基线为 Git 标签 `design/<REQ-ID>/v<n>`。

### 4.7 失败处理

工具不可用时由主持人在会前本地运行脚本；R0 免检；"不适用"须在评审会口头确认并记录。

### 4.8 实施成本

4 人日（估计）。依赖：ADR 模板；第 8 节需求 ID 规则。

### 4.9 验证方式

反证：提交缺 A9 作答、A3 答"否"无 ADR、R3 无账务签字的三份表单，CI 必须失败并指出项号。

---

## 5. 措施 5：API 契约与兼容性检查

### 5.1 做什么

接口以 OpenAPI 为源提交到 `contracts/openapi/`，CI 用 oasdiff 与基线做破坏性变更检测；消息 Schema 在 Schema Registry 按 BACKWARD 兼容模式校验。

### 5.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 制定 OpenAPI 文件规范（见 5.3） | 架构师 | 规范文档 |
| 2 CI 增加 oasdiff 作业，基线取目标分支 | 平台开发 | 工作流 |
| 3 Schema Registry 全局兼容模式设为 BACKWARD，资金主题设 BACKWARD_TRANSITIVE | 中间件运维 | 注册中心配置 |
| 4 CI 增加注册前兼容性预检 | 平台开发 | `sr_compat.sh` |
| 5 反证演练：故意删除必填字段、改类型 | 质量看护人 | 演练记录 |

### 5.3 工具与配置

**工具核实**

| 能力 | 核实结果 | 来源 |
|---|---|---|
| oasdiff `breaking` 命令，`--fail-on ERR` 在破坏性变更时退出码 1；`ERR/WARN/INFO` 三级；另有 `MISSING-VERSION-BUMP` | 已核实 | [oasdiff BREAKING-CHANGES](https://github.com/oasdiff/oasdiff/blob/5d8d294e15687c3652bd79215646c1f408ac34f4/docs/BREAKING-CHANGES.md)、[VERSIONING](https://github.com/oasdiff/oasdiff/blob/5d8d294e15687c3652bd79215646c1f408ac34f4/docs/VERSIONING.md) |
| oasdiff 最新版本 | 1.40.0（Homebrew 合入记录，2026-11-25） | [homebrew-core PR](https://github.com/Homebrew/homebrew-core/pull/327830) |
| 官方 GitHub Action `oasdiff/oasdiff-action/breaking` | 已核实存在 | [oasdiff-action](https://github.com/oasdiff/oasdiff-action) |
| Schema Registry 兼容性检查 `POST /compatibility/subjects/{subject}/versions/{version}`，返回 `{is_compatible}`，`?verbose=true` 给原因；默认模式 BACKWARD | 已核实 | [Schema Registry API 示例](https://docs.confluent.io/platform/7.9/schema-registry/develop/using.html)、[兼容性类型](https://docs.confluent.io/cloud/current/sr/fundamentals/schema-evolution.html) |
| 许可证 | oasdiff、ArchUnit、TLA+ 为开源；具体许可证文本**本次未核实** | — |

**OpenAPI 文件规范**：`contracts/openapi/<service>.yaml`，`info.version` 语义化版本；每个写操作必须有 `Idempotency-Key` 头参数且标 `required: true`；每个响应码必须出现在 `errcodes.yaml`；`operationId` 唯一；金额用字符串 + 整数最小单位 + `x-currency`，禁止 `number`。

**GitHub Actions（示意）**

```yaml
name: oasdiff
on: { pull_request: { branches: [main] } }
jobs:
  breaking:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: git fetch --depth=1 origin ${{ github.base_ref }}
      - run: git show origin/${{ github.base_ref }}:contracts/openapi/transfer.yaml > /tmp/base.yaml
      - name: oasdiff breaking
        run: |
          docker run --rm -v /tmp/base.yaml:/base.yaml \
            -v $PWD/contracts:/spec ghcr.io/oasdiff/oasdiff:latest \
            breaking /base.yaml /spec/openapi/transfer.yaml --fail-on ERR --format text
```

**GitLab CI（示意）**

```yaml
oasdiff:
  stage: test
  image: ghcr.io/oasdiff/oasdiff:latest
  script:
    - git fetch origin $CI_MERGE_REQUEST_TARGET_BRANCH_NAME
    - git show origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME:contracts/openapi/transfer.yaml > /tmp/base.yaml
    - oasdiff breaking /tmp/base.yaml contracts/openapi/transfer.yaml --fail-on ERR
  rules: [{ if: '$CI_PIPELINE_SOURCE == "merge_request_event"' }]
```

**Schema Registry 兼容性预检 `sr_compat.sh`（示意）**

```bash
#!/usr/bin/env bash
# 在注册前检查新 Schema 是否与 subject 最新版本兼容
set -euo pipefail
SR_URL=${SR_URL:?} ; SUBJECT=$1 ; FILE=$2
PAYLOAD=$(jq -n --arg s "$(cat "$FILE")" '{schema: $s, schemaType: "AVRO"}')
RESP=$(curl -sS -X POST -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  -d "$PAYLOAD" "$SR_URL/compatibility/subjects/$SUBJECT/versions/latest?verbose=true")
echo "$RESP"
jq -e '.is_compatible == true' <<<"$RESP" >/dev/null || { echo "Schema 不兼容: $SUBJECT"; exit 1; }
# 设置主题级兼容模式（一次性）
curl -sS -X PUT -H "Content-Type: application/vnd.schemaregistry.v1+json" \
  -d '{"compatibility": "BACKWARD_TRANSITIVE"}' "$SR_URL/config/$SUBJECT"
```

**向后兼容判据**：Avro 新字段必须可选或有默认值；不改名、不改类型；删字段分两步（先去掉写入、待旧版本消费者下线后再删）；`FULL` 模式用于资金主题。

**GitHub 与 GitLab 差异**

| 项 | GitHub Enterprise | GitLab |
|---|---|---|
| 基线取法 | `git show origin/${{ github.base_ref }}:<path>` | `git show origin/$CI_MERGE_REQUEST_TARGET_BRANCH_NAME:<path>` |
| 阻断合并 | 分支保护规则要求 `oasdiff` 检查通过 | `rules: when: never` 之外的失败作业阻止合并（"Pipelines must succeed"） |
| 行内标注 | oasdiff-action 以 `::error::` 标注在 Files changed | 作业日志 + Code Quality 报告（需转换，未核实） |
| 官方 Action | `oasdiff/oasdiff-action/breaking@v0` | 无官方，直接用镜像 |

### 5.4 数据或接口

oasdiff 输出 JSON：`[{level: ERR|WARN|INFO, section, action, path, sourceSpec}]`，作为 G-D2 报告归档。Schema Registry 返回 `{is_compatible, errors[]}`。

### 5.5 判据与阈值（建议起点，需用基线校准）

ERR 级变更 = 0 除非附带 ADR 与扩展-收缩计划；Schema `is_compatible=true` 100%；WARN 级变更需人工确认并评论。

### 5.6 证据

CI 作业日志；`quality-gates/g-d2/<REQ-ID>-<commit>.json`；破坏性变更放行 ADR `ADR-NNN`。

### 5.7 失败处理

镜像拉取失败时使用本地安装的 oasdiff 二进制；Schema Registry 不可达时阻断合并（资金主题不允许跳过），非资金主题允许 `when: manual` 人工确认。

### 5.8 实施成本

4 人日（估计）。依赖：oasdiff 镜像可拉取；Schema Registry 管理权限。

### 5.9 验证方式

反证：PR 中删除必填字段、把 `string` 改 `integer`，CI 必须失败；Avro 新增无默认值字段，预检必须返回不兼容。度量：破坏性变更逃逸 = 0。

---

## 6. 措施 6：架构守护（ArchUnit）

### 6.1 做什么

用 ArchUnit 把 RD-01 §3.9 的分层、资金核心边界、禁止裸更新、托管隔离、超时重试等规则写成 JUnit 测试，先影子运行再阻断。

### 6.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 确认包结构与模块名 | 架构师 | 包命名约定 |
| 2 引入 ArchUnit 依赖与规则类 | 平台开发 | `ArchitectureRulesTest.java` |
| 3 用 `FreezingArchRule` 冻结存量违规，影子运行一个季度 | 平台开发 | `archunit_store/` |
| 4 误报率 ≤ 5% 后在 CI 设为阻断 | 质量看护人 | CI 配置 |
| 5 规则文件修改按 R2 变更处理 | 质量看护人 | 流程说明 |

### 6.3 工具与配置

**工具核实**：ArchUnit 当前版本 1.5.1，Maven 坐标 `com.tngtech.archunit:archunit-junit5:1.5.1`（JUnit 5）或 `archunit-junit6`，提供 `@AnalyzeClasses`、`@ArchTest`、`layeredArchitecture()`、`FreezingArchRule.freeze(...)`，违规存储默认为文本文件可入 Git（[ArchUnit User Guide 1.5.1](https://www.archunit.org/userguide/html/000_Index.html)）。

**Maven（示意）**

```xml
<dependency>
  <groupId>com.tngtech.archunit</groupId>
  <artifactId>archunit-junit5</artifactId>
  <version>1.5.1</version>
  <scope>test</scope>
</dependency>
```

**Gradle（示意）**：`testImplementation 'com.tngtech.archunit:archunit-junit5:1.5.1'`

**CI 片段（示意）**：Maven `mvn -B test -Dtest=WalletArchitectureRulesTest -DfailIfNoTests=false`；Gradle `./gradlew test --tests '*WalletArchitectureRulesTest'`。影子期作业 `continue-on-error: true`（GitHub）或 `allow_failure: exit_codes: 1`（GitLab），转阻断时去掉。

**规则示例（示意，10 条）**

```java
@AnalyzeClasses(packages = "com.wallet", importOptions = ImportOption.DoNotIncludeTests.class)
class WalletArchitectureRulesTest {

    @ArchTest static final ArchRule layered = layeredArchitecture().consideringAllDependencies()
        .layer("Api").definedBy("..api..")
        .layer("Application").definedBy("..application..")
        .layer("Domain").definedBy("..domain..")
        .layer("Infrastructure").definedBy("..infrastructure..")
        .whereLayer("Api").mayNotBeAccessedByAnyLayer()
        .whereLayer("Application").mayOnlyBeAccessedByLayers("Api")
        .whereLayer("Domain").mayOnlyBeAccessedByLayers("Application", "Infrastructure")
        .whereLayer("Infrastructure").mayOnlyBeAccessedByLayers("Domain");           // 1 分层只向下

    @ArchTest static final ArchRule ledger_not_channel =
        noClasses().that().resideInAPackage("..ledger..")
            .should().dependOnClassesThat().resideInAnyPackage("..channel..", "..ussd..", "..portal.."); // 2 账务不依赖渠道

    @ArchTest static final ArchRule balance_only_in_ledger =
        classes().that().haveSimpleNameEndingWith("Balance")
            .should().resideInAPackage("..ledger..");                                 // 3 余额只能在账务模块

    @ArchTest static final ArchRule write_api_idempotent =
        methods().that().areAnnotatedWith("org.springframework.web.bind.annotation.PostMapping")
            .or().areAnnotatedWith("org.springframework.web.bind.annotation.PutMapping")
            .should().beAnnotatedWith(com.wallet.common.annotation.Idempotent.class); // 4 写接口声明幂等注解

    @ArchTest static final ArchRule core_not_depend_on_peripheral =
        noClasses().that().resideInAPackage("..core..")
            .should().dependOnClassesThat().resideInAnyPackage("..notification..", "..report..", "..merchant.."); // 5 资金核心边界

    @ArchTest static final ArchRule no_direct_balance_update =
        noMethods().that().haveName("updateBalance")
            .should().beDeclaredInClassesThat().resideOutsideOfPackage("..ledger.service.."); // 6 禁止裸更新

    @ArchTest static final ArchRule custody_isolated =
        noClasses().that().resideInAPackage("..operations..")
            .should().dependOnClassesThat().resideInAPackage("..custody..");         // 7 托管隔离

    @ArchTest static final ArchRule no_retry_after_timeout =
        noMethods().that().areDeclaredInClassesThat().resideInAPackage("..application..")
            .should().callMethod("com.wallet.common.util.RetryUtil", "retryWrite", "java.util.function.Supplier"); // 8 超时后直接重试写操作

    @ArchTest static final ArchRule state_change_via_machine =
        noMethods().that().haveName("setStatus")
            .should().beDeclaredInClassesThat().haveSimpleNameEndingWith("Transaction")
            .orShould().beDeclaredInClassesThat().resideInAPackage("..ledger.statemachine.."); // 9 状态只能由状态机修改

    @ArchTest static final ArchRule no_cycles =
        slices().matching("com.wallet.(*)..").should().beFreeOfCycles();            // 10 模块无环

    @ArchTest static final ArchRule frozen_core_boundary = FreezingArchRule.freeze(core_not_depend_on_peripheral);
}
```

### 6.4 数据或接口

违规存储 `archunit_store/`（文本，入 Git）；报告 `archunit_report.json`（通过 `archunit.properties` 配置）。

### 6.5 判据与阈值（建议起点，需用基线校准）

影子期：新违规数 = 0/季度；误报率 ≤ 5% 转阻断；规则 1、2、5、7 为阻断级，6、8、9 先提示级一个季度。

### 6.6 证据

CI 测试报告；`archunit_store/` 变更历史；例外 ADR（含到期日）。

### 6.7 失败处理

误报时用 `@ArchIgnore(reason = "ADR-123", until = "2027-09-30")` 标注；存量违规冻结不阻断新代码。

### 6.8 实施成本

6 人日（估计）。依赖：包结构确认；非 Java 模块选同类库（待确认）。

### 6.9 验证方式

反证：在 `channel` 包新增对 `ledger` 的反向调用、写接口去掉 `@Idempotent`，测试必须失败并给出类名与行号。

---

## 7. 措施 7：状态机迁移表与模型检查

### 7.1 做什么

交易状态机以 YAML 迁移表定义，脚本生成表驱动测试与 TLA+ 规约，TLC 对 R3 新改状态机做模型检查。

### 7.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 定义迁移表格式与 JSON Schema | 架构师 | `state-machine.schema.json` |
| 2 把核心转账状态机写成 YAML | 设计作者 | `state-machine.yaml` |
| 3 `gen_state_machine.py` 生成 TLA+ 模块与 `.cfg` | 平台开发 | 生成脚本 |
| 4 CI 运行 TLC，报告归档 | 平台开发 | `tlc_check.sh` |
| 5 反证：加一条"终态回到 PROCESSING"的迁移，TLC 必须报错 | 质量看护人 | 演练记录 |

### 7.3 工具与配置

**工具核实**：TLA+ 工具仓库为 [tlaplus/tlaplus](https://github.com/tlaplus/tlaplus)，当前发布版 1.8.0（Clarke，2026-12-16），每条 `tla2tools.jar`，TLC 命令 `java -cp tla2tools.jar tlc2.TLC`（[v1.8.0 发布页](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0)）；TLC 参数 `-config`、`-workers` 的完整说明**未在本次核实**，以 `java -cp tla2tools.jar tlc2.TLC -help` 为准。

**迁移表格式（示意）**

```yaml
# 文件：designs/REQ-P2P-2027-014/state-machine.yaml
machine: transfer
version: 3
initial: CREATED
terminal: [SUCCEEDED, FAILED, REVERSED]
states: [CREATED, PROCESSING, UNKNOWN, SUCCEEDED, FAILED, REVERSED]
transitions:
  - {from: CREATED,    event: SUBMIT,      to: PROCESSING, guard: "balance sufficient", action: "post pending entry"}
  - {from: PROCESSING, event: CONFIRMED,   to: SUCCEEDED,  action: "post final entry"}
  - {from: PROCESSING, event: DECLINED,    to: FAILED,     action: "release hold"}
  - {from: PROCESSING, event: TIMEOUT,     to: UNKNOWN,    action: "emit TRANSFER_STATUS_UNKNOWN"}
  - {from: UNKNOWN,    event: QUERY_OK,    to: SUCCEEDED}
  - {from: UNKNOWN,    event: QUERY_FAIL,  to: FAILED}
  - {from: UNKNOWN,    event: QUERY_LIMIT, to: FAILED,     action: "enqueue exception queue"}
  - {from: SUCCEEDED,  event: REVERSE,     to: REVERSED,   guard: "sum(reversal) <= original"}
```

**生成思路**：读 YAML → 校验（`from`/`to` 在 `states` 内、`terminal` 状态无出边、每个非终态可达终态）→ 输出 (a) JUnit 参数化测试源码，对每条迁移断言；(b) 下列 TLA+ 模块。

**TLA+ 模块示例（示意，转账状态机）**

```tla
---- MODULE Transfer ----
VARIABLE status
Terminal = {"SUCCEEDED", "FAILED", "REVERSED"}

Init == status = "CREATED"
Next ==
    \/ (status = "CREATED"    /\ status' = "PROCESSING")
    \/ (status = "PROCESSING" /\ status' \in {"SUCCEEDED", "FAILED", "UNKNOWN"})
    \/ (status = "UNKNOWN"    /\ status' \in {"SUCCEEDED", "FAILED"})
    \/ (status = "SUCCEEDED"  /\ status' = "REVERSED")
Spec == Init /\ [][Next]_status
NoReturnFromTerminal == [](status \in Terminal => status' = status)
UnknownResolvable == [](status = "UNKNOWN" => <>(status # "UNKNOWN"))
====
```

> 说明：`NoReturnFromTerminal` 是安全性（Safety），`UnknownResolvable` 是活性（Liveness），TLC 需在 `.cfg` 中用 `PROPERTY` 声明二者；生成脚本从迁移表逐条产出 `Next` 的析取项。

**模型检查命令（示意）**

```bash
#!/usr/bin/env bash
set -euo pipefail
java -cp tools/tla2tools.jar tlc2.TLC -config specs/Transfer.cfg -workers auto \
  -coverage 1 specs/Transfer.tla | tee reports/tlc-$(date +%Y%m%d).log
```

`Transfer.cfg`（示意）：

```tla
INIT Init
NEXT Next
PROPERTY NoReturnFromTerminal
PROPERTY UnknownResolvable
```

### 7.4 数据或接口

`state-machine.yaml` 字段：`machine, version, initial, terminal[], states[], transitions[{from, event, to, guard, action}]`。生成产物：`TransferStateMachineTest.java`、`specs/Transfer.tla`、`specs/Transfer.cfg`、TLC 日志。

### 7.5 判据与阈值（建议起点，需用基线校准）

迁移表 schema 校验通过；非法迁移 = 0；TLC 状态数 ≤ 100 万时 5 分钟内完成（建议起点）；R3 新改状态机模型检查覆盖率 Q4 ≥ 90%。

### 7.6 证据

`specs/`、`reports/tlc-*.log`，附在设计评审记录；状态集版本变更需 ADR。

### 7.7 失败处理

状态空间爆炸时用 `CONSTRAINT` 或对称简化；TLA+ 工具不可用时退回生成表驱动测试。

### 7.8 实施成本

5 人日（估计）。依赖：JDK；tla2tools.jar 分发。

### 7.9 验证方式

反证：加入 `SUCCEEDED → PROCESSING` 迁移后重新生成并运行 TLC，`NoReturnFromTerminal` 必须失败并给出反例轨迹。

---

## 8. 措施 8：需求 ID 贯穿

### 8.1 做什么

以 `REQ-ID` 为键贯穿需求 → 分支 → PR → 测试报告 → 缺陷，用命名规则、模板字段与脚本校验关联。

### 8.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 约定分支命名与 PR 模板 | 架构师 | `.github/PULL_REQUEST_TEMPLATE.md` / `.gitlab/merge_request_templates/` |
| 2 测试用例加 `@Tag("AC-...")` | 测试负责人 | JUnit 标签约定 |
| 3 缺陷工单增加 `REQ-ID` 与"根因阶段"必填字段 | 管理员 | 字段 |
| 4 CI 运行 `trace_lint.py` | 平台开发 | 脚本 |
| 5 RTM 自动生成 | 平台开发 | `rtm/<季度>.csv` |

### 8.3 工具与配置

| 环节 | 规则 | 校验 |
|---|---|---|
| 分支 | `feat|fix|hotfix/<REQ-ID>-<slug>` | 分支保护 / CI 正则 |
| PR | 标题前缀 `[REQ-ID]`；正文必填 `Req-ID`、`AC-IDs`、`D-x`、`Risk` | `trace_lint.py` |
| 测试 | 每条自动化用例 `@Tag("AC-REQ-...")`；无标签不计覆盖 | 用例框架 lint |
| 缺陷 | `REQ-ID` 与 `根因阶段` 必填 | 工单必填字段 |
| 设计 | 每个 D-x 标注覆盖的 AC-ID | 设计基线检查 |

缺陷类型字段：`req_id`（文本，必填）、`root_cause_stage`（单选：需求 / 设计 / 编码 / 测试 / 环境，必填）、`ac_id`（文本，资金类必填）、`escaped`（复选：是否上线后发现）。GitLab 的合并请求模板放 `.gitlab/merge_request_templates/Default.md`，字段相同；PR 标题检查在 GitHub 用分支保护 + `trace_lint.py`，在 GitLab 用推送规则正则（`Merge request title regex`，**具体设置路径未核实**）。

**PR 模板（示意）**

```markdown
**关联**
- Req-ID: REQ-P2P-2027-014
- AC-IDs: AC-REQ-P2P-2027-014-01, AC-REQ-P2P-2027-014-02
- Design D-x: D-3, D-4
- Risk: R3
- 不变量: I-06, I-08
```

**JUnit 标签示例（示意）**

```java
@Tag("AC-REQ-P2P-2027-014-01")
class TransferIdempotencyTest {
    @Test void replayTenTimesProducesSinglePosting() { /* PT */ }
}
```

**校验脚本 `trace_lint.py`（示意）**

```python
import re, sys, yaml
REQ = re.compile(r"^REQ-[A-Z0-9]{2,6}-\d{4}-\d{3,}$")
AC = re.compile(r"^AC-(REQ-[A-Z0-9]{2,6}-\d{4}-\d{3,})-\d{2}$")
def lint_pr(body: str, acs: dict[str, set]) -> list[str]:
    errs = []
    m = re.search(r"Req-ID:\s*(\S+)", body)
    if not m or not REQ.match(m.group(1)): errs.append("PR 缺少合法 Req-ID")
    ids = re.findall(r"AC-IDs?:\s*(.+)", body)
    for ac in [a.strip() for a in ids[0].split(",")] if ids else []:
        if not AC.match(ac): errs.append(f"AC-ID 格式错误: {ac}")
    return errs
def lint_tests(tags: set[str], declared: set[str]) -> list[str]:
    return [f"用例标签未在需求声明: {t}" for t in tags - declared]
```

### 8.4 数据或接口

RTM 行：`req_id, ac_id, invariant, pr_url, test_class, defect_key, root_cause_stage`。数据来源：Jira 导出、PR API、测试报告 XML（surefire/failsafe 的 `properties`）。

### 8.5 判据与阈值（建议起点，需用基线校准）

非 R0 的 PR 含 REQ-ID 100%；自动化用例含 AC-ID ≥ 95%；缺陷含 REQ-ID 与根因阶段 100%。

### 8.6 证据

RTM 文件；CI 校验日志；季度贯穿率报表。

### 8.7 失败处理

无 ID 的 PR 只允许 `R0` 路径并在标题注明 `[R0]`；历史用例允许分批补标签。

### 8.8 实施成本

3 人日（估计）。依赖：第 2 节 AC 列表；分支保护权限。

### 8.9 验证方式

反证：提交无 Req-ID 的 PR、标签指向不存在 AC 的用例，CI 必须失败。

---

## 9. 措施 9：评审运作

### 9.1 做什么

规定需求评审与设计评审的会议流程、时限、参会角色与记录模板，评审结论回写工单。

### 9.2 怎么做

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1 固定每周场次（需求评审 2 场、设计评审 2 场） | 质量看护人 | 日历 |
| 2 会前 2 个工作日提交材料并发出 | 需求负责人 / 设计作者 | 材料链接 |
| 3 会前 1 个工作日预审并打分 | 评审人 | 预审意见 |
| 4 会议逐项核对、形成结论 | 主持人 | 评审记录 |
| 5 会后 1 个工作日回写工单状态与记录 | 主持人 | 工单评论 |

### 9.3 工具与配置

| 项 | 需求评审（G-R1/G-R2） | 设计评审（G-D1） |
|---|---|---|
| 时限 | 单场 ≤ 60 分钟，每需求 ≤ 15 分钟 | 单场 ≤ 90 分钟，每设计 ≤ 30 分钟 |
| 参会角色 | 需求负责人、业务侧、质量看护人；R3+ 账务负责人；涉认证/限额加安全评审人；涉 PII 加数据保护 | 设计作者、评审主持人（架构师/质量看护人）、R3+ 账务负责人、安全评审人 |
| 法定人数 | 需求负责人 + 1 名对应批准人 | 设计作者 + 主持人 + 按级别的签字人 |
| 轮次上限 | — | 3 轮，超过转人工决策会 |
| R3 评审周期目标 | 就绪 → 已基线中位 ≤ 5 个工作日 | 草案 → 设计基线 ≤ 5 个工作日 |

**评审记录模板（Markdown，示意）**

```markdown
# 评审记录：<REQ-ID> <标题>
- 类型：需求评审 / 设计评审　轮次：<n>　日期：<YYYY-MM-DD>
- 参会：<角色：姓名, ...>　主持：<姓名>
- 材料版本：req_version <n> / design_version <n>
**结论**
通过 / 有条件通过（条件：...）/ 退回（原因：...）
**逐项意见**
| 项 | 结论 | 意见 | 责任人 | 截止 |
| A5 | 修改 | 补充并发下的幂等行为 | 张三 | 02-12 |
**签字**
- 主持人：姓名　日期　绑定版本 <n>
```

### 9.4 数据或接口

记录文件 `designs/<REQ-ID>/review-record-<n>.md`（需求评审存 `quality-gates/reviews/req/<REQ-ID>-<n>.md`）；回写工单评论与状态。

### 9.5 判据与阈值（建议起点，需用基线校准）

会议出席率 ≥ 90%；记录会后 1 个工作日回写率 100%；设计评审返工（轮次 > 2）比例逐季下降。

### 9.6 证据

评审记录、工单评论、日历与出席记录。

### 9.7 失败处理

关键批准人缺席则延期而不代签；紧急修复按 G-R2 例外"先做后审，48 小时内补审"。

### 9.8 实施成本

2 人日（估计）+ 持续会议时间。

### 9.9 验证方式

抽查记录与工单一致性；审计演练：给定需求 ID 回放全部评审证据。

---

## 10. 实施顺序与依赖

| 季度 | 交付 | 依赖 |
|---|---|---|
| Q1 | 措施 1–4 手工版（字段表、模板、检查表）+ 措施 9 流程 | 字段确认、试点域选定 |
| Q2 | 措施 1/3 脚本化；措施 5 CI；措施 6 影子运行；措施 7 迁移表模板与首次模型检查；措施 8 | Jira webhook、Schema Registry 权限 |
| Q3 | 措施 6 转阻断；措施 7 对 R3 强制；全量反证演练 | 误报数据 |
| Q4 | 度量回顾、阈值校准 | 基线数据 |

## 11. 待确认 / 未核实事项

| # | 事项 | 状态 |
|---|---|---|
| 1 | 需求管理工具是 Jira Cloud 还是 DC，是否已有 ScriptRunner | 待确认 |
| 2 | Jira webhook 载荷官方字段名 | 未核实（仅第三方来源） |
| 3 | Atlassian CHANGE-2046 changelog 原文 | 未核实原文（经第三方转述） |
| 4 | oasdiff、ArchUnit、TLA+ 许可证文本 | 未核实 |
| 5 | oasdiff 容器镜像地址 `ghcr.io/oasdiff/oasdiff` | 未核实（CLI 用法已核实） |
| 6 | TLC 命令行参数细节 | 未核实，以 `-help` 为准 |
| 7 | TLA+ 示例中 `\*` 注释与生成脚本替换规则 | 示意，需按工具语法验证 |
| 8 | 资金核心包名与模块边界 | 待确认 |
| 9 | Schema Registry 部署版本与是否已有兼容性检查 | 待确认 |

## 来源

- 输入设计：`rd-2027/01-req-design.md`
- [Jira REST API v3](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)；[Jira Server REST 参考](https://docs.atlassian.com/software/jira/docs/api/REST/8.20.26/#16)；[Jira Webhooks](https://developer.atlassian.com/server/jira/platform/webhooks/)
- [serenity-core PR #3756（Jira `/search/jql` 变更转述）](https://github.com/serenity-bdd/serenity-core/pull/3756)
- [hookdeck Jira Webhooks 整理](https://hookdeck.com/webhooks/platforms/guide-to-jira-webhooks-features-and-best-practices.md)（第三方）
- [oasdiff BREAKING-CHANGES](https://github.com/oasdiff/oasdiff/blob/5d8d294e15687c3652bd79215646c1f408ac34f4/docs/BREAKING-CHANGES.md)；[VERSIONING](https://github.com/oasdiff/oasdiff/blob/5d8d294e15687c3652bd79215646c1f408ac34f4/docs/VERSIONING.md)；[oasdiff-action](https://github.com/oasdiff/oasdiff-action)；[Homebrew 1.40.0 记录](https://github.com/Homebrew/homebrew-core/pull/327830)
- [Confluent Schema Registry API 示例](https://docs.confluent.io/platform/7.9/schema-registry/develop/using.html)；[兼容性类型](https://docs.confluent.io/cloud/current/sr/fundamentals/schema-evolution.html)
- [ArchUnit User Guide 1.5.1](https://www.archunit.org/userguide/html/000_Index.html)
- [tlaplus/tlaplus](https://github.com/tlaplus/tlaplus)；[v1.8.0 发布页](https://github.com/tlaplus/tlaplus/releases/tag/v1.8.0)
- [Cucumber Gherkin Reference](https://cucumber.io/docs/gherkin/reference/)
