# 开源质量看护实现与公开实践清单

> 调研线：A8 开源实现 ｜ 日期：2026-12-28 ｜ 状态：调研稿

## 0. 一页摘要（≤400 字）

本轮逐项核实 100 余个仓库、CNCF 页面与官方文档。**结论：可离线落地的是"构建期工具 + 局点策略包"，不是整套平台。** ① Tier 1：PSA/VAP、Kyverno（Apache-2.0，2026-03-16 毕业）、Trivy+Syft+cosign、Semgrep 引擎、Error Prone/ArchUnit、属性测试、PITest、Schemathesis/WireMock/Toxiproxy、OpenBao、OTel semconv。② 许可证红线：Vault BUSL-1.1、Teleport/Grafana AGPL-3.0、Phoenix ELv2、Testkube TCL、CodeQL CLI 专有、Semgrep 规则不得分发。③ 已失效：Keptn 归档（2025-09-03）、Kayenta 归档、Spring Cloud Contract 归档、Takin 未找到公开仓库。④ 离线最大的坑是规则/漏洞库/模型的新鲜度：中心产出带签名的"围栏包"，局点只验证。⑤ 低流量局点不能用统计金丝雀，改用资金不变量 + 确定性故障注入。

## 1. 盘点方法、取舍标准与证据边界

**方法**【事实】。2026-12-28 在本机用 `claude/fetch.py`（已加 `-k`）与 curl 抓取 GitHub 仓库页（含 `"license":{"spdxId":...}` 与 `isArchived` 字段）、`raw.githubusercontent.com/.../HEAD/LICENSE` 原文、`/releases/latest` 重定向得到的 tag、`/commits/HEAD.atom` 最近提交，以及 cncf.io 项目页、trivy.dev、dora.dev、abseil.io 等官方页面。所有版本号、日期均为当日快照。无通用搜索引擎，全部靠已知 URL、组织页与仓库导航；因此**没有做穷举**，只覆盖任务清单与高相关候选。

**取舍标准**（按委托口径）。只收"能拿到手"的东西：能 clone/helm/pip/npm/maven/cargo 安装的代码、策略库、断言库、评测集，以及官方免费可访问的规范/书籍。综述、演讲预告、未开源的内部机制一律不收。每条必须回答三件事：许可证（抓 LICENSE）、成熟度（版本/提交/CNCF 阶段）、**离线可用性**。

**证据标注**。【事实】=本次抓取核实；【判断】=本线建议；【假设】=未知项假设；【未核实】=本次未能取得原文。语言栈按【假设】以 Java/Kotlin 为主（资产、账务与微服务常见选型），同时给出 Python/JS/Rust 对应物；若实际栈不同，按语言列替换即可。

**一个前置判断**【判断】。本清单的分层标准不是"工具有多强"，而是"**这个工具产出的证据，能否在无外网局点被独立复验**"。凡只能在云端 SaaS 或需要联网元数据的，一律不进 Tier 1。

## 2. 确定性门禁

### 2.1 策略即代码与准入控制

| 项目 | 许可证 | 维护方 | 成熟度（2026-12-28） | 解决什么 / 集成成本 | 离线可用性 | 引入方式 |
|---|---|---|---|---|---|---|
| OPA | Apache-2.0 | CNCF 毕业 | v1.23.3（12-23） | 通用策略引擎；Rego + `opa test` 可做策略单测；需写策略 | 高：本地 bundle/文件 | 二进制 / helm / Go 库 |
| Gatekeeper | Apache-2.0 | CNCF（OPA 生态） | v3.24.0（12-23） | K8s admission；CRD 审计；成本高于 Kyverno | 高 | helm |
| Kyverno | Apache-2.0 | CNCF 毕业（2026-03-16） | v1.20.0（12-25） | YAML 策略（validate/mutate/verifyImages），内置 PolicyException；学习成本低 | 高：策略随包、集群内执行 | helm |
| K8s PSA | Apache-2.0（K8s） | CNCF | 内建（K8s 1.38 文档可达） | 命名空间级 Pod 安全基线（restricted/baseline）；零安装 | 高 | 内建标签 |
| K8s VAP | Apache-2.0（K8s） | CNCF | 内建（1.38 文档可达） | CEL 写校验策略，无需 CRD/额外组件 | 高 | 内建 YAML |
| Cedar | Apache-2.0 | AWS（cedar-policy） | v4.16.0（12-22） | 应用内授权/工具授权（不是 K8s admission）；需改代码 | 高：嵌入式库 | Rust/Java/Python 库 |
| cfn-guard | Apache-2.0 | AWS | 3.4.0（12-16） | 仅 CloudFormation 模板校验，**不适用于 K8s 栈** | 高 | CLI |

**判断**【判断】：Kyverno 与 OPA/Gatekeeper 不要同时做主准入，责任边界会模糊。建议 Kyverno 做 K8s 准入（YAML、异常对象成熟）；OPA 仅用于非 K8s 场景（配置、发布单、Agent 工具调用）与 `opa test` 策略单测；Cedar 留给应用层授权（见 §5）。cfn-guard 因栈不匹配直接排除。

### 2.2 CI 门禁与静态分析

| 项目 | 许可证 | 维护方 | 成熟度 | 解决什么 / 集成成本 | 离线可用性 | 引入方式 |
|---|---|---|---|---|---|---|
| Tekton | Apache-2.0 | CNCF（2026-03-13 加入，孵化） | v1.20.0（12-22） | K8s 原生 CI/CD；**已有 CI/CD 时不建议替换** | 中：需本地镜像仓库与任务镜像 | helm |
| GitHub Actions 可复用 workflow | 平台能力 | GitHub | — | 中心 CI 复用/审批；离线局点不可执行 | 低（云托管） | YAML |
| Error Prone | Apache-2.0 | Google | v2.54.0（12-28） | Java 编译期缺陷检查（空指针、并发、断言等）；改构建即可 | 高：Maven 本地仓 | Maven/Gradle 依赖 |
| Semgrep（OSS 引擎） | LGPL-2.1 | Semgrep | v1.190.0（12-17） | SAST；本地规则；Pro/Supply Chain 为付费 | 高：规则随包，关闭 registry 拉取 | pip / docker / 二进制 |
| Semgrep Rules | **Semgrep Rules License v1.0** | Semgrep | — | 仅"内部业务使用"，**不得分发、不得作为服务提供** | 高 | 随围栏包（不得随产品） |
| SonarQube Community Build | LGPL-3.0 | SonarSource | 26.12.0.136340（12-24） | 代码质量/安全平台；需 JVM+DB；商业版功能付费 | 中：升级/插件需离线包 | 自托管（docker） |
| CodeQL | 仓库 MIT；**CLI 为 GitHub 专有条款** | GitHub | 仓库提交 12-25 | CLI 按用户授权，自动化/CI 使用受限，私有仓需 GHAS；离线/分发风险高 | 低 | 不进入 ToB 交付 |
| CODEOWNERS + 分支保护 | 平台能力 | GitHub/GitLab | — | 所有权、必需状态检查、新提交需重新批准（审批绑定 commit） | 高 | 平台配置 |

**判断**【判断】：账号与分支保护是"最便宜且最难绕过"的门禁，优先级应高于任何新工具：必需状态检查、合并队列、禁止 force-push、新提交使旧批准失效、CODEOWNERS 覆盖资金路径目录。Semgrep 引擎与规则许可证不同，**引擎可随内部 CI 用，规则不要打进交付产品**。

### 2.3 架构守护

| 项目 | 许可证 | 维护方 | 成熟度 | 解决什么 / 集成成本 | 离线可用性 | 引入方式 |
|---|---|---|---|---|---|---|
| ArchUnit | Apache-2.0 | TNG | v1.5.1（12-24） | Java 架构规则单测（分层、依赖方向、账务包不得依赖渠道包） | 高 | Maven 测试依赖 |
| dependency-cruiser | MIT | sverweij | v18.9.1（12-27） | JS/TS 依赖规则 | 高 | npm |

**能替代人工判断 vs 只是省时间**【判断】：Error Prone、ArchUnit、Semgrep 自定义规则、PITest、属性测试、契约测试是**可替代人工判断**的（有明确通过/失败判据）；AI 评审、格式化、仪表盘只是省时间的。资金路径上应把预算压在前者。

## 3. 独立验证

### 3.1 属性测试与变异测试

| 项目 | 许可证 | 维护方 | 成熟度 | 解决什么 / 集成成本 | 离线 | 引入方式 |
|---|---|---|---|---|---|---|
| jqwik | EPL-2.0 | jqwik-team | 1.10.2（10-26） | Java/Kotlin 属性测试；账务算术、舍入、幂等性质 | 高 | Maven |
| Hypothesis | MPL-2.0 | HypothesisWorks | v6.178.0（12-28） | Python 属性测试 | 高 | pip |
| fast-check | MIT | dubzzz | v5.0.1（12-28） | JS/TS 属性测试 | 高 | npm |
| proptest | Apache-2.0 | proptest-rs | 0.9.6（10-10） | Rust 属性测试 | 高 | cargo |
| QuickCheck | BSD-3 | nick8325 | 提交 09-16 | Haskell 属性测试（原版） | 高 | cabal |
| PITest | Apache-2.0 | hcoles（仓库为 hcoles/pitest，非 pitest/pitest） | 1.31.1（12-27） | JVM 变异测试；验证测试真的能杀缺陷 | 高 | Maven/Gradle 插件 |
| Stryker | Apache-2.0 | Stryker | v10.3.0（12-27） | JS/TS 等变异测试 | 高 | npm |
| mutmut | BSD-3 | boxed | 3.8.0（12-27） | Python 变异测试 | 高 | pip |
| cargo-mutants | MIT | sourcefrog | v27.1.0（12 月） | Rust 变异测试 | 高 | cargo |

**判断**【判断】：钱包资金路径最高价值的组合是"**属性测试证明不变量 + 变异测试证明断言有效**"。例如：任意分录序列执行后借贷差为 0；同一幂等键重复提交 N 次只产生一笔账；金额舍入残差进入专用科目而非吞掉；冲正不变量。这些性质无法靠覆盖率替代。

### 3.2 契约与 API 验证

| 项目 | 许可证 | 维护方 | 成熟度 | 解决什么 / 集成成本 | 离线 | 引入方式 |
|---|---|---|---|---|---|---|
| Pact（规范） | MIT | Pact Foundation | 规范提交 2023-05-25（规范稳定，实现活跃） | 消费者驱动契约测试，适合微服务 + MQ | 高：pact 文件可入库共享，无 broker 也能跑 | 各语言库 |
| Spring Cloud Contract | Apache-2.0 | Spring（**已归档，迁入 spring-attic**） | 最后提交 2026-07-06 | 不采用 | — | — |
| WireMock | Apache-2.0 | WireMock | 3.13.3 | 模拟银行/电信/聚合器等外部依赖 | 高 | jar / docker |
| Schemathesis | MIT | Schemathesis | v4.36.5（12-28） | 从 OpenAPI 生成属性/边界测试，接口契约反例 | 高 | pip / docker |
| RESTler | MIT | Microsoft Research | 提交 2026-02-13 | 有状态 REST API fuzz；需 OpenAPI 与构建 | 高 | 二进制 |

### 3.3 混沌与弱网

| 项目 | 许可证 | 维护方 | 成熟度 | 解决什么 / 集成成本 | 离线 | 引入方式 |
|---|---|---|---|---|---|---|
| Chaos Mesh | Apache-2.0 | CNCF 孵化（2022-02-16） | v2.8.10（12-27） | K8s 故障注入（pod/网络/IO/时间）；需 staging 与稳态断言 | 高 | helm |
| LitmusChaos | Apache-2.0 | CNCF 孵化（2022-01-11） | 3.33.0（12-02） | K8s 混沌实验/工作流 | 高 | helm |
| ChaosBlade | Apache-2.0 | 阿里巴巴 | blade-ai-v0.7.4（12-25） | 主机/K8s 混沌；场景丰富 | 高 | 二进制 |
| Toxiproxy | MIT | Shopify | v2.13.0（12-17） | 在测试中注入延迟/断连/超时，**低流量局点最实用** | 高：单二进制 | 二进制/docker |
| Chaos Monkey | Apache-2.0 | Netflix | v2.1.3（2024-10-03） | 旧；被 Chaos Mesh 覆盖 | 高 | 不建议新引入 |

**结合 M-Pesa 故障史**【事实·Lead核实】：2018-12 数据库退化约 4.5–6 小时、2017-04 两个流量出口接连失效。对应验证应是：数据库主备切换/连接池耗尽演练（Chaos Mesh 或测试环境注入）、出站通道逐个失效的故障剧本（Toxiproxy/WireMock），并在演练中检查"幂等 + 对账 + 状态机"不变量，而不是只看服务是否重启成功。

### 3.4 执行/评估分离与 AI 辅助评审

| 项目 | 许可证 | 维护方 | 成熟度 | 用途 / 集成成本 | 离线 | 引入方式 |
|---|---|---|---|---|---|---|
| claude-code-action | MIT | Anthropic | 提交 12-24（release 为滚动 v1） | 在 PR 上做 AI 评审；**只能当建议，不做门禁** | 中：需模型 API 或自建模型 | GitHub Action |
| OpenHands | MIT | All-Hands-AI | 提交 12-27 | 自主编码 Agent，可作独立验证 Agent 候选 | 中 | docker |
| Codex | Apache-2.0 | OpenAI | rust-v0.180.0（12-28） | 编码 Agent 与沙箱 | 中 | CLI |
| SWE-bench | MIT | Princeton | 提交 2026-09-02 | Agent 评测集，用于评估"验证 Agent"是否有效 | 中：数据集需离线镜像 | 数据集/框架 |

**判断**【判断】："执行与评估分离"的开源实现不是某个工具，而是流水线分权：生成任务的账号/容器与验证任务的账号/容器分离，验证阶段只读代码与证据、不继承生成侧凭据；AI 评审输出作为**建议信号**，最终放行仍由确定性测试 + 人。Anthropic "agent 批准不算人、批准绑定 commit"可作为政策模板〔Lead核实〕，但产品默认允许 bot 批准计入分支规则，必须**政策文件 + 分支保护双强制**。

## 4. 证据链

| 项目 | 许可证 | 维护方 | 成熟度 | 解决什么 | 离线可用性 | 引入方式 |
|---|---|---|---|---|---|---|
| Syft | Apache-2.0 | Anchore | v1.58.0（12-28） | 生成 CycloneDX/SPDX SBOM | 高：本地 | 二进制/docker |
| Trivy | Apache-2.0 | Aqua | v0.77.0（12-28） | 漏洞/配置/密钥/许可证扫描，可出 SBOM | 高：漏洞库为 OCI 镜像，可自托管；支持 `--offline-scan`，Checks Bundle 内嵌 | 二进制/docker |
| Grype | Apache-2.0 | Anchore | v0.124.0（12-25） | 用 SBOM 离线匹配漏洞库 | 高 | 二进制 |
| CycloneDX CLI | Apache-2.0 | CycloneDX | v0.33.1（07-23） | SBOM 校验/转换/合并 | 高 | 二进制 |
| Microsoft sbom-tool | MIT | Microsoft | v4.1.5（12-04） | SBOM 生成（.NET 生态） | 高 | 二进制 |
| cosign | Apache-2.0 | Sigstore | v3.1.7（12-21） | 镜像/工件签名与验证 | 中：keyless 需 Fulcio/Rekor；离线用 key-based + 公钥验证（本次未抓取流程原文） | 二进制 |
| policy-controller | Apache-2.0 | Sigstore | v0.15.1（11-24） | K8s 准入验证签名/证明 | 高（需本地策略与公钥） | helm |
| SLSA 规范 | **Community Specification License 1.0** | OpenSSF/社区 | 规范当前 v1.2 | 定义构建来源等级 | 规范文档 | 规范 |
| slsa-verifier | Apache-2.0 | SLSA Framework | v2.7.1（12-02） | 离线验证 provenance | 高 | 二进制/Go |
| in-toto | Apache-2.0 | CNCF 毕业（2025-02-10） | v3.1.0（08-27） | 供应链布局与证明 | 高 | 库/CLI |
| SPIRE | Apache-2.0 | CNCF 毕业（2022-08-22） | v1.17.0（12-24） | 工作负载身份（SVID），短时凭据 | 高：自托管 | helm |
| python-tuf | MIT | TUF / OpenSSF | v7.0.1（12-16） | 元数据签名更新（防投毒） | 高 | pip |
| Rekor | Apache-2.0 | Sigstore | v1.6.6（12-16） | 透明日志（防篡改签名记录） | 中：可自托管，运维重 | helm/二进制 |
| Trillian | Apache-2.0 | Google | v1.8.1（12-02） | Merkle 树透明日志后端 | 中：需 DB 运维 | 二进制/DB |
| Doorstop | LGPL-3.0 | doorstop-dev | v3.2（12-07） | 需求-测试追踪（RTM），YAML 入库 | 高 | pip |
| StrictDoc | Apache-2.0 | StrictDoc | 0.33.1（12-27） | 需求文档与追踪矩阵 | 高 | pip |

**判断**【判断】：离线场景的"证据链最小闭环"是：**SBOM（Syft/Trivy）+ 扫描结果（Trivy/Grype，带 DB 版本）+ 测试与变异报告 + cosign 签名 + 一份带哈希清单的围栏包**。透明日志（Rekor/Trillian）很强但运维重，第一年可用"哈希链 + 双人复核 + WORM 存储"替代，第二年再评估自建。签名只证明来源与完整性，**不证明安全**。

## 5. 人在环治理

| 能力 | 可用实现 | 许可证 / 成熟度 | 说明与离线 | 引入方式 |
|---|---|---|---|---|
| 策略与审批 | OPA、Kyverno、Cedar | 见 §2.1 | 策略本身不提供"人"的审批体验；审批流需挂在工单/PR/Argo Workflows | 已有平台 |
| 例外登记与到期 | Kyverno PolicyException（内建）；OPA/Gatekeeper 的豁免配置（以官方文档为准） | 随项目 | 无成熟独立开源登记册 → 建议 YAML 登记（owner、理由、到期日、补偿控制）+ CI 检查过期 | 自建 |
| break-glass | OpenBao（MPL-2.0，v2.7.4，12-22） | 强烈建议替代 Vault | 动态凭据、租约到期、审计设备；可离线自托管 | helm |
| 密钥/凭据 | HashiCorp Vault（**BUSL-1.1**，v2.2.3，12-21） | 红线 | 非 OSI；嵌入式 ToB 交付需法务评估；建议 OpenBao | 不选 |
| 远程访问 | Teleport（**AGPL-3.0**，v18.11.10） | 红线 | 网络 copyleft；如仅内部运维用须法务确认 | 不选 |
| Agent 沙箱 | kubernetes-sigs/agent-sandbox（Apache-2.0，v1.0.15，12-23）、gVisor（Apache-2.0）、Firecracker（Apache-2.0，v1.19.0）、bubblewrap（LGPL-2.1，v0.13.1） | 可用 | 默认只读、工具分级、写操作人工审批、爆炸半径、停止条件、全量审计 | helm/运行时 |
| 短时凭据 | SPIRE、OpenBao | 见 §4/§5 | 避免静态长期密钥；离线局点尤需 | helm |

**判断**【判断】：人在环治理最容易被做成"审批按钮"，但没有任何开源工具能替你定义"谁必须签字"。可照搬的是机制：例外必须带 owner 与到期日、到期自动阻断；AI/Agent 不能自证、不能替代具名责任人；break-glass 必须事后必审。这些应落在**策略文件 + 分支保护/准入策略**两层，而不是只写在制度文档里。

## 6. 反馈飞轮

| 项目 | 许可证 | 维护方 | 成熟度 | 用途 | 离线可用性 | 引入方式 |
|---|---|---|---|---|---|---|
| promptfoo | MIT | promptfoo | 0.128.0（12-27） | LLM 评测、红队、CI 断言 | 中：框架本地；模型需本地或外网 | npm（npx） |
| Inspect AI | MIT | UK AISI | 0.3.298（12-28） | Agent/LLM 评测框架，日志可离线保存 | 中：同上 | pip |
| Garak | Apache-2.0 | NVIDIA | v0.18.0（12-22） | LLM 漏洞扫描（越狱、注入等） | 中 | pip |
| PyRIT | MIT | Microsoft（**microsoft/PyRIT**；Azure/PyRIT 已归档） | 提交 12-27 | 生成式 AI 红队 | 中 | pip |
| NeMo Guardrails | Apache-2.0（LICENSE.md SPDX） | NVIDIA | 提交 12-18 | 运行时护栏 | 中：需模型 | pip |
| Llama Guard | 模型权重，**未核实** | Meta | — | 输入/输出安全分类 | 低：需 GPU | 模型权重 |
| OpenAI Evals | MIT | OpenAI | 提交 2026-04-14（低活跃） | 评测框架 | 中 | pip |
| DeepEval | Apache-2.0 | Confident AI | python-v4.2.4（12-27） | LLM 评测/断言 | 中 | pip |
| Ragas | Apache-2.0 | Exploding Gradients | 提交 11-14 | RAG 评测 | 中 | pip |
| Langfuse | MIT | Langfuse | v4.106.0（12-27） | LLM 可观测/评测/数据集 | 高：自托管需 Postgres/ClickHouse/Redis/S3 | docker/helm |
| Arize Phoenix | **Elastic License 2.0** | Arize | arize-phoenix-v23.3.0（12-26） | LLM 可观测/评测 | 高：自托管 | docker |
| OTel GenAI semconv | Apache-2.0 | OpenTelemetry（CNCF 毕业 2026-05-11） | v1.46.0（12-23） | trace/metric 语义约定（含 GenAI/MCP） | 高：规范 | 规范/库 |
| Evidently | Apache-2.0 | Evidently | v0.7.23（09-10） | 数据/模型漂移监控 | 高 | pip |
| NannyML | Apache-2.0 | NannyML | v0.13.1（2025-07-12，低活跃） | 性能估计/漂移 | 高 | pip |
| Piranha | Apache-2.0 | Uber | v0.4.9（10-20） | 自动清理陈旧 Feature Flag/死代码 | 高 | 二进制/库 |

**判断**【判断】：事故→用例的"转化"没有现成开源工具，它是流程：事故复盘必须产出至少一个**可自动运行的失败用例或 eval**，并入 CI；PIRANHA 这类工具只能清理 flag 债务，不能替代转化。离线局点的 LLM 评测必须提前把模型（本地部署）与评测集一起打包，否则评测框架只是空壳。

## 7. 大厂专属开源清单（按公司）

| 公司 | 项目 / 仓库 | 许可证 | 成熟度（2026-12-28） | 核验结论 |
|---|---|---|---|---|
| 腾讯 | TCA（Tencent/CodeAnalysis） | MIT（LICENSE 声明，第三方组件另列） | 最新 release 20240730.2；最后提交 2025-11-03 | **仍在但低活跃**；自托管重，规则需同步 |
| 字节 | Elkeid（bytedance/Elkeid） | 根目录无 LICENSE；子目录 agent/LICENSE 为 Apache-2.0 | 最后提交 2026-04-27 | 许可证不完整，**需法务确认**；组件多 |
| 字节 | Takin（全链路压测） | — | — | **未找到公开仓库**（多个候选路径 404）；不采信 |
| 阿里 | Sentinel | Apache-2.0 | 1.8.10（2026-05-27） | 可用；Java 流控/熔断，适配监管限额与防重 |
| 阿里 | ChaosBlade | Apache-2.0 | blade-ai-v0.7.4（12-25） | 可用；与 Chaos Mesh 二选一 |
| 阿里 | Arthas | Apache-2.0 | 4.3.6（12-28） | 可用；JVM 诊断，默认只读接入 |
| Uber | Piranha | Apache-2.0 | v0.4.9（10-20） | 可用；Flag 清理 |
| Netflix | Kayenta | Apache-2.0 | **已归档**；最后提交 2025-12-20 | **不采用**（归档且低流量无效） |
| Netflix | Spinnaker | Apache-2.0 | spinnaker-release-2026.2.7（12-23） | 活跃但重；不适合多离线局点 |
| Netflix | Polly.js | Apache-2.0 | 最后提交 2025-05-31 | 低活跃；仅 JS HTTP 录制回放 |
| Netflix | Chaos Monkey | Apache-2.0 | v2.1.3（2024-10-03） | 低活跃；被 Chaos Mesh 覆盖 |
| Microsoft | Playwright | Apache-2.0 | v1.66.1（12-27） | 可用；浏览器需离线打包 |
| Microsoft | PyRIT | MIT | microsoft/PyRIT 提交 12-27（Azure/PyRIT 已归档） | 可用（注意仓库迁移） |
| Microsoft | Presidio | MIT | 提交 12-27 | 可用；PII 识别，模型需离线包 |
| Microsoft | Responsible AI Toolbox | MIT | v0.37.0（12-10） | 仪表盘/评估，非硬门禁 |
| Microsoft | promptflow | MIT | promptflow_1.17.1（10-19） | 活跃度下降；仅 LLM 流程编排 |
| AWS | Cedar | Apache-2.0 | v4.16.0（12-22） | 可用；应用内授权/工具授权 |
| AWS | cfn-guard | Apache-2.0 | 3.4.0（12-16） | 仅 CloudFormation；**不适用** |
| Google | Error Prone | Apache-2.0 | v2.54.0（12-28） | 高价值；Java 编译期 |
| Google | CEL（cel-spec） | Apache-2.0 | 提交 12-18；v1.38 文档可达 | 可用；VAP/策略表达式 |
| Google | Truth | Apache-2.0 | v1.4.5（12-28） | 断言库；提升测试可读性 |
| Meta | Jest | MIT | 提交 12-27 | 仅 JS/TS |
| Meta | Buck2 | MIT | 提交 12-28 | 需 monorepo；**不适用多局点** |
| NVIDIA | Garak | Apache-2.0 | v0.18.0（12-22） | 可用；LLM 红队 |
| NVIDIA | NeMo Guardrails | Apache-2.0 | 提交 12-18 | 可用；运行时护栏，需模型 |
| UK AISI | Inspect AI | MIT | 0.3.298（12-28） | 可用；评测框架 |
| CNCF | Keptn | Apache-2.0 | **归档（2025-09-03）**；仓库归档，最后提交 2023-12-21 | **不采用** |
| CNCF | Testkube | **TCL + MIT 混合** | v2.17.0（12-25）；**非 CNCF 项目**（cncf.io 404） | 不采用：非 OSI、TCL 全文未定位 |
| CNCF | OpenFeature / flagd | Apache-2.0 | 孵化（2023-11-21）；flagd v0.20.0（12-24） | 可用；Flag 标准与本地求值 |
| CNCF | Argo CD / Rollouts / Workflows | Apache-2.0 | v3.6.7 / v1.11.0 / v4.1.8（12 月） | 可用；Rollouts 统计金丝雀对低流量无效 |
| CNCF | Flux Flagger | Apache-2.0 | 提交 12-08 | 可用；同上 |
| OWASP | GenAI LLM Top 10 | CC BY-SA 4.0 | 2026 版发布 2026-08-04；活跃仓库 GenAI-Security-Project/GenAI-LLM-Top10 | 可用；旧仓库标注为历史归档 |
| OWASP | ASVS | CC BY-SA 4.0 | 许可证已核实；发布版本未逐一核对 | 可用 |
| OWASP | SAMM | — | 仓库迁至 owaspsamm 组织（旧仓库 README 声明） | 需按新组织核实许可证 |
| OpenSSF | Scorecard | Apache-2.0 | v5.7.0（12-28） | 供应链卫生评分；多数检查需联网，只适合中心 |

## 8. 公开可照搬的实践文档

| 文档 | URL | 许可证（核实） | 用途与限制 |
|---|---|---|---|
| Software Engineering at Google（免费 HTML） | abseil.io/resources/swe-book | **CC BY-NC-ND 4.0** | 官方免费在线；可读可引用，**不得商用再分发/改作** |
| Google Engineering Practices（代码评审指南） | google.github.io/eng-practices | **CC BY 3.0** | 评审标准、small CL、作者/评审者指南 |
| Google SRE Book / Workbook | sre.google/books | 未核实（本次抓取超时） | 官方免费在线（据官网定位）；本轮未取得原文 |
| Testing on the Toilet | testing.googleblog.com | 未核实（本次抓取超时） | 短篇测试实践；未取得原文 |
| Principles of Chaos Engineering | principlesofchaos.org | 未标注（页面未见许可证） | 混沌工程定义与稳态假设，2019-03 版 |
| SLSA 规范 v1.2 | slsa.dev | Community Specification License 1.0 | 供应链等级与 provenance 字段 |
| OWASP ASVS | owasp.org/www-project-application-security-verification-standard/ | CC BY-SA 4.0 | 应用安全验证清单 |
| OWASP GenAI LLM Top 10（2026） | owasp.org → 活跃仓库 | CC BY-SA 4.0 | LLM 风险清单，作为红队覆盖基线 |
| DORA 报告 | dora.dev/research/2025/dora-report/ | **CC BY 4.0**（站点声明） | DORA 指标与 AI 影响证据，可自由引用 |
| CNCF TAG Security 文档 | github.com/cncf/tag-security | 文档 CC BY 4.0；代码 MIT（LICENSE.md 声明） | 云原生安全白皮书/威胁模型 |
| NIST SSDF（SP 800-218） | — | 未核实 | 本次未抓取；作为安全开发基线另行核实 |
| OWASP SAMM | github.com/owaspsamm（新组织） | 未核实 | 软件保障成熟度模型 |

## 9. 引入优先级矩阵

### Tier 1：引入即用（本周可装）

| 名称 | 许可证 | 一句话用途 | 集成成本 | 主要风险 |
|---|---|---|---|---|
| K8s PSA + ValidatingAdmissionPolicy | Apache-2.0（K8s） | 命名空间基线与 CEL 准入，零安装 | 低：标签 + YAML | 策略过严导致发布中断，需先 audit 再 enforce |
| Kyverno | Apache-2.0 | K8s 策略即代码 + PolicyException | 低：helm + YAML | 例外无到期会变成"人人有例外"；策略需 `kyverno test` |
| Trivy + Syft + Grype | Apache-2.0 | 镜像/文件扫描、SBOM、离线漏洞匹配 | 低：CI 加三步 | 漏洞库新鲜度；离线必须随包带 DB 与版本 |
| cosign（key-based） | Apache-2.0 | 镜像签名与验签 | 低到中：CI 签名、准入验签 | keyless 依赖在线；私钥保管与轮换 |
| Semgrep OSS（引擎可用；规则需自建） | LGPL-2.1（引擎）；社区规则为 Semgrep Rules License v1.0 | SAST；**引擎可进 Tier 1，社区规则不得随围栏包/产品分发，需自建规则或采购授权** | 低：pip/docker；规则自建成本中 | 规则分发即违约；误报治理 |
| Error Prone + ArchUnit | Apache-2.0 | 编译期缺陷 + 架构规则 | 低：Maven 依赖/测试 | 仅 Java；规则过严会阻塞构建 |
| jqwik / Hypothesis / fast-check / proptest | EPL-2.0 / MPL-2.0 / MIT / Apache-2.0 | 资金不变量属性测试 | 低：测试依赖 | 性质写错会"假通过"；需变异测试校验 |
| PITest | Apache-2.0 | 变异测试，验证断言有效 | 中：仅对账务核心模块跑 | 全量跑慢；阈值需按模块定 |
| Schemathesis | MIT | OpenAPI 属性/边界测试 | 低 | 需可运行的测试环境与数据隔离 |
| WireMock + Toxiproxy | Apache-2.0 / MIT | 外部依赖桩 + 弱网/断连注入 | 低 | 桩数据要与生产契约同源；场景要断言不变量 |
| OpenBao | MPL-2.0 | 密钥/短时凭据/审计 | 中：helm + 初始化 | 运维成本；不要与 Vault 并存 |
| OTel GenAI semconv | Apache-2.0 | 统一 trace/metric 语义 | 低：规范+库 | 规范演进快，需版本化 |
| promptfoo 或 Inspect AI（仅当有 AI 功能） | MIT | LLM/Agent 评测与回归 | 中：模型与评测集 | 离线需本地模型；不可作唯一放行判据 |

**Tier 1 的取舍逻辑**【判断】：这 13 项都能在**不联网的局点**执行，或能在中心产出可复验证据；全部是"库/单二进制/集群内策略"，没有一项要求新增 SaaS 或商业许可。先装这些，再谈平台。

### Tier 2：需适配

| 名称 | 需要改什么 | 触发条件 | 许可证 |
|---|---|---|---|
| Chaos Mesh / Litmus / ChaosBlade | 搭 staging 或仿真环境；定义稳态不变量与停止条件 | 有可重复的故障演练环境后 | Apache-2.0 |
| Pact | 团队采用消费者驱动流程；pact 文件入库/共享；可选 broker | 微服务与外部接口多、联调成本高时 | MIT（规范） |
| SonarQube Community Build | 仅中心部署；离线升级包；接受社区规则 | 需要统一代码质量看板时 | LGPL-3.0 |
| OpenFeature + flagd | 业务代码接入 SDK；Flag 带 owner/到期元数据 | 需要 dark launch/开关回滚时 | Apache-2.0 |
| Cedar | 业务代码引入授权库；定义策略 | Agent/审批需要应用内细粒度授权 | Apache-2.0 |
| SPIRE + in-toto + SLSA（+slsa-verifier） | 改造构建流水线产出 provenance；部署身份 | 需要"来源可验证"证据时 | Apache-2.0 / CSL 1.0 |
| Rekor / Trillian | 自建透明日志 + 存储运维 | 需要防篡改签名日志、且有运维余力 | Apache-2.0 |
| Doorstop / StrictDoc | 需求流程与 ID 规范；与工单/测试关联 | 需要 RTM 证据时 | LGPL-3.0 / Apache-2.0 |
| Presidio | 日志/遥测脱敏管道；离线模型包 | 涉及 PII 数据流出时 | MIT |
| Arthas | 生产诊断 SOP 与只读权限 | JVM 线上排障 | Apache-2.0 |
| Langfuse / Phoenix | 自托管依赖（PG/ClickHouse/Redis/S3）；数据保留策略 | 有 LLM 功能且需观测时 | MIT / ELv2 |
| Evidently / NannyML | 模型与数据管道接入 | 有 ML 模型时 | Apache-2.0 |
| Garak / PyRIT | 红队剧本与本地模型 | 有 LLM 功能时 | Apache-2.0 / MIT |
| DeepEval / Ragas | RAG/LLM 评测集 | 有 RAG 时 | Apache-2.0 |
| Playwright | 浏览器离线打包；E2E 环境 | 有 Web 前端时 | Apache-2.0 |
| Sentinel | 业务代码接入限流/熔断 | Java 且未用其他韧性库 | Apache-2.0 |
| OpenSSF Scorecard | 仅中心运行 | 依赖治理 | Apache-2.0 |
| Piranha | Flag 清理流水线 | Flag 债务显著时 | Apache-2.0 |
| Argo Rollouts / Flagger | 仅 M-Pesa 级高流量局点；低流量需加业务不变量分析 | 高流量局点 | Apache-2.0 |

### Tier 3：暂不引入

| 名称 | 原因 |
|---|---|
| Keptn | CNCF 2025-09-03 归档，仓库归档 |
| Kayenta | 已归档；统计金丝雀对低流量局点无功效 |
| Spring Cloud Contract | 已归档（spring-attic） |
| Chaos Monkey | 最后提交 2024-10，能力被 Chaos Mesh 覆盖 |
| Spinnaker | 体量重、运维成本高，不适合 10–30 个离线局点 |
| cfn-guard | 只校验 CloudFormation，与 K8s 栈不匹配 |
| CodeQL | CLI 为 GitHub 专有条款、按用户授权、CI 自动化受限；无法作为 ToB 离线组件 |
| Testkube | TCL+MIT 混合、非 OSI 开源；非 CNCF 项目；TCL 条款未定位 |
| Tencent TCA | 发布节奏慢（最新 release 2024-07），平台重；离线规则同步成本高 |
| Teleport | AGPL-3.0 网络 copyleft |
| HashiCorp Vault（1.15+） | BUSL-1.1，非 OSI；ToB 嵌入式交付需法务评估；应评估 OpenBao |
| Arize Phoenix | ELv2（源可用非开源），限制托管服务；随产品分发需法务审查 |
| Grafana | AGPL-3.0；只能作为内部运维面板，不能随产品分发 |
| Buck2 | 依赖 monorepo 与专用构建体系 |
| Jest | 仅 JS/TS；与现有栈无关时不引入 |
| Polly.js | 低活跃；JS 专用 |
| RESTler | 维护慢（最后提交 2026-02）；Schemathesis 更贴合 OpenAPI 现状 |
| Elkeid | 根目录无许可证；组件多 |
| NannyML | 低活跃（2025-07） |
| OpenAI Evals | 低活跃（2026-04）；可用 Inspect AI/promptfoo 替代 |
| Takin | 未找到公开仓库，不能作为候选 |

## 10. 许可证红线（对 ToB 分发到 10–30 局点、含离线场景有风险）

| 项目 | 许可证（核实） | 风险 | 处置建议 |
|---|---|---|---|
| HashiCorp Vault | **BUSL-1.1**（依据 raw `LICENSE` 原文：licensor IBM，Licensed Work 为 Vault 1.15.0+；Additional Use Grant 允许生产使用，但禁止以托管/嵌入式方式向第三方提供与 IBM 付费版竞争的产品） | 非 OSI 开源；ToB 嵌入式交付是否构成"competitive offering"存在不确定性；4 年后才转开源 | 用 OpenBao（MPL-2.0）替代；已有 Vault 需法务评估 |
| Teleport | **AGPL-3.0** | 网络 copyleft；交付/托管可能触发源码义务 | 不进产品；仅内部运维且经法务确认 |
| Grafana | **AGPL-3.0** | 随产品分发/预装 appliance 触发义务 | 仅内部运维面板；不随产品交付 |
| Arize Phoenix | **Elastic License 2.0** | 源可用非 OSI；限制托管服务与规避许可 | 法务审查后再决定；默认不进产品 |
| Testkube | **TCL + MIT 混合** | TCL 条款未定位、非 OSI；社区版/企业版分界 | 不采用 |
| CodeQL CLI | **GitHub CodeQL Terms**（专有，按用户授权） | 自动化/CI 使用受限、私有仓需 GHAS；不可再分发 | 不采用；改用 Semgrep/Error Prone |
| Semgrep Rules | **Semgrep Rules License v1.0** | 仅内部业务使用，不得分发/不得作为服务 | 只留在内部 CI；不要打进交付包 |
| Semgrep 引擎 | LGPL-2.1 | 若随产品分发，需满足 LGPL（源码/可替换链接） | 仅作为独立工具在 CI 使用 |
| SonarQube Community Build | LGPL-3.0 | 社区版可自托管；商业版功能为付费 | 不向客户承诺商业版功能；保留许可证声明 |
| Doorstop | LGPL-3.0 | 链接/分发需 LGPL 合规 | 工具化使用，不嵌入产品 |
| bubblewrap | LGPL-2.1 | 同上 | 作为独立运行时 |
| jqwik | EPL-2.0 | 文件级弱 copyleft | 仅测试依赖，不随产品 |
| Hypothesis / OpenBao | MPL-2.0 | 文件级 copyleft；修改文件须公开 | 作为独立工具/服务，修改需回馈 |
| SLSA 规范 | Community Specification License 1.0 | 规范授权，不是代码许可证 | 可实现/引用；注意署名与专利条款 |
| Software Engineering at Google | **CC BY-NC-ND 4.0** | 非商业、禁止演绎；不得再分发/改编 | 内部学习引用；不要复制进交付文档 |
| OWASP ASVS / LLM Top 10 | CC BY-SA 4.0 | 相同方式共享；改编需 CC BY-SA | 可作检查清单；衍生文档保留许可与署名 |
| DORA / CNCF TAG Security 文档 | CC BY 4.0 | 署名 | 可自由引用（保留署名） |
| Spring Cloud Contract | Apache-2.0 | 许可没问题，但**已归档** | 不引入 |
| 说明 | — | 本次核实项中未发现 SSPL 项目；若引入搜索/文档数据库等其他组件，须单独查 LICENSE | — |

**红线结论**【判断】：对 ToB 交付，真正危险的不是"用了 GPL 库"，而是**把工具打进产品镜像/安装包**。凡是 AGPL/BUSL/ELv2/TCL/专有条款的工具，统一放在"中心构建或内部运维"边界内；局点侧只携带我们自己的策略、规则与证据，避免把第三方许可义务转嫁给客户或触发再分发。

## 11. 前 30 天引入路径

**原则**：先小闭环、再扩面；每项都有 owner、可执行判据与验收证据。以下"本周可装"均可在无外网环境运行，模型/库版本随围栏包固定。

| 时间 | 装什么 / 配什么 | 谁验证 | 验收标准（硬判据） |
|---|---|---|---|
| D0–D2 | 盘点：K8s 命名空间/镜像清单、账务核心模块、现有 CI 门禁与测试；确定 Kyverno 或 OPA 二选一；定义围栏包目录与证据清单 JSON（SBOM、扫描、测试、变异、签名、哈希） | 平台负责人 + QE 负责人 | 清单落库；围栏包 schema v0 评审通过 |
| D3–D7 | PSA（先 audit 后 enforce）+ VAP：禁止 privileged/宿主路径/无资源限制/非白名单镜像；Kyverno 基线策略 + `kyverno test` 进 CI；例外 YAML（owner/到期/补偿控制） | 平台/SRE | 测试集群 100% 违规部署被阻断或记录；例外清单有到期检查 |
| D5–D10 | Trivy（镜像+文件系统）+ Syft（CycloneDX SBOM）+ Grype；自托管 Trivy OCI DB 快照；cosign key-based 签名与准入验签 | 安全 + 平台 | 发布镜像 100% 有 SBOM 与签名；Critical 漏洞阻断或有到期豁免；离线镜像可完成扫描 |
| D8–D14 | Semgrep OSS（**自建规则集，不使用/不打包社区规则**）+ Error Prone + ArchUnit（替代 dependency-cruiser 若为 JS）；规则/依赖随围栏包 | 开发负责人 + QE | 新代码不得新增阻断级问题；规则包有版本与哈希；围栏包中不含 Semgrep 社区规则文件 |
| D10–D18 | 账务核心属性测试（jqwik/Hypothesis 等）：借贷守恒、幂等去重、舍入残差、冲正不变量；PITest 只跑账务模块，设初始变异阈值并记录趋势 | 账务 owner + QE（独立于开发） | 属性测试在 CI 稳定通过且 < 5 分钟；变异得分有基线；有意注入缺陷能被杀 |
| D15–D22 | Schemathesis 跑 OpenAPI；WireMock 模拟银行/电信/聚合器；Toxiproxy 注入超时/断连；按 M-Pesa 事故史新增用例：重复入账（2024-02）、半完成交易（2009-08）、DB 切换（2018-12）、出站通道失效（2017-04） | QE + SRE | 至少 4 个事故场景可自动复现并被拦截；不变量断言失败即阻断 |
| D20–D26 | 证据链：构建产出 provenance/签名清单；slsa-verifier 或 cosign 离线验；打包"围栏包"（策略、规则、DB 快照、证据、哈希清单）；制定离线同步方式（人工摆渡/mTLS 中继） | 平台 + 安全 | 一个隔离测试局点仅凭围栏包完成安装/验签/扫描，全程无外网；哈希校验一致 |
| D24–D30 | 人在环：例外登记与到期报表；break-glass 流程演练；OpenBao 托管签名密钥（如尚未有）；事故→回归用例转化模板；AI 评审（如有）接入但仅作建议 | 质量负责人 + 合规 | 例外 100% 有 owner 与到期日；break-glass 演练留存审计；至少 5 个历史事故转为自动用例 |

**独立性要求**【判断】：验收用例与门禁配置由 QE/平台在**独立仓库与独立账号**维护，开发不能自行修改门禁阈值；AI 生成的测试必须经过"可构建、稳定通过、提升覆盖/变异杀伤"过滤后才能进入门禁。

## 12. 对 MobileMoney 钱包的直接启示

### 可直接采用

| 机制 | 解决什么风险 | 七阶段 | 需要什么证据 |
|---|---|---|---|
| PSA + VAP + Kyverno 基线 | 配置漂移、特权容器、未签名镜像 | 发布/运行 | 策略版本、准入审计日志、例外清单 |
| Trivy+Syft+cosign+slsa-verifier | 供应链投毒、已知漏洞、来源不明 | 开发/发布 | SBOM、扫描报告、签名、provenance |
| Semgrep + Error Prone + ArchUnit | 代码缺陷、架构越权依赖 | 开发 | 扫描结果、规则版本、架构测试报告 |
| 属性测试 + PITest | 账务算术/幂等/冲正错误；空断言假通过 | 测试 | 性质列表、变异得分、失败复现用例 |
| Schemathesis + WireMock + Toxiproxy | 接口契约、外部依赖、弱网/断连 | 测试 | 契约、故障注入脚本、不变量断言结果 |
| 例外登记（owner+到期）与 break-glass 审计 | 例外失控、越权操作 | 发布/运行/复盘 | 例外台账、审计日志、到期阻断记录 |
| OTel GenAI semconv + Inspect/promptfoo（有 AI 时） | 评测不可复现、Agent 回归 | 测试/运行/复盘 | 评测集版本、trace、评分记录 |

### 需裁剪

| 机制 | 裁剪原因 |
|---|---|
| 统计金丝雀（Argo Rollouts/Flagger/Kayenta） | 低流量局点无统计功效；只在 M-Pesa 级局点保留，并叠加业务不变量分析 |
| Pact 契约测试 | 需团队流程改造；先从资金/清算两个最关键接口试点，不铺全网 |
| Rekor/Trillian | 运维重；第一年用哈希链 + WORM + 双人复核 |
| Langfuse/Phoenix | 依赖多、数据驻留敏感；仅在确有 LLM 功能的局点自托管 |
| 需求追踪（Doorstop/StrictDoc） | 与现有工单系统并行会双轨；先做"需求 ID → 测试/门禁"单向映射 |
| SonarQube | 仅在中心；不向局点分发；避免商业版插件依赖 |

### 暂不采用

| 机制 | 原因 |
|---|---|
| Keptn / Kayenta / Spring Cloud Contract | 已归档，无维护 |
| Testkube、Teleport、Vault、Phoenix | 许可证/分发风险（见 §10） |
| CodeQL | 专有 CLI、离线与再分发受限 |
| Spinnaker、Buck2、cfn-guard | 与 10–30 个离线局点、K8s 栈不匹配 |
| Takin | 未找到公开仓库 |
| LLM 作为资金路径门禁 | 概率性判断不可单独放行；只能作建议或辅助生成测试 |

## 13. 待核实 / 开放问题

1. **Takin**：GitHub 多个候选路径 404，未找到公开仓库；需确认是否有其他托管地址或已停止开源。
2. **Testkube TCL 全文**：仓库 LICENSE 仅声明"TCL + MIT"，未定位 TCL 条款文件；需法务确认社区版边界。
3. **Elkeid 根许可证**：根目录无 LICENSE，仅组件级 LICENSE；整体使用许可需确认。
4. **Llama Guard 许可证**：模型权重许可未抓取核实；不要按 OSI 开源对待。
5. **OpenFeature spec** 最新 release 标签解析异常（v0.1.0），以主分支与 flagd v0.20.0 为准。
6. **Google SRE Book / Testing on the Toilet** 本次抓取超时，免费在线版未逐页核实。
7. **NIST SSDF、OWASP SAMM 新组织**许可证未抓取。
8. **Grafana/Teleport 边界**：若仅作为内部运维工具、不随产品分发，是否触发 AGPL 需按交付形态由法务判定。
9. **cosign 离线签名/验签流程**：key-based 模式不依赖 Fulcio/Rekor 的官方原文本次未抓到，需在试点局点实测。
10. **Gatekeeper 的 CNCF 阶段**：本次未取得其独立项目页（OPA 已核实为毕业），暂不单独标注。
11. **语言栈**：本清单默认 Java/Kotlin 为主（【假设】）；若实际以 Python/Go 为主，需替换 §2–§3 的对应实现。
12. **离线围栏包的更新频率**：漏洞库/规则库按周还是按月同步、谁批准、如何回滚，需与 SRE 和合规共同定。
13. **Vault LICENSE 取证口径**：本稿依据 `raw.githubusercontent.com/hashicorp/vault/main/LICENSE` 原文（2026-12-28 抓取，含 IBM 的 Additional Use Grant 全文）；lead 侧抓 `LICENSE.md` 为 404。法务正式审查时建议以对应 release tag 的 LICENSE 文件为准。

## 来源

- [OPA 仓库](https://github.com/open-policy-agent/opa) ｜ [OPA LICENSE](https://github.com/open-policy-agent/opa/blob/main/LICENSE) —— 代码仓库/许可证原文
- [Gatekeeper](https://github.com/open-policy-agent/gatekeeper) —— 代码仓库
- [Kyverno](https://github.com/kyverno/kyverno) ｜ [CNCF Kyverno 项目页](https://www.cncf.io/projects/kyverno/) —— 仓库/基金会项目页
- [CNCF OPA 项目页](https://www.cncf.io/projects/open-policy-agent/) ｜ [CNCF OpenTelemetry](https://www.cncf.io/projects/opentelemetry/) ｜ [CNCF Keptn](https://www.cncf.io/projects/keptn/) ｜ [CNCF Chaos Mesh](https://www.cncf.io/projects/chaosmesh/) ｜ [CNCF Litmus](https://www.cncf.io/projects/litmus/) ｜ [CNCF Tekton](https://www.cncf.io/projects/tekton/) ｜ [CNCF Falco](https://www.cncf.io/projects/falco/) ｜ [CNCF in-toto](https://www.cncf.io/projects/in-toto/) ｜ [CNCF SPIRE](https://www.cncf.io/projects/spire/) ｜ [CNCF Argo](https://www.cncf.io/projects/argo/) ｜ [CNCF OpenFeature](https://www.cncf.io/projects/openfeature/) —— 基金会项目页
- [Kubernetes ValidatingAdmissionPolicy 文档](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/) ｜ [Pod Security Admission 文档](https://kubernetes.io/docs/concepts/security/pod-security-admission/) —— 官方文档
- [Cedar](https://github.com/cedar-policy/cedar) ｜ [cfn-guard](https://github.com/aws-cloudformation/cloudformation-guard) —— 代码仓库
- [Tekton Pipeline](https://github.com/tektoncd/pipeline) ｜ [Error Prone](https://github.com/google/error-prone) ｜ [Semgrep](https://github.com/semgrep/semgrep) ｜ [Semgrep Rules License](https://semgrep.dev/legal/rules-license) ｜ [SonarQube](https://github.com/SonarSource/sonarqube) ｜ [CodeQL 仓库](https://github.com/github/codeql) ｜ [CodeQL CLI LICENSE](https://github.com/github/codeql-cli-binaries/blob/main/LICENSE.md) —— 仓库/许可证原文
- [ArchUnit](https://github.com/TNG/ArchUnit) ｜ [dependency-cruiser](https://github.com/sverweij/dependency-cruiser) —— 代码仓库
- [jqwik](https://github.com/jqwik-team/jqwik) ｜ [Hypothesis](https://github.com/HypothesisWorks/hypothesis) ｜ [fast-check](https://github.com/dubzzz/fast-check) ｜ [proptest](https://github.com/proptest-rs/proptest) ｜ [QuickCheck](https://github.com/nick8325/quickcheck) —— 代码仓库
- [PITest](https://github.com/hcoles/pitest) ｜ [Stryker JS](https://github.com/stryker-mutator/stryker-js) ｜ [mutmut](https://github.com/boxed/mutmut) ｜ [cargo-mutants](https://github.com/sourcefrog/cargo-mutants) —— 代码仓库
- [Pact 规范](https://github.com/pact-foundation/pact-specification) ｜ [Spring Cloud Contract（已归档）](https://github.com/spring-cloud/spring-cloud-contract) ｜ [WireMock](https://github.com/wiremock/wiremock) ｜ [Schemathesis](https://github.com/schemathesis/schemathesis) ｜ [RESTler](https://github.com/microsoft/restler-fuzzer) —— 代码仓库
- [Chaos Mesh](https://github.com/chaos-mesh/chaos-mesh) ｜ [LitmusChaos](https://github.com/litmuschaos/litmus) ｜ [ChaosBlade](https://github.com/chaosblade-io/chaosblade) ｜ [Toxiproxy](https://github.com/Shopify/toxiproxy) ｜ [Chaos Monkey](https://github.com/Netflix/chaosmonkey) —— 代码仓库
- [claude-code-action](https://github.com/anthropics/claude-code-action) ｜ [OpenHands](https://github.com/All-Hands-AI/OpenHands) ｜ [Codex](https://github.com/openai/codex) ｜ [SWE-bench](https://github.com/princeton-nlp/SWE-bench) —— 代码仓库
- [Syft](https://github.com/anchore/syft) ｜ [Trivy](https://github.com/aquasecurity/trivy) ｜ [Grype](https://github.com/anchore/grype) ｜ [Trivy 离线/air-gap 文档](https://trivy.dev/latest/docs/advanced/air-gap/) ｜ [CycloneDX CLI](https://github.com/CycloneDX/cyclonedx-cli) ｜ [sbom-tool](https://github.com/microsoft/sbom-tool) —— 仓库/官方文档
- [cosign](https://github.com/sigstore/cosign) ｜ [policy-controller](https://github.com/sigstore/policy-controller) ｜ [SLSA 规范](https://slsa.dev/) ｜ [slsa-framework/slsa](https://github.com/slsa-framework/slsa) ｜ [slsa-verifier](https://github.com/slsa-framework/slsa-verifier) ｜ [in-toto](https://github.com/in-toto/in-toto) ｜ [SPIRE](https://github.com/spiffe/spire) ｜ [python-tuf](https://github.com/theupdateframework/python-tuf) ｜ [Rekor](https://github.com/sigstore/rekor) ｜ [Trillian](https://github.com/google/trillian) —— 仓库/规范
- [Doorstop](https://github.com/doorstop-dev/doorstop) ｜ [StrictDoc](https://github.com/strictdoc-project/strictdoc) —— 代码仓库
- [OpenBao](https://github.com/openbao/openbao) ｜ [Vault LICENSE](https://github.com/hashicorp/vault/blob/main/LICENSE) ｜ [Teleport](https://github.com/gravitational/teleport) —— 仓库/许可证原文
- [agent-sandbox](https://github.com/kubernetes-sigs/agent-sandbox) ｜ [gVisor](https://github.com/google/gvisor) ｜ [Firecracker](https://github.com/firecracker-microvm/firecracker) ｜ [bubblewrap](https://github.com/containers/bubblewrap) —— 代码仓库
- [promptfoo](https://github.com/promptfoo/promptfoo) ｜ [Inspect AI](https://github.com/UKGovernmentBEIS/inspect_ai) ｜ [Garak](https://github.com/NVIDIA/garak) ｜ [PyRIT](https://github.com/microsoft/PyRIT) ｜ [NeMo Guardrails](https://github.com/NVIDIA/NeMo-Guardrails) ｜ [OpenAI Evals](https://github.com/openai/evals) ｜ [DeepEval](https://github.com/confident-ai/deepeval) ｜ [Ragas](https://github.com/explodinggradients/ragas) —— 代码仓库
- [Langfuse](https://github.com/langfuse/langfuse) ｜ [Arize Phoenix](https://github.com/Arize-ai/phoenix) ｜ [OTel semantic-conventions](https://github.com/open-telemetry/semantic-conventions) ｜ [Evidently](https://github.com/evidentlyai/evidently) ｜ [NannyML](https://github.com/NannyML/nannyml) —— 代码仓库
- [Tencent TCA](https://github.com/Tencent/CodeAnalysis) ｜ [TCA LICENSE](https://github.com/Tencent/CodeAnalysis/blob/main/LICENSE.txt) —— 仓库/许可证原文
- [Elkeid](https://github.com/bytedance/Elkeid) ｜ [Netflix Kayenta](https://github.com/Netflix/kayenta) ｜ [Spinnaker](https://github.com/spinnaker/spinnaker) ｜ [Polly.js](https://github.com/Netflix/pollyjs) —— 代码仓库
- [Piranha](https://github.com/uber/piranha) ｜ [Sentinel](https://github.com/alibaba/Sentinel) ｜ [Arthas](https://github.com/alibaba/arthas) —— 代码仓库
- [Playwright](https://github.com/microsoft/playwright) ｜ [Presidio](https://github.com/microsoft/presidio) ｜ [Responsible AI Toolbox](https://github.com/microsoft/responsible-ai-toolbox) ｜ [promptflow](https://github.com/microsoft/promptflow) —— 代码仓库
- [CEL spec](https://github.com/google/cel-spec) ｜ [Truth](https://github.com/google/truth) ｜ [Jest](https://github.com/facebook/jest) ｜ [Buck2](https://github.com/facebook/buck2) —— 代码仓库
- [Keptn](https://github.com/keptn/keptn) ｜ [Testkube](https://github.com/kubeshop/testkube) ｜ [Testkube LICENSE](https://github.com/kubeshop/testkube/blob/main/LICENSE) —— 仓库/许可证原文
- [OpenFeature spec](https://github.com/open-feature/spec) ｜ [flagd](https://github.com/open-feature/flagd) ｜ [Argo Rollouts](https://github.com/argoproj/argo-rollouts) ｜ [Flagger](https://github.com/fluxcd/flagger) —— 代码仓库
- [OWASP LLM Top 10 仓库](https://github.com/OWASP/www-project-top-10-for-large-language-model-applications) ｜ [OWASP ASVS](https://github.com/OWASP/ASVS) ｜ [OWASP ASVS LICENSE](https://github.com/OWASP/ASVS/blob/main/LICENSE.md) ｜ [OWASP SAMM 旧仓库](https://github.com/OWASP/samm) —— 项目仓库/许可证
- [Software Engineering at Google（免费 HTML）](https://abseil.io/resources/swe-book) ｜ [Google Engineering Practices](https://google.github.io/eng-practices/) ｜ [eng-practices LICENSE](https://github.com/google/eng-practices/blob/main/LICENSE) —— 官方免费书籍/指南
- [DORA 2025 报告](https://dora.dev/research/2025/dora-report/) ｜ [CNCF TAG Security](https://github.com/cncf/tag-security) ｜ [CNCF TAG Security LICENSE](https://github.com/cncf/tag-security/blob/main/LICENSE.md) —— 官方报告/文档
- [OpenSSF Scorecard](https://github.com/ossf/scorecard) ｜ [Grafana](https://github.com/grafana/grafana) —— 代码仓库
- [Principles of Chaos Engineering](https://principlesofchaos.org/) —— 公开网页
- Lead 核实事实：[GSMA 认证原则](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf)、[Safaricom FY26 业绩册](https://www.safaricom.co.ke/images/Downloads/FY26-Earnings-Booklet-2026-7th-May-2026.pdf)、[Anthropic 代码评审](https://claude.dev/blog/solving-code-review-at-anthropic/)（经 `00-lead-verified-facts.md` 引用）
