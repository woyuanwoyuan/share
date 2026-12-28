# RD-02 开发阶段看护设计：编码 → 提交 → 评审 → 合入

> 调研设计线：RD-02 开发阶段看护 ｜ 日期：2026-12-28 ｜ 状态：设计稿

标注约定：（事实）= 公开事实，附 URL；（归纳）= 对公开案例的归纳；（判断）= 作者建议；`【默认取值】` = 未知项按合理默认处理，列于第 13 章。

## 0. 一页摘要

本设计把开发阶段的四个状态转换——**提交、开 PR、批准、合入**——各设为一道闸，闸的强度由"目录级别 × 变更来源（人 / AI 辅助 / Agent 自主）"决定，而不是由作者职级决定。核心要点：

1. **目录四级 + 资金路径白名单**：以 CODEOWNERS + 路径分类器落地，白名单本身的修改视为高风险变更；资金路径永不进入自动放行通道。
2. **AI 治理三条硬线**：AI 参与度必填并由工具遥测交叉校验；生产数据禁止进入编码助手；AI 生成代码与人工代码走同一套门禁，不豁免。
3. **评审分工**：AI 评审必须给出文件与行号证据；人负责意图、资金正确性与批准；执行与评估隔离，高风险变更启用跨模型对抗审查；Pre-PR 先由 AI 自查。
4. **批准绑定 commit、Agent 批准不算人**：在 Git 平台分支保护层面固化；资金路径 ≥2 名具名评审且与风险分解耦。
5. **CI 门禁"误报率准入 + 影子运行 + 反证演练"三步上线**；覆盖率与变异得分门槛只对资金核心。
6. **数据库与账务配置变更**：DDL/DML 不允许 AI 自动执行，expand-contract 规则机器检查，限额/费率/汇率人工确认。
7. **2027 排期**：Q1 先建闸，Q2 治 AI 产出，Q3 补证据链与数据库/Agent 护栏，Q4 度量闭环与自治审议。

---

## 1. 范围、默认取值与设计基线

### 1.1 范围

| 项 | 内容 |
|---|---|
| 覆盖节点 | 本地编码 → 提交（push）→ 开 PR → AI 评审 / 人工评审 → 批准 → 合入（merge） |
| 上游接口 | 需求 ID、Spec（含 AC、不变量声明、风险级别 R0–R6）由需求/设计阶段提供；本线只消费，不重新定级 |
| 下游接口 | 合入后产出"具备发布条件的 commit"+ 证据包，交测试/发布线 |
| 不覆盖 | 局点交付、生产运维、多国监管映射（章程第 4.5 条） |

### 1.2 默认取值（待确认后校准）

| 项 | 默认取值 | 影响 |
|---|---|---|
| 语言栈 | Java 为主（Spring Boot 微服务），少量 Go/Python 工具 | 工具候选给 Java 与通用两类 |
| 代码托管 | GitHub Enterprise 或 GitLab 自托管，二者择一 | 分支保护与审批规则按二者都能实现的方式设计 |
| 仓库结构 | 多仓（每个微服务一个仓），少数共享库 | 分类器按仓 + 路径生效 |
| 团队规模 | 研发 100–300 人 | 评审人池可满足 ≥2 名具名评审 |
| 测试自动化 | 有单测与集成测试，覆盖率未设门槛，无变异测试 | 覆盖率门槛从"观察"起步 |
| AI 工具 | 个人级编码助手已普及，未统一采购与溯源 | 遥测需统一网关或插件接入 |
| CI | 已有流水线，有单测与构建；SAST/SCA/密钥扫描有无不一 | 门禁先盘点再补齐 |
| 数据库变更 | 有迁移脚本（Flyway/Liquibase 类），执行前人工审阅，无机器检查 | 补 SQL 静态检查与 expand-contract 检查 |
| Agent 试点 | 单团队、任务级 Agent，无沙箱与预算 | 护栏从最小集起步 |

### 1.3 设计基线：状态转换即闸位

```
编码 ─(G1 提交)─▶ push ─(G2 开 PR)─▶ PR ─(G3 评审)─▶ 批准 ─(G4 合入)─▶ 主干
                    │                   │                  │
              快门禁 + 模板校验    AI 评审 + 人工评审    慢门禁 + 批准绑定 commit
```

| 闸位 | 状态转换 | 此处能拿到的证据 | 为什么设在这里 |
|---|---|---|---|
| G1 提交 | 本地 → 远端分支 | 本地钩子结果、提交信息、AI 参与度声明 | 判据离问题最近，返工最小（腾讯"分层设闸"，转述） |
| G2 开 PR | 分支 → 可评审 | PR 模板、分类器结果、快门禁结果 | 此处才有 diff 与路径，据此决定后续门禁强度 |
| G3 评审 | 可评审 → 已批准 | AI 评审证据、人工批准、独立验证结论 | 人工注意力稀缺，按风险分配（Anthropic，自报） |
| G4 合入 | 已批准 → 主干 | 慢门禁、批准与 commit 绑定、例外记录 | 最后一道确定性闸，不可绕过 |

（判断）四道闸均遵循"系统判断、条件不满足走不下去"，而非"人在判断、可被说服"（腾讯门禁观，转述）。

---

## 2. 目录分级与资金路径白名单

### 2.1 四级目录

| 级别 | 示例（默认取值，按实际仓库校准） | 触及后的合入条件 | Agent 最高自治 |
|---|---|---|---|
| **L 资金核心** | 记账/总账、余额、清算结算、幂等去重、金额精度、手续费计算、汇率换算、交易状态机 | 2 名具名评审（含 1 名账务 owner）+ 独立验证 + 变异得分门槛 + 账务负责人签认 | L2（起草） |
| **H 高风险** | 认证授权、限额与熔断、密钥/加密、CI 与发布工作流、数据库迁移目录、白名单本身 | 2 名评审 + 安全扫描全过 + 回滚方案 | L2–L3 |
| **N 普通** | 门户、通知、报表、运营后台、商户管理 | 1 名评审 + AI 评审 + 常规 CI | L4 |
| **S 低风险** | 文档、注释、测试数据、非资金断言的测试代码 | CI + 路径范围校验；可 0 人（见 5.1） | L4 |

### 2.2 实现机制：CODEOWNERS + 路径分类器

| 组件 | 作用 | 实现要点 | 证据 |
|---|---|---|---|
| `CODEOWNERS` | 路径 → 负责团队，强制 owner 评审 | GitHub：管理员可要求"代码所有者批准"才可合入（事实，[文档](https://docs.github.com/zh/enterprise-server@3.18/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)）；GitLab：审批规则可配置审批人数与类型（事实，[文档](https://docs.gitlab.com/user/project/merge_requests/approvals/settings/)） | 评审请求记录 |
| `path-classifier.yaml` | 路径 → 级别（L/H/N/S）与保护的不变量（I-xx） | 纯数据文件，每条规则含 `path`、`level`、`invariants`、`owners` | 文件版本 |
| 分类器服务 | PR 打开时计算"本 PR 最高级别" | 输入 diff 文件列表，输出级别与命中的不变量；多级别取最高 | 分类结果写入 PR 标签 |
| 分支保护 | 按级别要求审批数与检查项 | GitHub：可设审批数、"推送新提交时取消陈旧的拉取请求审批"（事实，[文档](https://docs.github.com/zh/enterprise-server@3.18/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule)）；GitLab：可"阻止向 MR 添加提交的用户批准"、新提交时移除审批（Premium 及以上，事实，[文档](https://docs.gitlab.com/user/project/merge_requests/approvals/settings/)） | 保护规则配置快照 |

### 2.3 白名单本身是高风险变更

| 规则 | 判据 | 证据 |
|---|---|---|
| 修改 `path-classifier.yaml`、`CODEOWNERS`、分支保护配置 | 视为 H 级：2 名评审，其中 1 名为质量看护人或其授权人；不得 0 人合入 | PR 标签 `whitelist-change`、批准记录 |
| 删除或降级 L 级路径 | 额外要求治理委员会书面批准，批准文件链接附在 PR | 批准文件 |
| 分支保护配置代码化 | 导出为 Terraform 或脚本，纳入版本控制，变更走同一 PR 流程 | 配置仓库 commit |
| 季度自查 | 质量看护人导出全部受保护分支配置，与基线比对 | 比对报告 |

（判断）Anthropic 的公开经验是先写清"系统与高风险区域"，再让分类器判断是否需要人（自报，[博客](https://claude.dev/blog/our-prs-doubled-every-45-days/)）。白名单是分类器的输入，不是分类器的替代。

### 2.4 分类器输出的用途

决定 PR 所需审批数、是否触发独立验证与跨模型对抗审查、是否启用慢门禁（第 4–6 章），决定 Agent 自治上限（第 8 章），并写入证据账本，记录"这次合入按什么级别放行"。

---

## 3. AI 编码治理

### 3.1 AI 使用政策（v1，Q1 发布）

| 条款 | 内容 | 违反后果 | 证据 |
|---|---|---|---|
| 禁止输入生产数据 | 生产库导出、真实客户 PII、密钥、未公开的费率/限额参数不得输入任何外部 AI 工具；内部部署模型须在批准清单内 | 视为数据事件 | 工具网关日志、DLP 抽检 |
| 资金核心限制 | L 级目录允许 AI 起草，禁止 AI 直合；评审人须知道哪些行由 AI 生成 | PR 退回 | 溯源标注 + 遥测 |
| 来源可查 | PR 模板必填 AI 参与度，并由工具遥测交叉校验 | 不一致时阻断合入 | PR 元数据、IDE 插件日志 |
| 责任到人 | 指挥 Agent 的人是作者之一，署名到人 | — | commit 作者 + PR 作者 |
| 可停用 | 任一模型、Skill、规则可登记、可关停 | — | 能力登记表 |
| 同门禁 | AI 生成代码不豁免任何门禁，也不因"AI 生成"额外加严 | — | 门禁记录不分来源 |

依据：Veracode 对 100 多个模型、80 个任务的测试显示，无安全提示时 45% 的生成结果含漏洞（[新闻稿](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals)，厂商研究，实验室基准）。该数据只说明"默认不安全"，不支持"AI 代码比人写得更差"的结论。

### 3.2 PR 模板 AI 参与度标注与遥测交叉校验

| 参与度 | 定义 | 遥测交叉校验方式 | 不一致处理 |
|---|---|---|---|
| `none` | 未使用 AI | 遥测显示该作者在 PR 时间窗内有 AI 会话 | 打标 `ai-mismatch`，阻断合入，作者修正 |
| `assist` | 补全/对话辅助，人主导 | 遥测会话存在且行数占比低 | 同上 |
| `lead` | AI 主导生成，人修改 | 遥测会话存在；`ai_files` 非空 | 同上 |
| `autonomous` | Agent 自主完成 | Agent 运行日志 + trace ID | 缺 trace 阻断 |

| 项 | 说明 |
|---|---|
| 遥测来源 | 统一 AI 工具网关（代理所有外部模型请求，记录仓库、时间、账号）；或 IDE 插件上报 |
| 校验时点 | G2 开 PR 与 G4 合入各校验一次 |
| 度量 | 溯源一致率（见第 9 章） |
| 【判断】 | 自报与遥测取"较高者"作为 PR 的最终 AI 参与度，避免低报 |

### 3.3 AI 生成代码的安全门禁

| 门禁 | 判据 | 依据 |
|---|---|---|
| SAST 不豁免 | AI 生成代码与人工代码同一 SAST 规则集；L 级无中危及以上 | Veracode 厂商研究（见 3.1） |
| 独立安全评审 | `lead`/`autonomous` 的 PR 由独立安全 Agent 评审，未关闭的安全发现阻断合入 | Anthropic 安全评审层（自报） |
| 高危模式扫描 | 对 AI 生成代码额外跑 Semgrep 规则：SQL 拼接、硬编码密钥、不安全反序列化、日志打印敏感字段 | 【判断】 |
| 禁止输入检查 | PR 中出现疑似真实 PII 或密钥的测试数据即阻断 | 第 3.1 条款 |

### 3.4 AI 代码缺陷密度度量

| 项 | 内容 |
|---|---|
| 定义 | AI 主导（`lead`/`autonomous`）变更合入后 90 天内发现的缺陷数 / AI 主导变更数；与人工变更同口径对比 |
| 分层 | 按目录级别、按缺陷严重度分别统计；资金类缺陷单列 |
| 目标 | 不高于人工变更基线（建议起点，需用基线校准） |
| 反模式 | 与全量平均比而不与人工同类比；把 `assist` 也算作 AI 代码 |
| 配对指标 | 与 AI 代码占比成对呈现，不单独看任一指标 |

---

## 4. 评审设计

### 4.1 AI 评审与人工评审分工

| 环节 | AI 评审 | 人工评审 | 依据 |
|---|---|---|---|
| 常规缺陷、风格、约定一致性 | 主责；每条发现必须给出文件路径、行号、代码片段、严重度、建议 | 抽检误报 | Anthropic（自报） |
| 安全 | 独立安全评审 Agent；未关闭的安全发现阻断合入 | 确认误报关闭理由需人签字 | 同上 |
| 业务意图、架构方向 | 仅辅助，可指出偏离 Spec | 主责："是否该做、是否合架构" | 【判断】 |
| 资金正确性（幂等、精度、不变量） | 生成属性测试与反例，**不得自证** | 具名评审人按 Spec 逐项核对 | 执行与评估隔离 |
| 批准 | 不可代替人 | 按级别 0/1/2 人 | Anthropic（自报） |
| Pre-PR 预审 | 提交前多轮自查规范、缺陷、异常处理 | 不介入 | 美团 Pre-PR（事实，团队自述） |

（判断）AI 评审输出格式强制为 `文件:行号 ｜ 问题 ｜ 证据 ｜ 严重度 ｜ 建议`；无文件与行号的发现不进入评审流，只作提示。

### 4.2 Pre-PR 预审

| 项 | 内容 |
|---|---|
| 节点 | G2 之前（作者本地或 CI 的非阻断阶段） |
| 做法 | AI 先跑规范、缺陷、异常处理三类自查并修复；PR 模板的 `review_focus` 由作者填写需重点看的业务逻辑 |
| 目的 | 人工评审只聚焦业务语义（美团复盘：CR 是 AI 编码后最拥堵的环节，事实，团队自述） |
| 证据 | 预审记录（发现数、修复数）附在 PR |

### 4.3 独立验证：执行与评估隔离

| 规则 | 做法 | 证据 |
|---|---|---|
| 不同上下文 | 验证 Agent 的输入只含 Spec + diff，不含实现 Agent 的会话记录与推理 | 验证任务描述快照 |
| 不同模型 | L/H 级：验证模型与生成模型不同厂商；N 级：可同模型不同上下文 | 模型版本记录 |
| 不同凭据 | 验证 Agent 凭据只读，不能写仓库、不能批准 | 凭据策略 |
| 规则在外 | 评审规则库由质量看护人维护，实现 Agent 不可修改 | 规则库版本 |
| 非自证 | 实现 Agent 生成的测试不作为放行依据 | 测试作者字段 |

依据：阿里"实现与验证由不同 Agent 承担"（事实）；信通院《驾驭工程》执行与评估隔离（转述）；AWS Greenlight "规则放在 Agent 之外"（事实，预览阶段）。

### 4.4 跨模型对抗审查（高风险变更）

| 项 | 内容 |
|---|---|
| 触发 | PR 级别为 L 或 H；或 AI 参与度为 `lead`/`autonomous` 且风险级别 ≥ R2 |
| 做法 | 实现 Agent 的产出交由另一厂商模型做对抗式评审（目标是找出"为什么不能合入"）；发现项经第二组 Agent 投票过滤后展示 |
| 证据 | 对抗审查记录（模型、版本、发现、投票结果） |
| 依据 | Anthropic 投票过滤（自报）；美团高阶审低阶、跨厂商互审（事实，团队自述） |

### 4.5 评审轮次上限

| 规则 | 判据 | 证据 |
|---|---|---|
| 轮次上限 | 同一 PR 的 AI 评审-修订循环 ≤3 轮；第 3 轮仍有 Critical 则 STOP，转人工设计复审 | 轮次计数 |
| 仅复审新 diff | 第 2 轮起只评审新增或修改的行，不重复已发布发现 | 评审范围记录 |
| 同类合并 | 同一根因的多个发现合并为一条 | 发现合并记录 |

依据：Anthropic 披露一个 PR 曾跑 50 多轮，措施为 3 轮上限（自报）；腾讯 Harness 最多 3 轮整改（转述）；阿里"反复不收敛 → Human Gate"（事实）。

### 4.6 Critical 问题人审签字

| 项 | 内容 |
|---|---|
| 定义 | Critical = 可能导致资金错账、重复入账、余额异常，或可利用的安全漏洞，或违反不变量 |
| 要求 | Critical 不允许 AI 自修自过；必须由具名评审人复核修复后签字（PR 评论 + 批准） | 
| 证据 | 签字评论与 commit 哈希绑定 |

依据：腾讯 Harness "Critical 必须人审 + 签字 + 留痕"（转述）。

---

## 5. 合入规则表

### 5.1 合入规则表

| 级别 | 最少人类批准 | 批准人要求 | 必须通过的检查 | AI 评审 | 独立验证 | 例外 |
|---|---|---|---|---|---|---|
| L 资金核心 | 2 | 含 1 名账务 owner；与作者不同人；与风险分解耦 | 快门禁 + 慢门禁（变异得分、属性测试） | 必做，跨模型对抗 | 必做 | 仅 break-glass，24 h 内补审 |
| H 高风险 | 2 | 含 1 名 owner 团队成员；安全类需安全团队 | 快门禁 + 安全扫描全过 + 回滚方案 | 必做 | 必做 | 仅 break-glass |
| N 普通 | 1 | owner 团队成员 | 快门禁 | 必做 | 可选 | 有到期日的书面例外 |
| S 低风险 | 0 或 1 | — | 快门禁 + 路径范围校验 | 可选 | 否 | 不适用 |

### 5.2 批准绑定 commit

| 平台 | 能力 | 配置 |
|---|---|---|
| GitHub | 分支保护"推送新提交时取消陈旧的拉取请求审批"（事实，文档同 2.2） | 开启 |
| GitLab | 审批设置中新提交时移除审批（Premium 及以上，事实，文档同 2.2） | 开启 |
| 通用兜底 | 合并队列在合入时校验"批准的 commit 哈希 == 待合入的 commit 哈希" | 合入前检查 |

（判断）只设审批数而不绑定 commit，等于批准的是 PR 而不是代码。

### 5.3 Agent 批准不算人类批准

| 规则 | 实现 |
|---|---|
| bot 账户的批准不计入 | 审批数只计人类账户；bot 账户不授予仓库写权限 |
| 状态检查不等于批准 | AI 评审通过是"检查"，与"批准"分开配置 |
| 验证 Agent 凭据只读 | 验证 Agent 不得持有批准权限 |
| 季度自查 | 导出批准记录，bot 批准数应为 0 |

### 5.4 资金路径 ≥2 名具名评审且与风险分解耦

- 分类器命中 L 级 → 审批数固定为 2，不受任何风险分、作者信誉、运行记录影响。Meta RADAR 把 SOX 范围代码排除在自动合入之外（事实，[论文](https://ar5iv.labs.arxiv.org/html/2605.30208)），同理映射为"资金路径永不自动放行"。
- 两名评审人中至少 1 名来自账务 owner 团队，且不得都是 Agent 指挥者。
- 批准记录含评审人账号、批准的 commit 哈希、时间。

### 5.5 Break-glass 通道

| 项 | 内容 |
|---|---|
| 用途 | 事故响应中需紧急合入 |
| 要求 | 值班负责人 + 1 名 owner 双签；所有检查仍可见但不阻断；24 h 内补审；每月统计使用次数 |
| 依据 | Anthropic 破窗通道（自报） |

---

## 6. CI 门禁

### 6.1 门禁清单

阈值均为"建议起点，需用基线校准"。

| ID | 门禁 | 节点 | 判据 | 证据 | owner | 适用级别 | 允许例外 | AI 可做 | 人必须做 |
|---|---|---|---|---|---|---|---|---|---|
| C1 | 单元测试 | G1/G2 | 受影响模块单测全过；单测禁止 I/O 与 sleep（Google 测试大小分级，事实） | 测试报告 | 服务 owner | 全部 | 否 | 修复 | 定义账务断言 |
| C2 | SAST | G2 | 新增代码无高危；L 级无中危及以上 | 扫描报告 | 安全团队 | 全部 | 书面例外 | 修复 | 确认误报 |
| C3 | SCA | G2 | 不新增严重漏洞或许可证禁用的依赖 | 依赖审查报告 | 安全团队 | 全部 | 书面例外 | 升级依赖 | 接受风险 |
| C4 | 密钥扫描 | G1/G2 | diff 无密钥 | 扫描日志 | 安全团队 | 全部 | 否 | — | 轮换已泄露密钥 |
| C5 | 架构守护 | G2 | 分层与包依赖规则无违规 | ArchUnit 报告 | 架构师 | L/H/N | 书面例外 | 修复 | 修改规则 |
| C6 | 代码规范 | G1 | lint 与格式全过 | lint 报告 | 服务 owner | 全部 | 否 | 自修 | — |
| C7 | 覆盖率 | G4 | L 级：新增代码行覆盖 ≥ 阈值；其他级别仅观察 | 覆盖率报告 | 质量看护人 | L | 否 | 补测试 | — |
| C8 | 变异得分 | G4 | L 级：PIT 变异得分 ≥ 阈值 | PIT 报告 | 质量看护人 | L | 否 | 补测试 | 定义等价变体 |
| C9 | 裸余额更新扫描 | G2 | 直接 UPDATE 余额表的 SQL 或 JPA 调用为 0 | Semgrep 命中报告 | 账务 owner | L | 否 | — | 维护规则 |
| C10 | PR 模板完整性 | G2 | 必填字段齐全；AI 参与度与遥测一致 | 校验结果 | 质量看护人 | 全部 | 否 | 填写草稿 | 确认真实 |

### 6.2 工具候选

| 门禁 | Java 候选 | 通用候选 | 备注 |
|---|---|---|---|
| SAST | SpotBugs + FindSecBugs；SonarQube | Semgrep（规则可设为阻断模式，事实，[文档](https://app.semgrep.dev/docs/semgrep-code/policies)） | 自托管优先，适配受限网络 |
| SCA | OWASP Dependency-Check | GitHub dependency-review-action（私有仓需 GHAS，事实，[仓库](https://github.com/actions/dependency-review-action)） | 离线局点需本地漏洞库 |
| 密钥 | — | gitleaks（事实，[仓库](https://github.com/gitleaks/gitleaks)） | 支持全历史扫描 |
| 架构守护 | ArchUnit（事实，[官网](https://www.archunit.org/)） | import-linter（Python）等 | 以单测形式运行 |
| 质量门禁聚合 | SonarQube Quality Gate（条件可针对新代码，事实，[文档](https://docs.sonarsource.com/sonarqube-server/2026.4/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates)） | — | 承载 C2、C6、C7 |
| 变异测试 | PIT（事实，[文档](https://pitest.org/quickstart/maven/)） | Stryker（JS）、mutmut（Python） | 仅 L 级 |

### 6.3 门禁准入三步：影子运行、误报率准入、反证演练

| 步骤 | 判据 | 证据 | 依据 |
|---|---|---|---|
| 影子运行 | 新门禁以"只报告不阻断"运行 ≥2 周且覆盖 ≥100 个 PR（建议起点） | 影子期报告 | Google Tricorder 新检查准入含"有效误报率 <10%"（事实，[教材第 20 章](https://abseil.io/resources/swe-book/html/ch20.html)） |
| 误报率准入 | 有效误报率 ≤10%（建议起点）才转阻断；每月复核，连续超标退回影子 | 误报工单、门禁状态变更记录 | 同上 |
| 反证演练 | 每季度对每条门禁故意制造违规（删断言、断依赖、提交含密钥文件、绕过 owner），确认真的拦住 | 反证记录 | 腾讯"判据反证"（转述） |

（归纳）漏拦的门禁记为"仪表盘"而非门禁，限期修复。

### 6.4 快门禁与慢门禁

| 类别 | 时长目标（建议起点） | 包含 | 触发 |
|---|---|---|---|
| 快门禁 | ≤10 min | C1（受影响模块）、C4、C6、C9、C10 | 每次 push |
| 慢门禁 | 不设上限，合入前必过 | C2、C3、C5、C7、C8、独立验证 | PR 标记 ready 或进入合并队列 |

（归纳）"一道没人绕过的合理门禁优于一道被绕过的严格门禁"（腾讯，转述）。

---

## 7. 数据库与配置变更

### 7.1 DDL/DML 迁移脚本门禁

| ID | 门禁 | 判据 | 证据 | owner | 允许例外 |
|---|---|---|---|---|---|
| D1 | 迁移脚本静态检查 | 禁止无 WHERE 的 UPDATE/DELETE；禁止 DROP COLUMN/TABLE（contract 阶段除外）；大表变更需索引评估 | SQL 检查报告 | DBA | 否 |
| D2 | 预演环境执行 | 在脱敏生产快照或等规模环境执行成功，记录锁表时长 | 执行日志 | DBA | 否 |
| D3 | 回滚脚本 | 每个迁移有配对回滚脚本或"仅前滚"说明 | 脚本对 | DBA | 否 |
| D4 | 不允许 AI 自动执行 | Agent 只生成草案；执行由 DBA 显式确认 | 审批记录 | DBA | 否 |
| D5 | 双签 | DBA + 服务 owner | 批准记录 | DBA | 仅 break-glass |

依据：腾讯 Harness "任何 DDL/DML 不允许 AI 自动执行"（转述）；迁移脚本纳入版本控制并同序执行（Flyway，事实，[文档](https://documentation.red-gate.com/flyway/flyway-concepts/migrations)）。

### 7.2 Expand-Contract 规则检查

| 阶段 | 允许 | 禁止 |
|---|---|---|
| Expand | 新增可空或有默认值的列、新增表、在线新增索引 | 修改列类型、重命名 |
| Migrate | 双写、回填 | 删除旧列 |
| Contract | 删除已确认无读写的旧列 | 与 expand 同一 PR |

检查方式：迁移脚本文件名含阶段标记（`Vxx__expand_xxx`、`Vxx__contract_xxx`）；CI 校验同一 PR 不混用 expand 与 contract；contract 脚本必须引用对应 expand 的 PR 编号。

### 7.3 账务配置人工确认

| 对象 | 门禁 | 判据 | 证据 |
|---|---|---|---|
| 限额、费率、汇率、熔断阈值 | 配置 PR 视为 H 级 | 2 名评审，含 1 名业务侧；Agent 不得自主修改 | 批准记录 |
| 配置校验 | 机器校验 | 范围、格式、局点一致性通过 | 校验报告 |
| 生效 | 不在开发阶段，由发布线负责 | — | — |

---

## 8. Agent 研发试点护栏

| ID | 护栏 | 判据 | 证据 | owner | 人必须做 |
|---|---|---|---|---|---|
| A1 | Spec 作为合同 | Spec 含需求 ID、AC、不变量声明、回滚方式；Agent 只对 Spec 负责 | Spec 版本 | 产品/架构 | 批准 Spec |
| A2 | 最小权限与沙箱 | 文件系统与网络隔离；工具白名单；写操作经审批代理 | 权限策略、调用审计 | 安全团队 | 批准权限策略 |
| A3 | 生产凭据不进入上下文 | 网关托管凭据；Agent 上下文中无密钥 | 网关日志 | 安全团队 | 定期审计 |
| A4 | 预算与熔断 | 时间、费用、轮次三类预算；超限暂停并通知人 | 运行日志 | 质量看护人 | 处理告警 |
| A5 | 3 轮不收敛转人工 | 同一任务 3 轮未通过门禁即 STOP | 轮次计数 | 质量看护人 | 设计复审 |
| A6 | 固定回归题集 | 任一 Skill、规则、模型变更跑同一套题集；题集版本化 | 题集版本 + 结果 | 质量看护人 | 维护题集 |
| A7 | 人工 Gate | Spec 批准、合入、发布、生产动作四点放行 | Gate 记录 | 各 owner | 放行 |

依据：信通院《驾驭工程》执行与评估隔离、预算与熔断（转述）；字节 AgentKit 身份权限与沙箱（事实）；阿里"改一个 Skill 另一条用例回归"（事实）。

---

## 9. 开发阶段度量

| 指标 | 定义 | 采集 | 建议起点（需基线校准） | 反模式 |
|---|---|---|---|---|
| 评审时延 | PR ready 到首次人类批准的中位时长，按级别拆分 | Git 平台 | 建立基线后逐季改善 | 以缩短时延为目标牺牲批准数 |
| 门禁拦截率 | 被阻断的 PR / 总 PR，按门禁拆分 | CI | 只观察 | 当作门禁业绩 |
| 门禁误拦率 | 申诉后确认误拦 / 总拦截 | 申诉工单 | ≤5% | 为降误拦而关掉门禁 |
| AI 代码占比 | `lead`/`autonomous` 的 PR 数占比与行数占比 | PR 元数据 + 遥测 | 只观察 | 当 KPI |
| AI 代码缺陷密度 | 见 3.4 | 缺陷库 + PR 元数据 | 不高于人工基线 | 与全量平均比 |
| 变更失败率（开发侧口径） | 合入后 7 天内被回滚或热修的 PR / 总 PR | Git + 发布记录 | 建立基线后改善 | 跨服务横比 |
| 溯源一致率 | PR 自报参与度与遥测一致的占比 | 遥测 | ≥95% | 只信自报 |
| 独立验证覆盖率 | L/H 级 PR 完成独立验证的占比 | 验证记录 | 100% | — |
| 评审轮次分布 | AI 评审轮次分布；3 轮 STOP 占比 | 评审日志 | 只观察 | 以 1 轮为目标 |

（判断）产量类指标与代价类指标成对呈现：AI 代码占比 ↔ AI 代码缺陷密度；评审时延 ↔ 变更失败率。

---

## 10. PR 模板字段清单

```yaml
# .github/PULL_REQUEST_TEMPLATE.md 或 .gitlab/merge_request_templates/default.md
requirement_id:      # 必填，关联 Spec
risk_level:          # 必填，R0–R6（来自需求阶段）
ai_participation:    # 必填：none / assist / lead / autonomous
ai_tools:            # 参与度不为 none 时必填：工具名 + 模型版本
ai_files:            # 参与度不为 none 时必填：AI 生成或修改的文件列表
agent_trace_id:      # autonomous 时必填
data_check:          # 必填确认：未输入生产数据、PII、密钥
invariants_touched:  # 触及 L 级时必填：I-01 … I-18
testing:             # 必填：如何测试（命令、结果）
rollback:            # 必填：如何回滚；资金类需说明"回滚不丢交易"
ddl_dml:             # 含数据库变更时必填：expand/contract 阶段、回滚脚本、预演结果
config_change:       # 含限额/费率/汇率时必填：业务确认人
review_focus:        # 建议评审人重点看的业务逻辑
break_glass:         # 是否破窗；是则填值班负责人
```

校验由 C10 执行：检查必填与条件必填；`ai_participation` 与遥测不一致时打标 `ai-mismatch` 并阻断合入。

---

## 11. 2027 年建议排期

| 季度 | 目标 | 交付物 | 完成判据 |
|---|---|---|---|
| **Q1 先建闸** | 目录分级、分支保护、必过 CI、PR 模板 | 四级目录与 `path-classifier.yaml` v1；CODEOWNERS 全仓覆盖；分支保护（审批数、陈旧审批取消、Agent 批准不计人）；C1、C4、C6、C10 阻断；C2、C3、C5、C9 影子运行；PR 模板 v1；AI 使用政策 v1 | 受保护分支配置导出比对一致；首轮反证演练通过率 ≥90%（建议起点） |
| **Q2 治 AI 产出** | 溯源交叉校验、AI 评审、独立验证 | 遥测接入与 `ai-mismatch` 阻断；AI 评审（文件 + 行号）在 N/S 级上线；L/H 级独立验证与跨模型对抗审查；评审轮次上限；Critical 人审签字流程 | 溯源一致率 ≥95%；L/H 级独立验证覆盖 100% |
| **Q3 补证据链与护栏** | 慢门禁、数据库门禁、Agent 护栏 | C7、C8 对 L 级阻断（阈值经基线校准）；D1–D5 上线；expand-contract 检查；A1–A7 在试点团队生效；证据账本 MVP | L 级变异得分基线建立；试点 Agent 3 轮 STOP 生效 |
| **Q4 度量闭环与审议** | 反证常态化、度量看板、自治审议 | 度量看板（第 9 章）；第二次季度反证演练；break-glass 统计；自治升级审议（R0/R1 → L4 候选） | 误拦率 ≤5%；变更失败率不劣化；审议记录 |

依赖关系：Q2 溯源依赖 Q1 的 PR 模板；Q3 慢门禁依赖 Q2 独立验证；Q4 审议依赖前三季度证据。

---

## 12. 对标资料

| 机构 | 机制 | 证据性质 | 对本设计的影响 | 来源 |
|---|---|---|---|---|
| Anthropic | 六层检查、0/1/2 人审批、批准绑定 commit、Agent 批准不算人、3 轮上限、破窗通道 | 自报 | 第 4、5 章主体 | [How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic/)；[Our PRs doubled every 45 days](https://claude.dev/blog/our-prs-doubled-every-45-days/) |
| Meta | RADAR：SOX 范围排除自动合入、来源分类、运行簿治理 | 论文，观察性 | 资金路径与风险分解耦 | [RADAR 论文](https://ar5iv.labs.arxiv.org/html/2605.30208) |
| Google | Presubmit、Tricorder 误报率准入、测试大小分级 | 教材 | 门禁准入三步；单测禁 I/O | [SWE at Google 第 20 章](https://abseil.io/resources/swe-book/html/ch20.html) |
| 腾讯 | Harness 纪律层：Critical 人审签字、DDL/DML 不自动执行、3 轮不收敛即停；门禁反证 | 转述 | 4.5、4.6、7.1 节；反证演练 | [腾讯 Harness 整理稿](https://github.com/QianJinGuo/wiki-public/blob/main/entities/harness-engineering-exploration-tencent-tech.md) |
| 美团 | Pre-PR、人人对齐到人机对齐、跨厂商互审 | 事实，团队自述 | Pre-PR；跨模型对抗 | [美团技术团队博客](https://tech.meituan.com/2026/05/07/Agent-AI-Coding.html) |
| 阿里 | 实现与验证分离、反复不收敛转 Human Gate、固定题集 | 事实 | 独立验证；A5、A6 | [阿里云开发者社区](https://developer.aliyun.com/article/1782806) |
| 华为 | Committer 制度、Clean Code 自动拦截 | 事实，企业自述 | C6；owner 评审 | [InfoQ 文章](https://www.infoq.cn/article/IPk1UBNeqdj88ZlEWFsk) |
| Veracode | AI 生成代码 45% 含漏洞（无安全提示） | 厂商研究，实验室基准 | AI 代码不豁免 SAST | [新闻稿](https://www.veracode.com/press-release/ai-generated-code-poses-major-security-risks-in-nearly-half-of-all-development-tasks-veracode-research-reveals) |

---

## 13. 待确认 / 开放问题

| # | 事项 | 影响 | 默认取值 |
|---|---|---|---|
| 1 | 代码托管平台（GitHub 或 GitLab、版本与许可层级） | 分支保护与审批规则的具体配置；GitLab 审批规则需 Premium | 二者择一，均能实现 |
| 2 | 语言栈与仓库结构 | 分类器路径、工具候选 | Java 为主、多仓 |
| 3 | 团队规模与账务 owner 团队名单 | ≥2 名具名评审是否可行 | 研发 100–300 人 |
| 4 | 现有 CI 门禁清单与测试自动化现状 | Q1 补齐范围 | 单测有、无覆盖率门槛 |
| 5 | AI 工具清单与遥测可得性 | 交叉校验的实现方式 | 需统一网关或插件 |
| 6 | 数据库迁移工具与 DBA 流程 | D1–D5 的实现方式 | Flyway 类，人工审阅 |
| 7 | L 级目录的精确边界 | 白名单 v1 内容 | 按 2.1 示例 |
| 8 | 覆盖率与变异得分阈值 | C7、C8 判据 | Q3 前用基线校准 |
| 9 | Agent 试点团队与范围 | A1–A7 落地范围 | 单团队 |
| 10 | 是否已有 DLP 或工具网关 | "禁止生产数据"条款的可执行性 | 无，需建 |

---

## 来源

- [GitHub：管理分支保护规则](https://docs.github.com/zh/enterprise-server@3.18/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/managing-a-branch-protection-rule)
- [GitHub：关于代码所有者](https://docs.github.com/zh/enterprise-server@3.18/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)
- [GitLab：Merge request approval settings](https://docs.gitlab.com/user/project/merge_requests/approvals/settings/)
- [SonarQube：Understanding quality gates](https://docs.sonarsource.com/sonarqube-server/2026.4/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates)
- [Semgrep：Manage rules and policies](https://app.semgrep.dev/docs/semgrep-code/policies)
- [PIT：Maven Quick Start](https://pitest.org/quickstart/maven/)
- [ArchUnit](https://www.archunit.org/)
- [gitleaks](https://github.com/gitleaks/gitleaks)
- [Flyway：Migrations](https://documentation.red-gate.com/flyway/flyway-concepts/migrations)
- [actions/dependency-review-action](https://github.com/actions/dependency-review-action)
- [Software Engineering at Google 第 20 章 Static Analysis](https://abseil.io/resources/swe-book/html/ch20.html)
- Anthropic、Meta RADAR、腾讯、美团、阿里、华为、Veracode 来源见第 12 章
- 内部材料：`../MobileMoney钱包系统质量围栏体系预研报告.md` 第 3.2、5.2、6.1–6.3 节；`../mm-research/01-cn-vendors.md`、`02-global-vendors.md`、`06-ai-governance.md`
