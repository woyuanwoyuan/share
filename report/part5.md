# 6. 云原生/容器化领域深潜

云原生质量看护的本质，是用**可执行策略与可验证证据**，把供应链、配置、运行时与模型四类不确定性，约束在可接受的爆炸半径内。Kubernetes 已成为 AI 基础设施：CNCF 2025 调查（628 名受访者）显示，98% 的组织采用云原生，82% 的容器用户在 production 运行 K8s（2023 年为 66%），66% 在 K8s 上跑生成式 AI；但 47% 的组织把文化阻力列为首要障碍，47% 很少部署 AI 模型、52% 不训练模型 [CNCF 调查](https://www.cncf.io/announcements/2026/01/20/kubernetes-established-as-the-de-facto-operating-system-for-ai-as-production-use-hits-82-in-2025-cncf-annual-cloud-native-survey/)。这说明：平台已经就绪，但“看护能力”仍不均衡。

## 6.1 六类特殊挑战

1. **变更高频**：爆炸半径与回滚速度成为核心指标，发布不再是“一次性事件”，而是持续实验。
2. **供应链长且动态**：镜像、依赖、构建器、模型、数据、提示词都可能成为攻击面。
3. **配置即代码**：配置与策略成为主要故障与风险源；一个 YAML 错误可能比代码缺陷影响更大。
4. **多租户共享**：共享内核、网络与身份带来横向移动、逃逸与密钥滥用风险。
5. **分布式异步/重试/级联故障**：只在真实流量与故障注入下暴露，单元测试很难覆盖。
6. **AI 工作负载**：非确定性、漂移、GPU 稀缺、token 级 SLO，超出传统测试与监控的范畴 [云原生简报](research/03-cloud-native.md)。

## 6.2 参考架构：六层 + 治理

| 层 | 门禁/动作 | 证据 | 关键度量 |
|---|---|---|---|
| 身份与信任 | 短时凭据、最小权限、零信任分段 | SPIFFE ID、审计日志 | 静态密钥数、越权告警 |
| 供应链与工件 | 构建门：扫描 + 签名 + 证明；准入门：验证签名/证明 | SBOM、provenance、签名 | 签名/SBOM 覆盖率、高危修复时长 |
| 策略即代码 | CI 检查、准入阻断、审计 | 策略决策日志、豁免单 | 策略覆盖率、例外数 |
| 运行时安全 | 检测、隔离、阻断 | 运行时事件、扫描报告 | MTTD、逃逸与误报 |
| 渐进交付 | SLO/错误预算门禁、自动暂停/回滚 | 发布分析、变更记录 | 变更失败率、回滚率、MTTR |
| 韧性验证 | 实验准入、爆炸半径、停止条件 | 实验报告、稳态对比 | 实验覆盖、RTO/RPO |
| 可观测与 AgentOps | 告警、RCA、受限自愈 | 遥测、操作审计 | 告警有效性、自愈成功率 |
| 治理与反馈 | 发布冻结、整改、路线图 | 审计包、评测与复盘报告 | 缺陷逃逸、SLO 达成、单位成本 |

**闭环**：需求/设计把合规与风险转成策略、评测集与实验假设 → 构建生成 SBOM/证明并签名 → 准入验证证明与策略 → 发布按 SLO/错误预算渐进放量并自动暂停/回滚 → 运行以遥测、运行时检测、混沌与 LLM 评测发现偏差 → 复盘回写策略、评测集、实验与 SLO。

## 6.3 供应链安全：从“最佳实践”到“合规 + 证据链”

- **合规驱动**：美国 EO 14028（2021）与 NTIA SBOM 最小要素开启 SBOM 时代；CISA 2025 草案推动 SBOM 动态化；CISA/NSA 与 19 方“SBOM 共同愿景”（2025-09）推动国际化 [CISA](https://www.cisa.gov/news-events/news/cisa-nsa-and-19-international-partners-release-shared-vision-software-bill-materials-cybersecurity)。欧盟 CRA（EU 2024/2847）要求机器可读 SBOM 至少覆盖顶层依赖，报告义务 2026-09-11 适用、其余 2027-12-11 全面适用 [CRA](https://cra.nbu.gov.sk/en/getting-started/dates/)。国内已实施 GB/T 43698-2024 与 T/CCSA 569-2024，TC260 于 2025-01 下达《软件物料清单数据格式》国标计划。
- **SLSA + in-toto + Sigstore + 工作负载身份**：SLSA v1.2（2025-11）分 Build/Source 双轨并推荐 provenance/VSA；in-toto 于 2025-04-23 从 CNCF 毕业；Sigstore 于 2024-03 在 OpenSSF 毕业；SPIFFE/SPIRE 于 2022-09 从 CNCF 毕业。K8s 发布已使用 cosign 无密钥签名、SLSA 证明与 SBOM [SLSA](https://slsa.dev/spec/v1.2/)、[in-toto](https://www.cncf.io/announcements/2025/04/23/cncf-announces-graduation-of-in-toto-security-framework-enhancing-software-supply-chain-integrity-across-industries/)、[Sigstore](https://openssf.org/blog/2024/03/20/sigstore-graduates-a-monumental-step-towards-secure-software-supply-chains/)。
- **AI 供应链**：模型、数据集、提示与 Agent 配置成为新的“构建产物”；OpenSSF 2025-06 发布 Model Signing（OMS），配合 CycloneDX ML-BOM 与 SPDX AI profile，可把“模型来源可信”纳入与镜像同一门禁 [OMS](https://openssf.org/blog/2025/06/25/an-introduction-to-the-openssf-model-signing-oms-specification/)。

> **关键判断**：**签名只证明来源与完整性，不证明安全。** 必须把签名、SLSA 级别、准入策略、运行时行为与漏洞可利用性联合判定，避免“签过名即安全”的错觉。

## 6.4 策略即代码与运行时安全

- **准入控制**：K8s 1.25 起内置 Pod Security Admission（Privileged/Baseline/Restricted 三档）；1.30 起 ValidatingAdmissionPolicy GA，提供不依赖 webhook 的声明式校验。OPA/Gatekeeper 用 Rego 做校验/变更与存量审计；Kyverno 用原生 YAML/CEL，2026-03-24 从 CNCF 毕业，采用者含 Bloomberg、Coinbase、LinkedIn、Spotify 等 [Kyverno](https://www.cncf.io/announcements/2026/03/24/cloud-native-computing-foundation-announces-kyvernos-graduation/)。
- **最小权限与扫描**：默认拒绝 NetworkPolicy、最小 RBAC、只读根文件系统、禁特权/hostPath、限制 ServiceAccount 令牌自动挂载；Trivy 覆盖镜像、仓库与 K8s 的 CVE、SBOM、许可证、密钥与配置；扫描分三层：CI 阻断、准入门禁、运行期新增 CVE/漂移，并结合 KEV/VEX 降噪 [Trivy](https://pkg.go.dev/github.com/aquasecurity/trivy-operator)。
- **运行时安全**：Falco（2024-02-29 从 CNCF 毕业）是 K8s 事实上的威胁检测引擎；Tetragon（Cilium 子项目）用 eBPF 做进程/文件/网络可观测与执行时阻断；两者应与 SIEM/事件响应联动，把检测结果变成可复盘、可回写规则的证据 [Falco](https://www.cncf.io/announcements/2024/02/29/cloud-native-computing-foundation-announces-falco-graduation/)。

> **关键判断**：策略即代码最容易犯的错误，是“只写策略、不做策略测试、不设例外到期、没有 owner”。结果是 audit 模式、告警疲劳与“人人有例外”。策略库、例外审批、到期回收与策略测试，必须一起建设。

## 6.5 渐进式交付与 SLO 门禁

- **GitOps**：CNCF 2025 Argo CD 调查显示近 60% 受访集群使用 Argo CD、NPS 79；Git 声明式期望状态提供审计轨迹，漂移检测与自动同步使配置可验证 [Argo CD](https://www.cncf.io/announcements/2025/07/24/cncf-end-user-survey-finds-argo-cd-as-majority-adopted-gitops-solution-for-kubernetes/)。
- **渐进发布**：Argo Rollouts 以 Rollout 替代 Deployment，通过 AnalysisTemplate/AnalysisRun 周期查询 Prometheus 指标并据此推进或中止回滚；Flagger 以控制循环逐步切流，按 HTTP 成功率、平均时延、Pod 健康等 KPI 自动提升或中止金丝雀；OpenFeature 于 2025-04 进入 CNCF 孵化 [Argo Rollouts](https://argoproj.github.io/argo-rollouts/features/analysis/)、[Flagger](https://docs.flagger.app/main/usage/deployment-strategies)。
- **SLO/错误预算**：金丝雀期间错误预算消耗超阈值即暂停/回滚，预算耗尽则冻结高风险发布。Salesforce 的 Agentic AIOps 中 Agent 会在升级异常时回滚，说明“发布—观测—自动回滚”已进入生产闭环（据 InfoQ 转述）[Salesforce](https://www.infoq.com/news/2025/11/salesforce-self-healing-aiops/)。

> **关键判断**：渐进交付的核心不是“慢”，而是“用真实流量检验假设并限定爆炸半径”。Feature Flag 让回滚从分钟级变为秒级，但 Flag 的生命周期（命名、owner、过期清理、审计）常被忽视，形成配置债务与安全后门。

## 6.6 混沌工程与 ML 管道

- **工具与标准**：Chaos Mesh（2022-02 进入 CNCF 孵化）以 CRD 编排网络、Pod、IO、压力、DNS、时间、内核、JVM、HTTP 等故障；LitmusChaos（2022-01 孵化）提供实验库与工作流，2026-10 推出 litmus-lite 把故障注入前移到开发/CI；AWS FIS 提供托管故障注入与停止条件 [Chaos Mesh](https://www.cncf.io/blog/2022/02/16/chaos-mesh-moves-to-the-cncf-incubator/)、[Litmus](https://litmuschaos.io/blog/break-it-before-you-merge-it-introducing-litmus-lite-4bo2)。
- **中国实践**：信通院 2025 年发布 YD/T 6485-2025《混沌工程能力成熟度模型》（2025-07-02 发布、2025-11-01 实施），推动 5 项 CCSA 标准立项与 1 项 ITU 国际标准；CEMM 分工程熟练度、应用成效度、组织建设度三域与初始/基础/全面/优秀/卓越五级；参评单位包括华泰证券、蚂蚁、建信金科、浦发、农行、招行等 [CEMM](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407)、[YD/T 6485](https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html)。
- **ML 管道**：ML 故障常不抛错：特征过期、重训数据损坏、训练/推理特征不一致、模型版本错配，会持续输出“看起来正常”的错误结果。Google《ML Test Score》提出数据、模型、基础设施、监控各 7 项共 28 项测试；AWS 金融行业 Lens 建议开展生成式 AI 专项混沌工程，覆盖模型 API 失败、限流、质量退化与偏见放大 [ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/)、[AWS FSI Lens](https://docs.aws.amazon.com/pdfs/wellarchitected/latest/financial-services-industry-lens/wellarchitected-financial-services-industry-lens.pdf)。

> **关键判断**：ML/LLM 混沌应把“数据与模型”纳入稳态假设：注入数据延迟/缺失/漂移、特征服务降级、推理超时、模型版本回退、检索/工具返回投毒，并验证评测集与业务指标是否触发停止条件。

## 6.7 可观测性、AIOps 与“AI 作为操作者”

- **统一遥测**：OpenTelemetry 于 2026-05-21 成为 CNCF 毕业项目，统一 traces/metrics/logs（并扩展 profiles）与语义约定；semconv 已含 GenAI、MCP、Feature Flag 属性；Prometheus + Grafana 仍是指标与可视化事实标准，eBPF 侧 Falco/Tetragon/Cilium 提供内核级低开销可观测 [OTel](https://opentelemetry.io/blog/2026/otel-graduates/)。
- **LLM RCA 与多 Agent 运维**：KubeCon NA 2025 复盘把“AI 不再只是助手而是操作者”列为首要趋势：它能扩缩容、回滚坏发布、迁移节点、开事故并更新状态页；Salesforce 在 Hyperforce 运营 1,400 个集群、数百万 Pod、40+ Operator、200+ 监控插件，用多 Agent 从遥测取证、诊断并执行回滚（据 InfoQ 转述）[KubeCon](https://rootly.com/blog/5-takeaways-from-kubecon-2025-atlanta)、[Salesforce](https://www.infoq.com/news/2025/11/salesforce-self-healing-aiops/)。开源侧 K8sGPT、HolmesGPT、Kagent 把 Agent 接入集群与工具链；但 APSys 2025 对 LLM 全自动微服务 RCA 的系统评估显示该方向仍活跃而未成熟 [APSys](https://dl.acm.org/doi/10.1145/3725783.3764388)。
- **MCP 运维与安全**：AKS MCP Server、OpenCost MCP 让模型/Agent 直接诊断与操作；风险同步放大：CVE-2025-66404 显示 mcp-server-kubernetes 2.9.8 之前的 `exec_in_pod` 可被提示注入用于命令注入；微软零信任文档记录 MCP “rug-pull”（工具定义批准后被静默改写）[CVE](https://vulnerability.circl.lu/vuln/brew-mcp-server-kubernetes-cve-2025-66404)、[Microsoft ZT](https://learn.microsoft.com/en-us/security/zero-trust/catalog-ai-attack-techniques/rug-pull-attack)。

> **关键判断**：MCP 运维需默认只读、按工具分级授权（OAuth 2.1）、写操作人工审批/二次确认、干跑与回滚、工具定义与版本签名、全量审计；LLM 自愈必须有自动停止条件。**Agent 既是“不可信代码”，又是“特权操作者”，必须双重治理。**

## 6.8 AI 工作负载本身

- **平台与 GPU 调度**：CNCF 于 2025-11-11 启动 Certified Kubernetes AI Conformance，2026-03 认证平台数接近翻倍；K8s 1.34 DRA 核心 API GA，可按设备属性、MIG、多节点 NVLink 表达需求；Kueue 管理队列、配额与借用/抢占；KServe 于 2025-11 进入 CNCF 孵化，统一预测式与生成式推理 [AI Conformance](https://www.cncf.io/announcements/2025/11/11/cncf-launches-certified-kubernetes-ai-conformance-program-to-standardize-ai-workloads-on-kubernetes/)、[DRA](https://kubernetes.io/blog/2025/09/01/kubernetes-v1-34-dra-updates/)。
- **推理服务与可观测**：vLLM 原生暴露 Prometheus 指标（首 token 时延、token 吞吐、KV 缓存）；Gateway API Inference Extension（2025-06）提供模型感知路由与 KV 缓存感知；OTel GenAI 约定定义 `gen_ai.*` 属性、Token 用量与评测指标 [vLLM](https://docs.vllm.ai/en/v0.31.0/design/metrics/)、[OTel GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)。
- **LLM 评测与护栏**：离线侧，UK AISI 的 Inspect 内置 200+ 评测；LLM-as-judge 是扩展评测的主要手段，但 ACL 2025《Judging the Judges》发现 13 个评审模型中仅最强/最大模型与人类较一致；在线侧，Llama Guard 4、Prompt Guard 2、Azure Prompt Shields、NeMo Guardrails 做输入/输出安全分类与护栏编排 [Inspect](https://inspect.aisi.org.uk/)、[Judging](https://aclanthology.org/2025.gem-1.33/)、[Llama Guard 4](https://huggingface.co/blog/llama-guard-4)。
- **提示注入与脱敏**：OWASP LLM Top 10（2025）将提示注入列为 LLM01；2025 年研究显示 8 种间接提示注入防御在自适应攻击下均被绕过、攻击成功率超 50%；Google DeepMind 的 CaMeL 以控制/数据流分离与能力标签从系统层防御，在 77% 任务上取得安全保证，但业界仍缺大规模可验证落地。OTel 明确遥测可能夹带敏感数据的责任边界，redaction processor 与 Presidio 可在网关或 Collector 侧脱敏 [OWASP](https://genai.owasp.org/llm-top-10/)、[CaMeL](https://ieeexplore.ieee.org/document/11691650/)、[OTel 敏感数据](https://opentelemetry.io/docs/security/handling-sensitive-data/)。

> **关键判断**：AI 工作负载的质量门禁应是“评测通过 + 护栏命中率 + 推理 SLO + 成本”四位一体；提示、响应与工具返回默认不应原文入遥测/日志；模型/数据/提示/Agent 配置应与容器一样版本化、签名并附评测报告。

## 6.9 平台工程、多集群/灾备与成本

- **平台工程**：DORA 指出到 2025 年平台工程采用已近普及，约 90% 组织报告使用；CNCF 平台工程成熟度模型从投入、采用、接口、运营、度量五方面分四阶段评估，多数团队停留在第二阶段；Backstage 等开发者门户把服务目录、Golden Path 与脚手架产品化 [DORA Platform](https://dora.dev/capabilities/platform-engineering/)、[CNCF 成熟度](https://www.cncf.io/blog/2026/09/01/platform-engineering-maturity-from-toolchain-to-self-service/)。
- **多集群/多区域/灾备**：Karmada 于 2023-12 进入 CNCF 孵化，2025-03 成立 Adopter Group、2025-10 发布 v1.15；Istio ambient 多集群于 2026-03 进入 beta；Velero 于 2026-03 进入 CNCF Sandbox；国内信通院把应用多活、变更管控、“一云多芯”信创云平台稳定性成熟度纳入稳保体系 [Karmada](https://www.cncf.io/blog/2025/03/26/karmada-launches-adopter-group/)、[信通院稳保](https://mp.weixin.qq.com/s/7nUVU8pSf7D-u4CMG2IY3Q)。
- **成本**：FinOps FOCUS 1.2 于 2025-05-29 批准，统一云、SaaS、PaaS 计费并支持发票对账；OpenCost 2025 年发布 11 个版本，推出推理成本追踪与 MCP server [FOCUS](https://www.finops.org/insights/focus-1-2-available/)、[OpenCost](https://www.cncf.io/blog/2026/01/12/opencost-reflecting-on-2025-and-looking-ahead-to-2026/)。

> **关键判断**：多活/灾备的证据不是架构图，而是定期跨区切换演练的实测 RTO/RPO、数据一致性校验与变更管控记录；GPU 时代应把每请求/每 token 成本、GPU 利用率与闲置成本纳入发布门禁与 SLO 复盘。

## 6.10 本章判断

1. **先建证据链，再堆工具**：SBOM、签名、证明、策略日志、发布分析、评测报告与复盘串成可审计的“质量证据包”，是应对 CRA 与内审的共同底座。
2. **三道自动门禁 + 到期例外**：构建门（扫描/签名/证明）、准入门（验证/策略/PSA）、发布门（SLO/错误预算/渐进分析）；例外须有 owner 与到期日。
3. **混沌与评测常态化**：K8s 故障、ML 静默失败、提示注入/工具滥用、GPU/推理过载进入定期实验，结果回写 runbook、SLO 与评测集。
4. **Agent 按“不可信代码 + 特权操作者”双重治理**：最小权限、默认只读、写操作审批/回滚、工具签名与变更监控、全量审计；MCP 不应成为绕过 RBAC/策略的旁路。
5. **平台化与合规并行**：以内部开发者平台承载 Golden Path 与门禁；对接信通院稳保体系/CEMM、GB/T 43698、T/CCSA 569 与 TC260 SBOM 国标；出海产品把 CRA 的 SBOM 与报告时限纳入发布日历。
6. **云原生是 AI 时代质量看护的最佳模板**：它已经把“策略、来源、渐进交付、可观测、混沌”编码为可执行、可审计的工程对象；AI 质量看护要做的，是把“模型、数据、提示、Agent”纳入同一套证据与门禁体系。
