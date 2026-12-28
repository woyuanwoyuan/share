# MM-05 云原生多局点交付质量围栏：一套平台、N 个局点、M 个版本、受限网络
> 调研线：MM-05 云原生多局点交付 ｜ 日期：2026-12-28 ｜ 状态：调研稿
>
> 标注约定：【事实】有 URL 的公开事实；【归纳】对公开案例的归纳；【判断】作者建议；【假设】章程第 5 节未知项。通用云原生内容（SBOM/SLSA、Kyverno/Falco、OTel、AgentOps 护栏）已见主报告第 6 章与 `research/03-cloud-native.md`，本文只写“多局点 / 多版本 / 受限网络”带来的增量。

## 0. 一页摘要

1. 【事实】Kubernetes 只维护最近 3 个小版本、每个版本约 1 年补丁支持，`kube-apiserver` 升级不可跳小版本 [K8s 版本偏差策略](https://kubernetes.io/releases/version-skew-policy/)。M 个版本并存的宽度首先受上游支持窗口约束，版本矩阵的目标是“在窗口内收敛”，不是“想并存多久”。
2. 【事实】GitOps 控制面正在从“中心推”转向“局点拉”：`argocd-agent` 让局点侧主动连回中心，并提供面向隔离网的自治模式 [argocd-agent](https://github.com/argoproj-labs/argocd-agent)；Argo CD 的同步窗口（Sync Windows）可按集群、按时区配置允许或禁止同步 [Sync Windows](https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/)，跨时区维护窗口有现成原语。
3. 【事实】离线场景的信任链可以不断：cosign 隔网验证只需随包携带 Sigstore 信任根与签名 [Chainguard 文档](https://www.chainguard.dev/docs/open-source/sigstore/cosign/verifying-in-air-gapped-environments.md)；但通用复制工具会丢签名，Trivy 漏洞库、Falco 规则、Kyverno 的 TUF 元数据都要当作“数据制品”随包搬运。
4. 【归纳】数据库变更采用扩展-收缩（expand-contract）、消息 Schema 保持向后兼容、升级前预检废弃 API，是滚动升级与回退成立的前提；否则“回滚”只对无状态层成立。
5. 【判断】资金业务的发布门禁必须以交易成功率、对账差异率等业务指标为准，技术指标只是前哨；发布按局点分级推进，每个局点保留可回退窗口。
6. 【事实】据律所对肯尼亚央行审慎指引的梳理，PG14 要求年度业务影响分析（含 RTO/RPO）、至少年度测试、BCP 启动后 24 小时内向央行报告 [Bowmans](https://bowmanslaw.com/country/kenya-stamford-corporate-services-llp/)。灾备证据应是演练实测值，不是架构图。
7. 【判断】AI 作为运维操作者（AI as Operator）在多局点下的合理形态是“局点内只读、中心侧诊断、写操作走白名单与人工审批”，断网时降级为局点本地 Runbook。

## 1. 交付形态与风险地图

【假设】下表为技术栈与运维形态的假设，若与实际不符需相应调整。

| 维度 | 假设 | 衍生风险 |
|---|---|---|
| 网络 | 局点在客户数据中心或本地云，仅经审批出口可达供应商 | 在线校验失败、漏洞库与规则过期、告警与证据回传中断 |
| 版本 | 同一时刻多个局点运行不同版本 | 局点间接口、数据、消息不兼容；修复需多版本回溯 |
| 运维 | 远程为主、关键局点驻场 | 手工热修绕过 GitOps，产生配置漂移（Configuration Drift） |
| 业务 | 7×24 资金业务 | 维护窗口稀缺；一次坏发布即资损与声誉事件 |
| 监管 | 各国监管要求不同 | 数据驻留、变更留痕、灾备演练证据的标准不一致 |

【判断】多局点围栏的本质，是把“单集群围栏”改造成三件事：**可搬运的证据包**（制品、签名、SBOM、策略、规则随包走）、**局点本地可执行的门禁**（不依赖中心在线）、**中心可见的偏差**（版本、漂移、健康度汇聚）。

## 2. 多局点交付模式

| 主题 | 做法 | 依据 / 工具 |
|---|---|---|
| 控制面拓扑 | 中心式 Argo CD 要求中心能直连各局点 API Server；`argocd-agent` 改为局点侧代理主动连回中心（拉模型，Pull Model），mTLS 通信，控制面不暴露集群内部；分“托管模式”与“自治模式”（局点自行 GitOps，中心只做观测），可按局点混用 | 【事实】[argocd-agent](https://github.com/argoproj-labs/argocd-agent)、[Akuity 架构对比](https://akuity.io/blog/argo-cd-architectures-explained)；【待核实】项目仍在 argoproj-labs，成熟度需评估 |
| 期望状态的唯一来源 | 一个“局点清单”仓库 + 每个局点的覆盖层（Overlay），由 ApplicationSet 按集群生成应用；镜像一律按摘要（digest）引用，局点差异只允许出现在配置层 | 【事实】ApplicationSet 集群生成器按集群 Secret 的标签选择目标，可按集群的 Kubernetes 版本标签筛选，并按集群标签传入不同的版本值（如预生产用 HEAD、生产用 stable 分支）[Cluster Generator](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-Cluster/)；【判断】清单化是防漂移前提，也是“按局点分级投放版本”的原语 |
| 配置漂移检测 | 以 Git 期望状态与实际状态的偏差（OutOfSync）作为漂移信号；Zarf 这类离线打包工具会用变更式准入 webhook 改写镜像地址，需在差异策略中排除这类已知改写 | 【事实】[Zarf init 包](https://docs.zarf.dev/ref/init-package/)；【判断】任何手工热修必须回写 Git 并关联工单，否则视为漂移事件 |
| 局点分级 | 沙箱局点（供应商自有，全量自动化）→ 准生产局点（客户侧、可跑混沌与压测）→ 金丝雀生产局点（低风险客户）→ 核心生产局点（如 M-Pesa） | 【判断】分级决定自动化程度与人工介入点 |
| 变更留痕 | Argo CD 只能回答“同步了什么、何时同步”，回答不了“谁批准”；批准证据在 Git 提供方的 PR 评审、CODEOWNERS 与签名提交里，需与同步事件、K8s 审计日志关联成一条链 | 【事实，厂商博客】[Qovery](https://www.qovery.com/blog/argocd-multi-cluster-audit-trail-rbac-who-approved-deploy) |

## 3. 版本矩阵与升级门禁

| 层 | 兼容性约束 | 门禁 | 证据 |
|---|---|---|---|
| Kubernetes | 维护最近 3 个小版本；`kubelet` 可落后 `kube-apiserver` 最多 3 个小版本；HA 集群内 `kube-apiserver` 版本差不超过 1；升级不可跳小版本，先控制面后节点 | 升级路径逐小版本规划；升级前检查废弃 API | 【事实】[版本偏差策略](https://kubernetes.io/releases/version-skew-policy/)；[kubent](https://github.com/doitintl/kube-no-trouble) 用于升级前发现已废弃 API |
| 服务接口 | 新版本必须容忍相邻旧版本的请求与响应（N-1 兼容） | 契约测试；废弃 API 的调用方清单 | 【判断】兼容性测试报告 |
| 数据库 | 模式变更采用扩展-收缩（Expand-Contract，又称并行变更）：先加不破坏旧代码的结构，再切代码，最后清理 | 禁止重命名、删列与代码同版本发布；迁移脚本单独评审 | 【事实】[PGConf EU 2024 幻灯片](https://www.postgresql.eu/events/pgconfeu2024/sessions/session/5871/slides/556/Postgres%20schema%20migrations%20using%20expand_contract%20-%20PGConf%20EU%202024.pdf)；【判断】门禁规则 |
| 消息 | Schema Registry 默认向后兼容（BACKWARD，新消费者可读上一版消息）；多版本局点并存需 BACKWARD_TRANSITIVE | 注册时兼容性校验；淘汰策略 | 【事实】[Confluent 兼容性文档](https://docs.confluent.io/cloud/current/sr/fundamentals/schema-evolution.html) |
| 版本矩阵 | 【判断】不做 N×M 全组合，只测“受支持版本对”：同时支持最新版与上一版，并保证新版可读上一版数据与消息 | 版本支持策略文档；成对兼容矩阵结果 | 兼容矩阵报告 |

【判断】“自动回退”应分层表述：无状态应用可自动回退；有状态数据只能前滚（Forward-only），因此数据变更必须是“可回退代码 + 可共存结构”。

## 4. 发布安全

| 主题 | 实践 | 依据 |
|---|---|---|
| 渐进式交付 | Argo Rollouts / Flagger 按指标分析推进或中止，详见 `research/03-cloud-native.md` | 【事实】[Argo Rollouts 分析](https://argoproj.github.io/argo-rollouts/features/analysis/) |
| 业务指标门禁 | 【判断】技术指标（错误率、时延）作前哨；资金类指标作最终裁决：交易成功率、对账差异率、余额不平条数、冲正率 | 判断 |
| 维护窗口 | Sync Windows 支持 allow/deny 两种窗口、cron 调度、按时长生效，可按应用、命名空间、集群选择并指定 `timeZone`；deny 优先于 allow；可允许手工同步越窗 | 【事实】[Sync Windows](https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/) |
| 跨时区策略 | 【判断】每个局点按本地时区定义窗口；核心局点月末、发薪日等业务高峰设 deny；紧急修复走带审批的手工同步 | 判断 |
| 变更分级 | 【判断】标准变更（预审批、自动）、正常变更（四眼原则：提单人≠批准人，CODEOWNERS 强制评审）、紧急变更（先执行后补记录，限时补审） | 判断，参照上节 Qovery 对审计链的说明 |
| 错误预算 | 预算耗尽则冻结非必要变更，只放行紧急修复（据对 Google SRE 错误预算政策的转述）；告警采用多窗口、多燃烧率（Multi-window, Multi-burn-rate） | 【转述】[工程手册](https://github.com/handbook-academy/engineering-handbook/blob/730007f6f254b2e180c952069f4a7cfd4d89a168/content/hld/part-6-reliability-and-operations/01-sli-slo-sla-error-budgets.md)；【事实】[CloudWatch SLO 多窗口告警](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-ServiceLevelObjectives.html) |

## 5. 策略即代码、运行时安全与供应链（多局点增量）

| 能力 | 多局点要点 | 离线裁剪与已知问题 |
|---|---|---|
| 准入策略 | 策略库随平台版本发布，所有局点同一基线；站点例外须带负责人与到期日 | 【事实】Kyverno 在隔离网下用 cosign 做镜像签名校验曾因 TUF 联网失败，相关议题 2026-03 提出、2026-07 关闭 [#15690](https://github.com/kyverno/kyverno/issues/15690)；证明（Attestation）路径的同类缺陷 2026-08 仍有报告 [#17109](https://github.com/kyverno/kyverno/issues/17109) |
| Pod 安全标准、网络策略、mTLS | 见主报告 6.4，无多局点差异 | 无 |
| 密钥管理 | 中心统一签发、局点本地保管；跨站点复制属 Vault 企业版能力 | 【事实】[Vault 多集群架构](https://developer.hashicorp.com/vault/tutorials/day-one-raft/multi-cluster-architecture)；【判断】离线局点用本地 Vault/KMS，每站独立密钥，中心只保留托管记录 |
| 运行时检测 | Falco 规则随包分发 | 【事实】私网安装曾因初始化容器需联网取规则而受阻 [#544](https://github.com/falcosecurity/charts/issues/544)；【判断】规则纳入版本化制品 |
| SBOM / SLSA / Sigstore | 构建侧完成签名与证明，局点侧只做验证 | 【事实】见第 9 节 |
| 漏洞扫描 | 局点侧用本地库复扫，发现“入库后新披露”的漏洞 | 【事实】Trivy 漏洞库以 OCI 镜像形式经 GHCR 分发，隔离网下需自行搬运更新 [Trivy](https://trivy.dev/docs/latest/advanced/air-gap/) |

## 6. 性能、韧性与灾备

| 主题 | 公开实践 | 对钱包的裁剪（判断） |
|---|---|---|
| 全链路压测 | 阿里云 PTS 要求压测保持“同环境、同用户规模、同业务场景、同流量来源” [PTS](https://www.alibabacloud.com/help/en/pts/performance-test-pts-3-0/product-overview/core-elements-of-online-business-stress-testing)；影子表把压测写入改道到影子表，避免污染真实表 [专利 CN112615759B](http://patentimages.storage.googleapis.com/67/d4/e3/6e5b807eb0a6ca/CN112615759B.pdf) | 压测流量须带染色标并隔离外部真实通道（运营商、银行、卡组织），不得触达真实清算；生产压测优先在准生产局点做等容量验证 |
| 混沌工程 | Chaos Mesh 通过受保护命名空间、准入 webhook 与 RBAC 限制实验范围；Dashboard 默认无鉴权需开启安全模式（据腾讯云开发者文章转述）[转述](https://cloud.tencent.com.cn/developer/article/2616594) | 生产混沌只在沙箱/准生产局点；停止条件绑定资金类指标；核心局点只做只读故障演练 |
| 灾备演练 | Google 每年举行全公司、多日的灾备演练（DiRT），要求事先评审并批准回滚计划，并故意阻断关键人员参与 [Google 云合规指南](https://services.google.com/fh/files/misc/google_cloud_user_guide_to_qcb_cloud_computing_regulation.pdf)；GSMA 移动货币 API 安全指南要求备份、恢复与回滚计划及关键指标持续监控 [GSMA](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2022/03/GSMA-Mobile-Money-API-Security-Design-and-Implementation-Guidelines1.8.pdf) | 每局点每年至少一次切换演练，记录实测 RTO/RPO 与数据一致性校验；账务数据以“总账平衡”作为恢复完成判据 |
| 监管要求 | 肯尼亚 CBK PG14：董事会批准的 BCM 政策、含 RTO/RPO 的年度业务影响分析、至少年度测试、BCP 启动 24 小时内上报（据律所梳理）[Bowmans](https://bowmanslaw.com/country/kenya-stamford-corporate-services-llp/)；Kenya Cloud Policy 2025 于 2025 年 5 月发布实施指南 [Chambers](https://chambers.com/practice-guides/guides/cloud-computing/kenya/trends-and-developments) | 演练报告按“可提交监管”的格式归档 |

## 7. 可观测性与 AI 运维

| 主题 | 要点 | 依据 |
|---|---|---|
| 遥测架构 | 每个局点部署 OTel Collector 网关，代理经网关出口；官方文档明确该模式适用于“受限网络中仅特定出口可访问外部后端”的场景，网关承担重试与凭据管理 | 【事实】[OTel agent-to-gateway](https://opentelemetry.io/docs/collector/deploy/other/agent-to-gateway/) |
| 断网降级 | 【判断】网关本地持久化缓冲并降采样；恢复后补传；核心 SLI 在局点本地可见，不依赖中心 | 判断 |
| SLO 与告警 | 以用户可感知症状与预算燃烧率告警；每局点独立计算预算，中心看分布 | 见第 4 节 |
| 跨时区值班 | 【判断】“跟随太阳”（Follow-the-sun）值班 + 局点驻场人员作为“手”，驻场只按 Runbook 执行经审批的动作 | 判断 |
| AI 作为操作者 | 【判断】最小权限、默认只读、动作白名单、写操作人工审批、每步可回滚、全量审计、断网降级 | 判断，延续主报告 6.7 |
| AI 与稳定性 | DORA 称 AI 提升吞吐，但“基础不牢时常以稳定性为代价”（相关性结论，非因果） | 【事实】[DORA 2025 回顾](https://dora.dev/insights/dora-2025-year-in-review/) |

## 8. 局点质量看板的度量

| 维度 | 指标 | 数据来源 |
|---|---|---|
| 可用性 | 交易类 SLI 达成率、错误预算剩余 | 局点 Prometheus / SLO 平台 |
| 资金正确性 | 对账差异率、余额不平条数、冲正率 | 账务与对账系统 |
| 版本健康 | 落后最新版本的发布数、距上游支持窗口到期的天数 | 制品库 + 局点清单 |
| 变更 | 发布频率、变更失败率、回滚率、紧急变更占比 | GitOps 同步记录 + 事故记录 |
| 漂移 | 漂移次数、未回写 Git 的热修数 | GitOps 状态 + 审计日志 |
| 安全 | 高危漏洞修复时长、签名与 SBOM 覆盖率 | 扫描报告、准入日志 |
| 韧性 | 演练实测 RTO/RPO 与目标之比 | 演练报告 |
| 证据完整度 | 该局点每次发布“签名、SBOM、策略报告、预检结果”四件齐全的比例 | 证据包 |

## 9. 总表：风险 → 门禁 → 阶段 → 证据 → 工具 → 离线裁剪

| 风险 | 门禁 / 实践 | 所在阶段 | 需要的证据 | 代表工具 | 离线 / 受限网络下的裁剪 |
|---|---|---|---|---|---|
| 局点版本越出上游支持窗口 | 版本支持策略；升级路径逐小版本 | 发布 | 版本矩阵、升级路径记录 | K8s 版本偏差策略、kubent | 离线包按小版本成套准备 |
| 升级后旧 API 调用失效 | 升级前预检废弃 API | 发布 | 预检报告 | kubent | 预检工具随包，本地执行 |
| 数据库变更使回退失效 | 扩展-收缩；迁移与代码分版发布 | 开发 / 发布 | 迁移脚本评审记录、兼容测试 | pgroll 类工具 | 无差异 |
| 新旧版本消息不兼容 | Schema 向后兼容校验 | 开发 | 兼容性检查结果 | Schema Registry | 局点内本地校验 |
| 坏版本扩散到全部局点 | 金丝雀局点先行；业务指标门禁 | 发布 | 分析运行记录、指标快照 | Argo Rollouts、Flagger | 分析指标取自局点本地 Prometheus |
| 非窗口时间误发布 | 按局点时区配置同步窗口 | 发布 | 窗口配置、越窗审批记录 | Argo CD Sync Windows | 无差异，配置随 Git 走 |
| 未经批准的变更 | 四眼原则；CODEOWNERS；审计链关联 | 发布 | PR 评审、签名提交、同步事件 | Git 提供方、Argo CD | 中心仓库联网审批，局点侧只验证 |
| 手工热修造成漂移 | 漂移检测；热修回写 Git | 运行 | 漂移事件、回写记录 | Argo CD | 断网期热修须双人在场并留纸质记录 |
| 未签名或被篡改的制品入库 | 签名与证明随包；局点准入验证 | 开发 / 发布 | 签名、证明、验证日志 | cosign、Kyverno | 随包携带信任根；用 `cosign copy` 带上签名 |
| 漏洞库过期导致漏报 | 定期搬运漏洞库并记录库版本 | 运行 | 库版本记录、复扫报告 | Trivy | 库以 OCI 制品搬运 |
| 运行时规则无法更新 | 规则版本化随包 | 运行 | 规则版本、Falco 告警 | Falco | 关闭联网取规则，随包分发 |
| 压测污染真实账务 | 流量染色、影子表、外部通道隔离 | 测试 | 压测报告、隔离验证 | PTS 类工具 | 在准生产局点执行 |
| 混沌实验失控 | 受保护命名空间、RBAC、停止条件 | 测试 / 运行 | 实验报告、稳态对比 | Chaos Mesh | 仅沙箱/准生产局点 |
| 灾备能力未经证实 | 年度切换演练 | 运行 | 实测 RTO/RPO、一致性校验 | Velero、Velero 类备份 | 演练在局点本地完成并回传报告 |
| 告警在断网期丢失 | 局点本地告警；网关缓冲补传 | 运行 | 告警送达记录 | OTel Collector | 本地值班优先 |
| AI 运维越权操作 | 只读默认、白名单、审批、审计 | 运行 | 操作审计日志 | 见主报告 6.7 | 断网时禁用自动写操作 |

## 10. 局点升级流水线示意

```
① 构建与签名 ──► ② 打包 ──► ③ 局点入库校验 ──► ④ 预检 ──► ⑤ 准生产验证 ──► ⑥ 金丝雀局点 ──► ⑦ 全量推广 ──► ⑧ 回退（异常分支）
```

| 步骤 | 内容 | 门禁 | 人工介入点 |
|---|---|---|---|
| ① 构建与签名 | 生成镜像、SBOM、来源证明，签名并记录到透明日志 | 扫描通过、签名成功 | 无 |
| ② 打包 | 镜像 + 签名 + 证明 + 信任根 + 漏洞库 + 规则打成离线包，包本身签名 | 包签名验证 | 【判断】发布负责人批准发布说明 |
| ③ 局点入库校验 | 局点仓库校验包签名与镜像签名，写入本地仓库 | 校验失败即拒收 | 无；失败时通知局点值班 |
| ④ 预检 | 版本路径、废弃 API、磁盘与备份状态、当前对账是否平衡 | 任一项不过即停止 | 【判断】核心局点由客户方确认窗口 |
| ⑤ 准生产验证 | 部署到准生产局点，跑回归、压测与契约测试 | 测试通过、指标达标 | 测试负责人签收 |
| ⑥ 金丝雀局点 | 低风险生产局点灰度，按技术与业务指标分析 | 交易成功率、对账差异率在阈值内 | 【判断】观察期满由值班与客户共同放行 |
| ⑦ 全量推广 | 按分级逐局点推进，遵守各局点同步窗口 | 每局点独立门禁 | 每局点放行确认 |
| ⑧ 回退 | 应用层自动回退；数据层前滚修复 | 回退后指标恢复 | 事故分级与复盘会 |

## 11. 受限网络 / 离线交付专节

【事实】离线验证的两个关键点来自 cosign 文档：每次验证都会刷新 TUF 元数据，因此必须用 `--trusted-root` 显式传入信任根，复制缓存目录无效；签名是镜像旁的独立制品，通用复制工具可能只复制镜像字节，应使用 `cosign copy` 或显式复制 `.sig`、`.att` 标签；透明日志检查可凭签名条目时间戳离线完成，不应使用跳过透明日志的开关；信任根会轮换，须与镜像同周期重新导出 [Chainguard](https://www.chainguard.dev/docs/open-source/sigstore/cosign/verifying-in-air-gapped-environments.md)。镜像仓库同步工具 zot 支持从上游同步 OCI 制品 [zot](https://zotregistry.dev/v2.1.15/articles/mirroring/)；据 ALT Platform 文档，若同步时发生格式转换，镜像摘要会变化、签名随之失效 [转述](https://docs.altlinux.org/ru-RU/platform/11.0/html/alt-platform/zot-mirror.html)。

| 能力 | 联网做法 | 离线裁剪（判断） | 残余风险 |
|---|---|---|---|
| 制品分发 | 直接从中心仓库拉取 | 离线包（如 Zarf）经审批介质搬运，包与镜像双重签名 | 介质被调包：以包签名与哈希清单对冲 |
| 镜像仓库 | 在线同步 | 局点内仓库；同步时保持原格式以保留签名 | 格式转换导致签名失效 |
| 签名验证 | 在线透明日志查询 | 随包携带信任根，离线验证 | 信任根过期：按周期更新 |
| 漏洞扫描 | 自动更新库 | 定期搬运库并记录版本 | 新漏洞滞后发现 |
| 运行时规则 | 在线拉取 | 随包分发 | 规则滞后 |
| GitOps | 中心直连或 webhook | 拉模型代理或局点内 Git 服务；断网期自治 | 断网期变更需事后补录 |
| 密钥 | 中心 KMS | 局点本地 Vault/KMS | 密钥备份与轮换须现场执行 |
| 遥测与告警 | 直传后端 | 局点网关缓冲，恢复后补传 | 断网期依赖本地值班 |

【判断】离线交付的“交付物”应定义为一个带清单的**信任包**：镜像及其签名与证明、SBOM、信任根、漏洞库、运行时规则、Helm/Kustomize 清单、Git 包、K8s 升级包、预检工具。缺任何一项，局点侧门禁就只能降级为人工检查。

## 12. 对 MobileMoney 钱包的直接启示

**可直接借鉴的机制**

| 机制 | 解决的风险 | 七阶段中的位置 | 需要的证据 |
|---|---|---|---|
| 版本支持策略 + 成对兼容矩阵 | 多版本并存导致的不兼容 | 设计 / 发布 | 兼容矩阵、升级路径 |
| 扩展-收缩数据库变更 | 回退失效 | 开发 / 发布 | 迁移评审、兼容测试 |
| 按局点的同步窗口 | 非窗口发布 | 发布 | 窗口配置、越窗审批 |
| 金丝雀局点 + 资金指标门禁 | 坏版本扩散 | 发布 | 分析记录、指标快照 |
| 信任包 + 局点侧验证 | 离线信任链中断 | 开发 / 发布 | 签名、证明、验证日志 |
| 年度切换演练 | 灾备未证实 | 运行 / 复盘 | 实测 RTO/RPO |
| 局点质量画像 | 看不到局点间差异 | 运行 / 复盘 | 看板数据 |

**不适用 / 需裁剪的部分**

- 中心直连式多集群管理不适用于不可达局点，需采用拉模型或局点自治。
- 完全依赖在线服务的透明日志、密钥签发与漏洞库更新在离线局点不可用，须改为随包携带与定期搬运。
- 生产环境全链路压测在核心局点风险过高，宜在准生产局点做等容量验证，生产只做染色流量的只读验证。
- “AI 全自动自愈”在断网局点不可依赖；自动写操作应以“可联网、可审计”为前提。

## 13. 待核实 / 开放问题

1. `argocd-agent` 的成熟度、生产采用案例与版本状态（README 仍指向“当前状态 / 里程碑”）。
2. Kyverno 隔离网下证明验证缺陷（#17109）的修复版本。
3. 肯尼亚 CBK PG14 原文表述（本文依据律所梳理），以及“监管不接受超过 1 小时中断”的媒体说法（[Business Daily](https://www.businessdailyafrica.com/bd/news/safaricom-probed-over-costly-m-pesa-outage-6505310)），需核对监管原文。
4. Kenya Cloud Policy 2025 对移动货币运营商外包与数据驻留的具体要求。
5. 各目标市场（中亚、南美）监管对变更留痕与灾备演练的要求差异。
6. Chaos Mesh 安全边界的表述来自第三方文章，需以官方文档复核。
7. 实际局点数量、版本并存宽度、网络可达性分级，以及现有工具链现状（章程第 5 节未知项）。
8. Google SRE Workbook 关于错误预算政策与值班的原始章节本次未能访问，相关表述为转述。

## 来源

- [Kubernetes 版本偏差策略](https://kubernetes.io/releases/version-skew-policy/) —— 官方文档
- [argocd-agent](https://github.com/argoproj-labs/argocd-agent) —— 开源项目 README
- [Argo CD Sync Windows](https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/) —— 官方文档
- [Argo CD ApplicationSet Cluster Generator](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-Cluster/) —— 官方文档
- [Argo Rollouts 分析](https://argoproj.github.io/argo-rollouts/features/analysis/) —— 官方文档
- [Argo CD 架构对比（Akuity）](https://akuity.io/blog/argo-cd-architectures-explained) —— 厂商博客
- [Argo CD 多集群审计与 RBAC（Qovery）](https://www.qovery.com/blog/argocd-multi-cluster-audit-trail-rbac-who-approved-deploy) —— 厂商博客
- [Zarf init 包](https://docs.zarf.dev/ref/init-package/) —— 官方文档
- [cosign 隔网环境签名验证（Chainguard）](https://www.chainguard.dev/docs/open-source/sigstore/cosign/verifying-in-air-gapped-environments.md) —— 厂商文档
- [zot 镜像仓库同步](https://zotregistry.dev/v2.1.15/articles/mirroring/) —— 官方文档；[ALT Platform 对 zot 同步的说明](https://docs.altlinux.org/ru-RU/platform/11.0/html/alt-platform/zot-mirror.html) —— 转述
- [Kyverno #15690](https://github.com/kyverno/kyverno/issues/15690)、[#17109](https://github.com/kyverno/kyverno/issues/17109) —— 项目议题
- [Trivy 网络与隔离网说明](https://trivy.dev/docs/latest/advanced/air-gap/) —— 官方文档
- [Falco charts #544](https://github.com/falcosecurity/charts/issues/544) —— 项目议题
- [kube-no-trouble](https://github.com/doitintl/kube-no-trouble) —— 开源项目
- [PGConf EU 2024：expand/contract 模式迁移](https://www.postgresql.eu/events/pgconfeu2024/sessions/session/5871/slides/556/Postgres%20schema%20migrations%20using%20expand_contract%20-%20PGConf%20EU%202024.pdf) —— 会议幻灯片
- [Confluent Schema 演进与兼容性](https://docs.confluent.io/cloud/current/sr/fundamentals/schema-evolution.html) —— 官方文档
- [Vault 多集群架构](https://developer.hashicorp.com/vault/tutorials/day-one-raft/multi-cluster-architecture) —— 官方文档
- [阿里云 PTS 全链路压测核心要素](https://www.alibabacloud.com/help/en/pts/performance-test-pts-3-0/product-overview/core-elements-of-online-business-stress-testing) —— 官方文档
- [专利 CN112615759B（影子表）](http://patentimages.storage.googleapis.com/67/d4/e3/6e5b807eb0a6ca/CN112615759B.pdf) —— 专利原文
- [Chaos Mesh 实战（腾讯云开发者）](https://cloud.tencent.com.cn/developer/article/2616594) —— 转述
- [Google 云计算合规指南（含 DiRT）](https://services.google.com/fh/files/misc/google_cloud_user_guide_to_qcb_cloud_computing_regulation.pdf) —— 厂商文档
- [GSMA 移动货币 API 安全设计与实施指南](https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2022/03/GSMA-Mobile-Money-API-Security-Design-and-Implementation-Guidelines1.8.pdf) —— 行业组织指南
- [Bowmans：肯尼亚运营风险、技术与韧性](https://bowmanslaw.com/country/kenya-stamford-corporate-services-llp/) —— 律所梳理（转述）
- [Chambers：肯尼亚云计算 2026](https://chambers.com/practice-guides/guides/cloud-computing/kenya/trends-and-developments) —— 律所梳理（转述）
- [Business Daily：Safaricom 因 M-Pesa 中断受调查](https://www.businessdailyafrica.com/bd/news/safaricom-probed-over-costly-m-pesa-outage-6505310) —— 媒体
- [OpenTelemetry agent-to-gateway 部署模式](https://opentelemetry.io/docs/collector/deploy/other/agent-to-gateway/) —— 官方文档
- [CloudWatch SLO 多窗口告警](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch-ServiceLevelObjectives.html) —— 官方文档
- [工程手册：SLI/SLO/错误预算](https://github.com/handbook-academy/engineering-handbook/blob/730007f6f254b2e180c952069f4a7cfd4d89a168/content/hld/part-6-reliability-and-operations/01-sli-slo-sla-error-budgets.md) —— 转述
- [DORA 2025 年度回顾](https://dora.dev/insights/dora-2025-year-in-review/) —— 官方博客
