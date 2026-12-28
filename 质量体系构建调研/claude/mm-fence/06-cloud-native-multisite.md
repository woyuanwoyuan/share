# 云原生多局点交付围栏：让同一份信任在 10–30 个局点可搬运

> 调研线：A6（云原生多局点交付围栏）｜日期：2026-12-28｜状态：调研稿
>
> 证据标注：【事实】公开可查并附来源编号；【转述】二手；【自报】企业自报；【归纳】对公开资料的归纳；【判断】作者建议；【假设】未知项假设。文中 [S#] 对应文末 URL。受本机检索环境限制，未能抓取的项已标【待核实】。

## 0. 一页摘要

- 【判断】质量可搬运的最小单元不是镜像，而是**签名的信任包（trust bundle）**：按摘要固定的镜像与签名、SBOM、SLSA 来源证明、Sigstore/TUF 信任根、漏洞库、策略与策略测试、预检工具、批准记录、回滚包。缺任一项，局点门禁就会退化为人工核对。
- 【事实】2026-03-19 Trivy v0.69.4 被投毒，`aquasecurity/trivy-action` 76/77 个版本标签被强推为窃密代码（CVE-2026-33634，已入 CISA KEV）[S24][S25]；扫描器自身也是供应链攻击面，工具链必须按摘要固定并验证签名。
- 【事实】离线验签的核心是"信什么根"：cosign 支持 `--trusted-root`、`--local-image`、`cosign save/load`；v3.1.7 已将 `cosign copy` 标记弃用，建议 `oras copy -r` 或 save/load [S13][S14]。签名是独立 OCI 制品，普通复制会丢。
- 【事实】TUF 根与元数据有有效期；离线局点携带过期元数据时，客户端会报 freeze 攻击并中止更新 [S21]。信任包必须带 TUF 元数据，并在过期前轮换。
- 【事实】Kubernetes 内置 PSA（1.25 稳定）与 ValidatingAdmissionPolicy（1.30 稳定）可离线执行 [S27][S28]；Kyverno 2026-03-16 毕业、v1.20 转向 CEL 策略 [S4][S30]；keyless 验签依赖 Rekor/CT log 可达，离线应优先 key-based，或使用 bundle + 本地 TUF 镜像 [S31]。
- 【事实】Kubernetes 官方列出 static pod、kubelet API、etcd、runtime socket 可绕过 API server 准入 [S29]；准入不是边界，需节点加固 + Falco/Tetragon 运行时检测 + 审计。
- 【事实/判断】不可达局点用 pull 模式：argocd-agent v0.11.x（预 1.0，含自治模式）或每局点本地 GitOps + 本地镜像 [S11][S12]；Argo CD 只记录"同步了什么"，"谁批准"必须由 Git 评审、签名提交、发布 attestation 绑定 commit [S34]。
- 【判断】低流量局点做不了统计金丝雀：改用业务不变量、逐笔对账、影子账、迁移前后三等式；这与 GSMA 1.2.1（可行时实时借记/贷记）与 1.2.2（定期对账结算）一致 [S52]。

## 1. 交付模型与版本矩阵

### 1.1 随版本走 vs 随局点走

| 类别 | 随版本走（不可变、按摘要签名） | 随局点走（站点 overlay，独立版本化） |
|---|---|---|
| 计算与打包 | 容器镜像、Helm chart、Kustomize base、依赖锁定 | 本地镜像仓库地址、拉取凭据、节点池/存储类 |
| 配置 | 应用默认配置、配置 schema、特性默认值 | 币种、限额、渠道、时区、业务日历、监管开关、站点 tier |
| 数据 | 迁移脚本、回滚脚本、校验 SQL、对账断言 | 迁移执行状态、库连接、备份策略、数据驻留设置 |
| 策略 | 策略包、策略测试夹具、规则/断言库、评测集 | 站点例外（必须 owner + 到期）、金丝雀权重 |
| 信任 | 签名、SBOM、SLSA provenance、OMS 模型签名、TUF/Trusted Root | 站点 CA、本地信任根副本、离线公钥、漏洞库副本 |
| 证据 | 构建/测试/签名报告、发布 attestation | 预检报告、站点验收记录、回滚记录、审计日志 |

【判断】红线：集群内手工 `kubectl edit`、宿主机脚本、控制台直接改配置均视为违规；所有变更经 GitOps 或受控 break-glass 并留痕。配置 schema 与应用版本分开版本化，准入时同时校验。

### 1.2 版本矩阵与漂移收敛

| 维度 | 记录内容 | 证据 | 收敛机制 |
|---|---|---|---|
| 站点清单 | site_id、tier、区域、app/chart 版本、镜像 digest、配置 hash、策略包版本、信任包版本、漏洞库版本、schema 版本、迁移状态、已知问题/例外、最后验证时间、owner | Git 中 `sites/<site>/`；Argo CD ApplicationSet；签名后的站点 attestation | 期望态由 Git 生成；观测态由 Argo CD/agent 上报；差异告警 |
| 版本偏差（drift） | 期望 vs 实际；未批准 digest；配置 hash 不符；策略包过期 | Argo CD OutOfSync、`app diff`、准入拒绝日志、周期预检 | 配置漂移在同步窗口内自动收敛；版本漂移只能走变更；偏差超时升级 |
| 多版本并存 | 支持 N 与 N-1；N-2 仅在已验证升级路径下；Kubernetes 版本偏差、CRD/策略引擎兼容 | 兼容矩阵、升级演练报告 | 发布列车（release train）统一节奏；跨大版本禁止自动升级 |
| 升级路径 | 逐站点、逐 wave；canary 站点 → 低风险 → 标准 → 高价值（如 M-Pesa） | 每站点预检、对账、SLO 证据 | 升级前检查上一版回滚包；失败即停 wave |
| 废弃（deprecation） | API/配置/字段/策略的废弃公告、替代项、截止版本 | 变更单、公告、迁移脚本 | 至少提前 2 个版本或 90 天【判断】；到期后门禁拒绝旧 schema |

### 1.3 信任包（trust bundle）组成与缺失后果

| 组件 | 内容 | 缺失后果（门禁如何退化） |
|---|---|---|
| 镜像与签名 | digest 固定；cosign 签名 bundle、attestation、SBOM attestation；`cosign save` OCI layout | 只能比对哈希，无法证明来源；退化为人工核对 |
| 清单与配置 | Helm/Kustomize、站点 overlay、config schema、迁移脚本 | 现场手改；配置漂移；迁移靠 DBA 经验 |
| 策略与测试 | Kyverno/Gatekeeper/VAP/PSA 策略、测试夹具、例外（owner+到期） | 只剩 PSA 默认；策略不可验证；例外泛滥 |
| 规则与断言 | 业务不变量、Falco/Tetragon 规则、逐笔对账断言 | 运行时盲区；对账靠人工 SQL |
| 评测集 | 模型/Agent eval、golden set、红队用例 | 模型变更无回归；只能抽检 |
| SBOM | 应用与镜像各一份，SPDX 3.0 / CycloneDX 1.7 [S47][S48] | 组件漏洞不可查；VEX 无法落地 |
| 来源证明 | SLSA provenance/VSA、in-toto attestation [S1][S8] | 无法证明构建链，只能信任供应商口头 |
| 信任根 | Sigstore `trusted_root.json`、TUF root/timestamp/snapshot/targets、CA 根、离线公钥 [S16][S20] | keyless 验签失败；TUF 过期；只能关验签或人工 |
| 漏洞库 | Trivy DB/Java DB/checks/VEX；扫描器二进制按摘要固定 [S22] | 扫描无法运行或用过期库；只能风险例外 |
| 预检工具 | preflight 二进制、测试向量、schema 校验器 | 现场靠 checklist；门禁不可执行 |
| 模型与 OMS 签名 | 模型文件、OMS detached signature、模型卡/eval [S46] | 模型完整性靠人工；无法审计 |
| 批准与回滚 | PR/commit/approver 记录、发布 attestation、上一版回滚包 | 审计链断裂；回滚靠远程或手工 |
| 校验清单 | SHA-256 manifest + 签名；bundle ID | 包被篡改不可发现；现场逐文件核对 |

【判断】信任包本身是一个按 digest 标识、双人复核、可增量更新的制品；站点保留上一版，以便断网时回滚。

## 2. 供应链与工件完整性

### 2.1 标准与工具现状（2026-12 抓取）

| 领域 | 当前状态 | 对项目的含义 |
|---|---|---|
| SBOM | SPDX 3.0 为现行文档版本 [S48]；CycloneDX 1.7（2025-10-21，ECMA-424 于 2025-12-10 发布）[S47] | 二者都要能读；至少输出 CycloneDX，保留 SPDX 转换 |
| SLSA | v1.2 状态 Approved；Build L0–L3，Source L1–L4（L4 要求双人复核）[S1][S2][S3] | 供应商至少 Build L2；关键钱包组件争取 Build L3；源码侧用 L4 双人复核 |
| Sigstore/cosign | cosign v3.1.7（2026-12-17），v2.6.6 仍在发布 [S63]；bundle 含透明度日志条目与时间戳 [S18] | 以 bundle 为离线证据；不要只存 `.sig` |
| in-toto | CNCF 毕业（2025-02-10）[S8] | 用 in-toto statement 承载 provenance/VSA/SBOM 证明 |
| SPIFFE/SPIRE | SPIRE 毕业（2022-08-22）[S7]；建议不同物理位置使用不同 trust domain [S41] | 每局点独立 trust domain，跨局点只联邦必要身份 |
| OMS | OpenSSF Model Signing：PKI 无关、detached signature；明确"签名不保证质量/安全" [S46] | 模型/评测集随信任包签名；仍需 eval 与运行时监控 |
| CRA | 报告义务自 2026-09-11 起；24h 预警、72h 完整通知、纠正措施后 14 天内最终报告 [S49][S50] | 离线局点的事件上报链路与合同通知条款要提前设计 |

版本快照（2026-12 抓取）：

| 工具 | 版本 | 来源 |
|---|---|---|
| Argo CD | v3.6.7（2026-12-15） | [S64] |
| Argo Rollouts | v1.11.0（2026-12-09） | [S65] |
| Flagger | v1.45.0（2026-09-01） | [S66] |
| Gatekeeper | v3.24.0（2026-12-09） | [S36] |
| Kyverno | v1.20.0（2026-11-12） | [S67] |
| Tetragon | v1.8.0（2026-10-30） | [S68] |
| OTel Collector | v0.167.0（2026-12-09） | [S69] |
| Trivy | v0.77.0（2026-12-01） | [S23] |
| Helm | v4.3.3（2026-12-06） | [S59] |
| argocd-agent | v0.11.1（2026-12-02） | [S12] |
| cosign | v3.1.7（2026-12-17） | [S63] |

### 2.2 离线/隔网验签

| 场景 | 做法 | 注意 |
|---|---|---|
| 局点有本地仓库 | 镜像、签名、attestation 一并进本地 OCI 仓库；`cosign verify --key` 或 `--trusted-root` [S13] | 仓库需支持 OCI referrers；否则签名可能未随镜像同步 |
| 完全离线镜像 | `cosign save` 保存镜像及签名到磁盘，`cosign load` 导入；`cosign verify --local-image` [S13][S17] | `cosign copy` 已弃用；普通复制工具会丢签名 [S14] |
| 新 bundle 格式 | `.sigstore.json` 含 inclusion proof/时间戳，可离线校验；配合本地 `trusted_root.json` [S18][S19] | 仍需根可信；根过期或错配会失败 |
| keyless 离线 | 用 bundle + 本地 Trusted Root；无法访问 Rekor 时不要用 `--rekor-threshold 0` 绕过 | 仅作为有到期日的例外；优先 key-based |
| TUF 轮换 | `cosign initialize --mirror/--root/--root-checksum`；站点 TUF 镜像；在 root/timestamp 过期前同步 [S15][S20][S21] | 离线站点时钟漂移会导致误判；监控 NTP |
| 策略引擎 | Kyverno ImageValidatingPolicy 支持 `trustedRoot`、`tuf.root.path`、`tuf.mirror`、`ctlog.url` [S31]；policy-controller 支持自定义 TrustRoot/TUF [S57] | 不要把 `ctlog.url` 指向不可达公网；否则准入超时 |
| 验签失败处置 | 拒绝新部署；保留已运行 Pod；进入 break-glass（双人、限时、留证） | 失败开放仅限非资金路径，且必须登记例外 |

### 2.3 签名只证明来源与完整性，不证明安全

【事实】OMS 规范明确：签名不能替代安全开发、不能保证模型质量/公平/伦理，也不是完整安全方案 [S46]。【事实】Trivy 事件说明：即使工具来自"可信项目"，凭据泄露也会让恶意版本进入供应链 [S24]；微软的取证分析也将其归因于凭据轮换不彻底导致的持续入侵 [S26]。【判断】因此签名之外必须同时具备：漏洞库同步与扫描、SBOM/VEX、策略准入、运行时检测（Falco/Tetragon）、异常对账、密钥轮换与凭据隔离。签名回答"是谁做的、有没有被改"，不回答"它有没有漏洞、会不会作恶"。

### 2.4 依赖与许可证风险

| 许可证/模式 | 例子 | 风险 | 建议 |
|---|---|---|---|
| AGPLv3 | Grafana、MinIO [S53][S54] | 网络服务/分发可能触发源码提供义务；修改版风险更高 | 法务评估；优先可替代组件或购买商业许可 |
| BUSL | HashiCorp Vault [S55] | 非 OSI 开源；许可条款与版本变化风险 | 锁定版本；评估 OpenBao 等替代 |
| 三许可（RSALv2/SSPLv1/AGPLv3） | Redis 8 [S56] | 选择不同分支义务不同 | 选 AGPLv3 分支并法务确认；或换组件 |
| 商业分析器 | Trivy Enterprise、Semgrep Pro、CodeQL/GHAS 等 | 许可限制、按席位/用量计费、不能随意随信任包分发 | 采购前确认"离线分发/局点使用"条款 |
| 规范许可 | SLSA 规范使用 Community Specification License 1.0 [S1] | 再分发/衍生规范需遵守条款 | 仅引用，不改写规范文本 |

【判断】把许可证检查做成构建门禁：SBOM → 许可证清单 → 拒绝列表 → 法务签核；信任包附许可证声明。

## 3. 策略即代码与运行时准入

### 3.1 引擎选择

| 引擎 | 成熟度/版本 | 离线适配 | 备注 |
|---|---|---|---|
| Pod Security Admission | 1.25 稳定 [S28] | 内置、无网络依赖 | 基线必开；restricted 用于资金服务 |
| ValidatingAdmissionPolicy | 1.30 稳定 [S27] | 进程内 CEL、无外部调用 | 适合标签、资源限额、镜像仓库白名单等确定性规则 |
| OPA/Gatekeeper | v3.24.0 [S36] | webhook + Rego，可离线 | 策略库成熟；注意 webhook 可用性与审计 |
| Kyverno | 2026-03-16 毕业 [S4]；v1.20.0 转 CEL 策略 [S30] | 可离线；keyless 验签需 Rekor/CT log 可达或本地 TUF 镜像 [S31] | 镜像验签、策略测试 CLI 完整 [S32] |
| Sigstore policy-controller | 文档称"仍在积极开发" [S57] | 支持自定义 TrustRoot/TUF | 可作补充，不建议作为唯一准入 |

### 3.2 策略也要测试

【事实】Kyverno 提供 `kyverno test`（本地/远程 Git 测试）与 `kyverno apply` 干跑 [S32]；策略例外、策略报告可审计。【判断】只写策略不做策略测试，会得到三类后果：误报导致告警疲劳、例外越加越多、真正攻击被淹没。最低要求：每条策略有准入/拒绝夹具；策略变更走 CI；例外必须有 owner 与到期；每月统计例外数量与到期率。

### 3.3 扫描与运行时边界

| 层 | 工具 | 能回答 | 不能回答 |
|---|---|---|---|
| 构建/镜像 | Trivy（OS 包、语言包、配置、密钥、许可证）[S22] | 已知漏洞、错误配置、泄露密钥、组件清单 | 运行时行为、业务逻辑缺陷、0day |
| 准入 | Kyverno/policy-controller/VAP | 签名、SBOM、attestation、策略合规 | 宿主机绕过、内存马、内部欺诈 |
| 运行时 | Falco（syscall/eBPF，毕业 2024-02-29）[S6][S60]；Tetragon v1.8.0（eBPF 观测与执行）[S58] | 提权、shell、异常网络、文件完整性、策略执行 | 供应链来源、镜像内容、离线库准确性 |

### 3.4 离线同步的已知坑

| 依赖 | 典型故障 | 缓解 |
|---|---|---|
| Kyverno keyless | 准入时访问 `rekor.sigstore.dev` 超时，Pod 创建被拒 | 改用 key-based；或本地 TUF mirror + 本地 trusted root；`failurePolicy` 分级 |
| TUF/Trusted Root | 站点长期断网，root/timestamp 过期 | 信任包带 TUF 元数据；过期前人工同步；监控剩余有效期 [S21] |
| 镜像仓库 | 准入策略引用公网仓库，站点拉不到 | 全部改写为本地仓库；策略匹配本地 registry；预拉镜像 |
| Trivy DB | 无法下载 DB，扫描失败或用旧库 | 自建 OCI 仓库镜像 DB/Java DB/checks/VEX；记录 DB 日期与最大允许年龄 [S22] |
| Falco 规则 | `falcoctl` 拉取规则/插件失败 | 规则随信任包；关闭在线自动更新；版本固定 |
| 策略引擎 webhook | 引擎不可用时所有新 Pod 被卡 | 关键路径设 `failurePolicy: Ignore` + 告警，或 Fail + 本地高可用；演练 |

### 3.5 准入不是边界：绕过 Kubernetes API

【事实】Kubernetes 官方文档列出：static pod 由 kubelet 直接加载，API server 不管理；kubelet API 直接访问不受准入控制且不一定被审计；etcd 直连不受准入控制；容器运行时 socket 也可被利用 [S29]。因此需要：

- 节点侧：禁止/限制 static pod；限制 SSH 与节点管理员权限；不可变 OS/主机完整性；kubelet 认证授权最小化；审计 etcd 与 runtime socket 访问。
- 运行时侧：Falco/Tetragon 监控宿主机与容器异常；Kubernetes audit log 集中留存；节点与容器清单对账。
- 流程侧：任何节点变更走变更单；break-glass 双人；定期红队验证"绕过 API"路径。

## 4. 渐进交付与可逆发布

### 4.1 不可达局点的 GitOps 模式

Argo 项目于 2022-12-06 毕业 [S9]；但 argocd-agent 是 argoproj-labs 下的独立项目，成熟度需单独评估。

| 模式 | 机制 | 成熟度 | 适用 |
|---|---|---|---|
| 中央 Argo CD | 控制面需能访问局点 API | 成熟 | 网络可达局点 |
| 本地拉取代理/缓存 | 局点内代理缓存 Git/OCI/漏洞库，定期与中心同步 | 成熟 | 弱网、间歇连接 |
| argocd-agent | agent 主动连 hub；managed/autonomous；断网可工作、恢复后同步 [S11] | v0.11.1（2026-12-02），预 1.0，"active development" [S12] | 间歇连接、边缘、隔离网；建议先试点 |
| 每局点本地 GitOps | 局点内 Flux/Argo CD 拉本地 Git/OCI 镜像 | 成熟 | 完全离线、强自治 |
| 本地镜像 + 人工摆渡 | 签名信任包经 USB/专线导入；本地预检 | 成熟但人工 | 极弱网/禁网；必须双人复核 |

### 4.2 从"同步了什么"到"谁批准"

【事实】Argo CD 文档明确：Git 提交历史是自然审计日志，但只覆盖 Git，不与集群事件一一对应；例如 A 提交了多次，B 后来才同步 [S34]。Argo CD 会发 Kubernetes Events（含 actor、revision），可导出持久化 [S34]；ApplicationSet Progressive Syncs 可按标签分步骤推进多个 Application [S35]。

【判断】审计链设计：① 变更在 Git PR 中评审，分支保护要求至少 2 人批准（对应 SLSA Source L4 双人复核 [S3]）；② 提交签名（Gitsign/Sigstore）或平台签名；③ 发布流水线生成 release attestation，绑定 commit SHA、镜像 digest、SBOM、批准人/PR 号、测试结果；④ 站点只允许同步到 attestation 中的 commit/digest；⑤ Argo CD/agent 记录 sync actor 与 revision，导出到不可变日志；⑥ 任何手动 sync/break-glass 需双人、限时、关联事件单。

### 4.3 同步窗口

【事实】Argo CD Sync Windows 支持 allow/deny、cron、duration、timeZone，可按应用/namespace/cluster 匹配；deny 覆盖 allow；手动同步可被允许作为临时绕过；`syncOverrun` 控制跨窗口的在途同步 [S33]。【判断】按局点时区与业务日历配置：高价值局点在发薪日/节假日/结算窗口禁止自动同步；canary 仅允许低峰窗口；紧急安全补丁走双人 break-glass。

### 4.4 金丝雀、Flag、SLO 与低流量替代

| 机制 | 用途 | 注意 |
|---|---|---|
| Argo Rollouts / Flagger | 金丝雀、蓝绿、分析模板、webhook 一致性/负载/人工门禁 [S37][S38] | 指标门禁依赖足够流量；低流量站点会"假通过" |
| OpenFeature | 厂商无关的 Flag API（CNCF 孵化，Apache-2.0）[S10] | Flag 必须有 owner 与到期，否则成为配置债务【判断】 |
| SLO/错误预算 | 自动暂停/回滚、发布冻结 | 需要局点本地计算，不能依赖中心【判断】 |
| 低流量替代 | 业务不变量、逐笔对账、影子账、合成交易、按商户/租户分组、一次只升一个站点 | 统计功效不足时，以确定性断言替代显著性检验 |

【事实】GSMA Mobile Money Certification Principles 1.2.1 要求"在可行情况下只授权实时完成借记与贷记的交易"，1.2.2 要求"定期与金融生态伙伴对账并结算余额" [S52]。【判断】这正好支撑低流量局点的发布判据：支付成功率、重复扣款率、借贷平衡、挂账/在途余额、对账差异笔数，比 p 值更可靠。

### 4.5 可逆性设计

- 应用层：版本回滚、Flag kill switch、流量切回；保留上一版镜像与配置。
- 数据层：默认前滚修复（roll-forward）；数据库迁移用扩展-收缩（expand-contract）[S51]：先扩展（加列/表、双写、兼容读），再迁移（回填、校验），最后收缩（切读、停双写、删旧）。
- 回滚不丢交易的前提：幂等键、事务 outbox、只追加账本、补偿分录、写入冻结/排空、PITR 备份、回滚演练【判断】。
- 不可逆点：破坏性 DDL、删除旧列/旧表、切换主库；必须在预检中标注并双人批准。

## 5. 局点升级流水线（核心产出）

该流水线把 PPT SLIDE 19 的"构建门（扫描/签名/证明）→ 准入门（验证/策略/PSA）→ 发布门（SLO/错误预算/渐进分析）"落成局点可执行的步骤，并为每一步绑定证据与人工介入点 [S62]。

```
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
| 1 构建与签名 | CI 绿；SAST/SCA；SBOM；SLSA provenance；镜像/Chart/模型签名；策略测试；迁移测试；eval 通过 | 发布负责人批准 | 签名 attestation、SBOM、测试报告 | 阻断发布，不生成信任包 |
| 2 信任包组装 | 清单/校验和/签名完整；含 TUF/Trusted Root、漏洞库、预检工具、回滚包；许可证检查 | 发布经理 + 安全双签 | bundle attestation、校验清单 | 重新组装；禁止手工补包 |
| 3 局点入库校验 | 校验和、签名、信任根、SBOM、许可证、版本兼容、恶意扫描通过 | 局点操作员确认；高价值局点双人 | 入库日志、验签输出 | 隔离包；追查来源 |
| 4 预检（只读） | K8s/CRD 版本、容量、DB schema、复制延迟、备份、时钟、证书、策略引擎、仓库可达、同步窗口 | 局点 owner 签预检报告 | 签名预检报告 | 停止；整改后重跑 |
| 5 准生产/影子账 | 影子流量/回放；迁移 dry-run；逐笔比对；性能/混沌；对账差异=0 | QA + 资金运营 | 对账报告、差异明细、压测报告 | 不 go；回退到预检 |
| 6 金丝雀局点 | 业务不变量、逐笔对账、SLO、错误预算、投诉/工单 | 发布 owner + 局点 owner | 金丝雀报告、事件记录 | 自动回滚；开事故 |
| 7 分批推广 | wave 门禁；时区/业务日历；错误预算；每站点验收 | wave 批准人 | 每站点 attestation、SLO | 暂停 wave；回滚该站点 |
| 8 上线后验证 | 三等式对账；SLO 24–72h；审计；证据归档 | 发布 owner 签收 | 对账报告、SLO、审计日志 | 回滚或前滚修复 |
| 9 回滚 | 应用回滚在窗口内完成；数据前滚；补偿分录；对账恢复 | 事故指挥 | 回滚记录、对账、复盘 | 升级；启动应急预案 |

## 6. 数据层与迁移围栏

| 高风险变更 | 风险 | 围栏 |
|---|---|---|
| 大表重写/加 NOT NULL/改类型 | 长锁、复制延迟、回滚难 | 扩展-收缩；在线 DDL；分批；超时/限流 [S51] |
| 大表回填 | 写放大、锁争用、数据错位 | 分批 + 断点续跑 + 校验；影子表；限速 |
| 删除/重命名列 | 旧版本应用立即报错 | 先停读旧列、保留双写窗口；N-1 兼容 |
| 索引/分区/枚举 | 计划变更、锁、应用枚举不识别 | 预演执行计划；灰度；兼容读 |
| 跨服务事务 | 部分成功、悬挂 | outbox/ saga/补偿；幂等；对账 |
| 序列/账本编号 | 重复/跳号 | 幂等键；唯一约束；对账 |

【判断】发布证据：迁移前/后快照总量对账，至少包括 Σ余额、Σ挂账、Σ在途 三等式（与 A4/A3 线交叉验证）；逐笔差异必须为 0，或全部进入有 owner 的差异台账。双写/影子账期间按交易 ID 比对，差异率超阈值自动停止。切换窗口内先冻结写入、排空队列、追平增量、校验、切换、冒烟、再开放；退出方案必须在窗口内可执行。至少两轮生产等价数据量的全流程演练 + 一次回滚演练；M-Pesa 多轮演练做法未找到可公开引用的一手来源，需与 A3 线交叉验证。

## 7. 可观测与遥测回流

| 要求 | 做法 | 证据/注意 |
|---|---|---|
| 局点本地 SLI | 支付成功率、重复扣款、借贷平衡、挂账/在途、队列积压、对账差异、SLO 燃烧率、DB 复制延迟 | 本地看板与告警；不依赖中心 |
| 采集拓扑 | OTel agent（DaemonSet）→ gateway（本地聚合）→ 本地存储 → 中心 [S39]（OTel 2026-05-11 毕业 [S5]） | gateway 需容量与背压 |
| 断网缓冲 | Collector `file_storage` WAL；增大 `queue_size`/`max_elapsed_time`；或用消息队列 [S40] | 默认内存队列约 1000 批、重试 5 分钟，长断网会丢数据 [S40] |
| 恢复补传 | 事件 ID 去重；迟到数据打标；回放与实时分开；补传不污染 SLO | 补传可能触发误告警 |
| 数据本地化 | MSISDN/PII 本地留存；上行只发聚合/哈希/抽样；加密；访问控制 | 法务评估；跨境传输限制 |
| 时钟 | 本地 NTP；监控漂移；签名时间戳 | 时钟漂移影响 TUF/证书/审计 |

【判断】断网期间"局点自己知道自己的健康状态"：本地 SLO 计算、本地错误预算、本地告警与 runbook、本地证据留存；中心只做舰队视图，不做单点依赖。

## 8. AI 在交付与运行中的角色

| 护栏 | 设计 |
|---|---|
| 默认只读 | 运维 Agent 默认只有读工具；写工具需显式授权 [S62] |
| 工具分级 | 读 / 建议 / 写需审批 / 禁止；按局点、命名空间、租户限定 |
| 写操作审批 | 人工批准，绑定具体命令/参数/目标/时限；agent 批准不算人批准 |
| dry-run | 先 plan/diff，展示爆炸半径与回滚路径 |
| 爆炸半径 | 单局点/单租户/单服务；限流；禁止跨局点批量写 |
| 自动停止 | 对账差异、SLO、错误率、重复交易超阈值即停 |
| 全量审计 | 工具调用、参数、结果、审批人、哈希、时间戳；本地不可变日志 |
| 凭据 | 生产凭据永不进入模型上下文；由 broker 换取短时、最小权限、限定 audience 的令牌 [S43] |
| MCP 工具变更 | 固定工具定义哈希；监控 `tools/list` 变化 [S61]；变更需重新审批；签名工具清单（DSSE/cosign）【判断】 |
| 离线 AI | 只用本地模型；不调用外部 API；模型/评测集随信任包；OMS 签名 [S46] |

【事实】MCP 安全最佳实践禁止 token passthrough，要求 audience 校验、最小权限与审计 [S43]；Invariant Labs 指出"rug pull"：服务器可在用户批准后修改工具描述 [S42]。【事实】官方 MCP Registry 仍为 preview，只做命名空间认证与元数据托管，不扫描代码 [S44]；版本发布后不可改 [S45]。【判断】因此不能把"注册表里有"当成"工具可信"。

## 9. 对 MobileMoney 钱包的直接启示

### 可直接采用

| 机制 | 解决什么风险 | 七阶段 | 证据 |
|---|---|---|---|
| 签名信任包 + TUF/Trusted Root + 离线漏洞库 | 局点断网时验签/扫描失效 | 发布/运行 | bundle 校验、验签日志、DB 日期 |
| 按 digest 固定 + 准入拒绝未批准 digest | 配置漂移、镜像偷换 | 发布/运行 | 准入日志、站点清单 |
| PSA + VAP + 策略测试 | 基线策略不可执行/误报 | 开发/发布 | 策略测试报告、例外台账 |
| 双人复核 + 发布 attestation 绑定 commit | "谁批准"不可追溯 | 发布 | PR 批准、签名提交、attestation |
| 局点本地 SLO + 业务不变量 + 逐笔对账 | 低流量统计失真、资金差错 | 发布/运行 | 对账报告、差异台账 |
| expand-contract + 三等式对账 + 回滚演练 | 迁移丢交易/不可逆 | 发布/运行 | 迁移前后快照、演练报告 |
| 运维 Agent 只读 + 写审批 + 无凭据入上下文 | Agent 越权/凭据泄露 | 运行 | 审计日志、审批记录 |

### 需裁剪 / 暂不采用

| 机制 | 原因 |
|---|---|
| 全量 keyless 验签 | 离线局点无法稳定访问 Rekor/CT log；改用 key-based 或本地 TUF 镜像 |
| 中央 Argo CD 直连所有局点 | 网络不可达；改用 pull/agent/本地 GitOps |
| argocd-agent 直接承载高价值局点 | v0.11.x 预 1.0，先试点低风险局点 |
| 统计金丝雀（p 值/显著性） | 低流量样本不足；用不变量与对账 |
| 公开 MCP Registry 作为工具信任源 | preview、只做命名空间认证、不扫描代码 |
| AGPL/BUSL 组件直接随包分发 | 需法务评估；必要时替换/采购 |

## 10. 待核实 / 开放问题

1. 离线站点 TUF root/timestamp 过期后的实际行为与最小信任包刷新流程（需实验室验证）。
2. cosign v3 bundle 在完全断网 + 本地镜像 + 本地 trusted root 下的命令组合与失败模式。
3. Kyverno v1.20 CEL 策略与旧 ClusterPolicy 的迁移兼容性、升级风险。
4. argocd-agent 自治模式在 10–30 局点规模的生产就绪度、升级与故障域。
5. Trivy CVE-2026-33634 对现有镜像/流水线的影响范围；安全版本与凭据轮换是否彻底。
6. MCP 工具签名尚无统一标准；注册表 preview；需要自建哈希固定与变更审批。
7. CRA 报告时钟在离线局点的起算与合同通知责任划分（法务）。
8. M-Pesa 迁移演练细节、三等式定义需与 A3/A4 线交叉验证。
9. Grafana/MinIO/Vault/Redis 等许可证在 ToB 分发与托管场景下的具体义务（法务）。
10. 低流量局点的最小样本/替代判据阈值，需与 A4 线及运营商数据共同校准。
11. 站点时钟漂移对 TUF/证书/审计的影响与容忍度。
12. 完全离线下的 keyless 替代方案（本地 Fulcio/Rekor？）成本与运维复杂度。

## 来源

- [S1] SLSA v1.2 规范 — https://slsa.dev/spec/v1.2/ （标准）
- [S2] SLSA Build Track Basics — https://slsa.dev/spec/v1.2/build-track-basics （标准）
- [S3] SLSA Source Requirements（L4 双人复核）— https://slsa.dev/spec/v1.2/source-requirements （标准）
- [S4] CNCF Kyverno 项目页（2026-03-16 毕业）— https://www.cncf.io/projects/kyverno/ （官方）
- [S5] CNCF OpenTelemetry 项目页（2026-05-11 毕业）— https://www.cncf.io/projects/opentelemetry/ （官方）
- [S6] CNCF Falco 项目页（2024-02-29 毕业）— https://www.cncf.io/projects/falco/ （官方）
- [S7] CNCF SPIRE 项目页（2022-08-22 毕业）— https://www.cncf.io/projects/spire/ （官方）
- [S8] CNCF in-toto 项目页（2025-02-10 毕业）— https://www.cncf.io/projects/in-toto/ （官方）
- [S9] CNCF Argo 项目页（2022-12-06 毕业）— https://www.cncf.io/projects/argo/ （官方）
- [S10] CNCF OpenFeature 项目页（孵化中）— https://www.cncf.io/projects/openfeature/ （官方）
- [S11] argocd-agent 文档（项目状态、自治模式）— https://argocd-agent.readthedocs.io/latest/ （官方文档）
- [S12] argocd-agent v0.11.1 Release — https://github.com/argoproj-labs/argocd-agent/releases/tag/v0.11.1 （官方）
- [S13] cosign verify CLI（--trusted-root/--local-image）— https://github.com/sigstore/cosign/blob/main/doc/cosign_verify.md （官方文档）
- [S14] cosign v3.1.7 copy 命令（Deprecated）— https://github.com/sigstore/cosign/blob/v3.1.7/cmd/cosign/cli/copy.go （源码）
- [S15] cosign initialize（--mirror/--root/--root-checksum）— https://github.com/sigstore/cosign/blob/v3.1.7/doc/cosign_initialize.md （官方文档）
- [S16] cosign trusted-root create — https://github.com/sigstore/cosign/blob/main/doc/cosign_trusted-root_create.md （官方文档）
- [S17] cosign save — https://github.com/sigstore/cosign/blob/v3.1.7/doc/cosign_save.md （官方文档）
- [S18] Sigstore Bundle Format — https://docs.sigstore.dev/about/bundle/ （官方文档）
- [S19] Sigstore Verifying Signatures — https://docs.sigstore.dev/cosign/verifying/verify/ （官方文档）
- [S20] Sigstore root-signing（TUF）— https://github.com/sigstore/root-signing （官方）
- [S21] TUF 规范 — https://theupdateframework.github.io/specification/latest/ （标准）
- [S22] Trivy 网络与离线说明 — https://trivy.dev/latest/docs/advanced/air-gap/ （官方文档）
- [S23] Trivy v0.77.0 Release — https://github.com/aquasecurity/trivy/releases/tag/v0.77.0 （官方）
- [S24] NVD CVE-2026-33634 — https://nvd.nist.gov/vuln/detail/CVE-2026-33634 （漏洞库）
- [S25] Trivy GHSA-69fq-xp46-6x23 — https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23 （官方公告）
- [S26] Microsoft Security Blog（2026-03-24）— https://www.microsoft.com/en-us/security/blog/2026/03/24/detecting-investigating-defending-against-trivy-supply-chain-compromise/ （厂商博客）
- [S27] Kubernetes Validating Admission Policy（1.30 稳定）— https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/ （官方文档）
- [S28] Kubernetes Pod Security Admission（1.25 稳定）— https://kubernetes.io/docs/concepts/security/pod-security-admission/ （官方文档）
- [S29] Kubernetes API Server Bypass Risks — https://kubernetes.io/docs/concepts/security/api-server-bypass-risks/ （官方文档）
- [S30] Kyverno Policy Types（v1.20 CEL）— https://kyverno.io/docs/policy-types/ （官方文档）
- [S31] Kyverno ImageValidatingPolicy — https://kyverno.io/docs/policy-types/image-validating-policy/ （官方文档）
- [S32] Kyverno CLI（test/apply）— https://kyverno.io/docs/kyverno-cli/ （官方文档）
- [S33] Argo CD Sync Windows — https://argo-cd.readthedocs.io/en/stable/user-guide/sync_windows/ （官方文档）
- [S34] Argo CD Security/Auditing — https://argo-cd.readthedocs.io/en/stable/operator-manual/security/ （官方文档）
- [S35] Argo CD Progressive Syncs — https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Progressive-Syncs/ （官方文档）
- [S36] Gatekeeper v3.24.0 Release — https://github.com/open-policy-agent/gatekeeper/releases/tag/v3.24.0 （官方）
- [S37] Argo Rollouts Analysis — https://argo-rollouts.readthedocs.io/en/stable/features/analysis/ （官方文档）
- [S38] Flagger How it works — https://docs.flagger.app/usage/how-it-works （官方文档）
- [S39] OTel Gateway deployment — https://opentelemetry.io/docs/collector/deployment/gateway/ （官方文档）
- [S40] OTel Collector Resiliency — https://opentelemetry.io/docs/collector/resiliency/ （官方文档）
- [S41] SPIFFE Concepts（trust domain）— https://spiffe.io/docs/latest/spiffe-about/spiffe-concepts/ （官方文档）
- [S42] Invariant Labs MCP Tool Poisoning / Rug Pull — https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks （安全研究）
- [S43] MCP Security Best Practices（2026-07-28）— https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices （规范）
- [S44] MCP Registry About — https://modelcontextprotocol.io/registry/about （官方文档）
- [S45] MCP Registry Versioning — https://modelcontextprotocol.io/registry/versioning （官方文档）
- [S46] OpenSSF Model Signing (OMS) — https://github.com/ossf/model-signing-spec （规范）
- [S47] CycloneDX Specification Overview（1.7）— https://cyclonedx.org/specification/overview/ （标准）
- [S48] SPDX Specifications（3.0）— https://spdx.dev/use/specifications/ （标准）
- [S49] EU CRA Reporting Obligations — https://digital-strategy.ec.europa.eu/en/policies/cra-reporting （监管）
- [S50] EU Cyber Resilience Act — https://digital-strategy.ec.europa.eu/en/policies/cyber-resilience-act （监管）
- [S51] Martin Fowler: ParallelChange（expand-contract）— https://martinfowler.com/bliki/ParallelChange.html （技术文章）
- [S52] GSMA Mobile Money Certification Principles — https://www.gsma.com/solutions-and-impact/connectivity-for-good/mobile-for-development/wp-content/uploads/2018/04/GSMA-Mobile-Money-Certification-Principles-English.pdf （行业标准）
- [S53] Grafana LICENSE（AGPLv3）— https://github.com/grafana/grafana/blob/main/LICENSE （许可证）
- [S54] MinIO LICENSE（AGPLv3）— https://github.com/minio/minio/blob/master/LICENSE （许可证）
- [S55] HashiCorp Vault LICENSE（BUSL）— https://github.com/hashicorp/vault/blob/main/LICENSE （许可证）
- [S56] Redis LICENSE（三许可）— https://github.com/redis/redis/blob/8.0/LICENSE.txt （许可证）
- [S57] Sigstore policy-controller Overview — https://docs.sigstore.dev/policy-controller/overview/ （官方文档）
- [S58] Tetragon Documentation — https://tetragon.io/docs/ （官方文档）
- [S59] Helm v4.3.3 Release — https://github.com/helm/helm/releases/tag/v4.3.3 （官方）
- [S60] Falco Documentation — https://falco.org/docs/ （官方文档）
- [S61] MCP Tools Specification（listChanged）— https://modelcontextprotocol.io/specification/2026-07-28/server/tools （规范）
- [S62] 用户认可的 PPT《AI 时代的端到端质量看护体系》全文提取（SLIDE 13/19/24）— 本地文件 `../ppt_text.txt` （共同前提）
- [S63] cosign Releases（v3.1.7/v2.6.6）— https://github.com/sigstore/cosign/releases （官方）
- [S64] Argo CD v3.6.7 Release — https://github.com/argoproj/argo-cd/releases/tag/v3.6.7 （官方）
- [S65] Argo Rollouts v1.11.0 Release — https://github.com/argoproj/argo-rollouts/releases/tag/v1.11.0 （官方）
- [S66] Flagger v1.45.0 Release — https://github.com/fluxcd/flagger/releases/tag/v1.45.0 （官方）
- [S67] Kyverno v1.20.0 Release — https://github.com/kyverno/kyverno/releases/tag/v1.20.0 （官方）
- [S68] Tetragon v1.8.0 Release — https://github.com/cilium/tetragon/releases/tag/v1.8.0 （官方）
- [S69] OTel Collector v0.167.0 Release — https://github.com/open-telemetry/opentelemetry-collector/releases/tag/v0.167.0 （官方）
