# 云原生/容器化质量看护体系调研

**调研日期**：2026-12-25　**范围**：云原生/容器化领域的供应链安全、策略即代码与运行时安全、渐进式交付、混沌工程、可观测性与 AIOps、AI 工作负载、平台工程与多集群/灾备/成本。
**标注**：未注明"判断"者为已公开事实并附链接；"判断"为作者观点；仅有搜索摘要或会议转述者已注明。

## 一、摘要（关键发现）

1. **K8s 成为 AI 基础设施，看护对象扩展到模型/数据/Agent**。CNCF 2025 调查（628 名受访者）显示 98% 组织采用云原生、82% 容器用户在 production 运行 K8s（2023 年 66%）、66% 在 K8s 上跑生成式 AI；47% 文化阻力居首，同时 47% 很少部署 AI 模型、52% 不训练模型。[CNCF 调查](https://www.cncf.io/announcements/2026/01/20/kubernetes-established-as-the-de-facto-operating-system-for-ai-as-production-use-hits-82-in-2025-cncf-annual-cloud-native-survey/) [报告 PDF](https://linuxfoundation.org/hubfs/Research%20Reports/CNCF_Annual_Survey_Report_1.15.26.pdf)
2. **供应链从最佳实践变为合规+证据链**。EO 14028 与 NTIA 最小要素（2021）开启 SBOM 时代；CISA 2025 草案与 CISA/NSA 联合 19 方"共同愿景"（2025-09）推动其动态化、国际化；CRA 2024-12-10 生效，报告义务 2026-09-11 适用、其余 2027-12-11 全面适用。[CRA 时间线](https://cra.nbu.gov.sk/en/getting-started/dates/) [共同愿景](https://www.cisa.gov/news-events/news/cisa-nsa-and-19-international-partners-release-shared-vision-software-bill-materials-cybersecurity)
3. **SLSA+in-toto+Sigstore+工作负载身份构成可验证供应链**。SLSA v1.2（2025-11）含 Build/Source 双轨与 VSA；in-toto 于 2025-04-23 从 CNCF 毕业；Sigstore 于 2024-03 在 OpenSSF 毕业；SPIFFE/SPIRE 于 2022-09-20 从 CNCF 毕业；K8s 发布已用 cosign 无密钥签名并生成 SLSA 证明与 SBOM。[SLSA v1.2](https://slsa.dev/spec/v1.2/) [in-toto](https://www.cncf.io/announcements/2025/04/23/cncf-announces-graduation-of-in-toto-security-framework-enhancing-software-supply-chain-integrity-across-industries/) [K8s 签名](https://kubernetes.io/docs/tasks/administer-cluster/verify-signed-artifacts/)
4. **策略即代码成为自动门禁执行面**。K8s 1.30 VAP GA、1.25 起内置 PSA；Kyverno 于 2026-03-24 从 CNCF 毕业；OPA/Gatekeeper 负责准入与存量审计；Falco（2024-02 毕业）与 Tetragon eBPF 覆盖运行时。[Kyverno 毕业](https://www.cncf.io/announcements/2026/03/24/cloud-native-computing-foundation-announces-kyvernos-graduation/) [Falco 毕业](https://www.cncf.io/announcements/2024/02/29/cloud-native-computing-foundation-announces-falco-graduation/)
5. **渐进式交付与 SLO 门禁已工程化**。Argo CD 覆盖受访集群近 60%、NPS 79（2025-07）；Argo Rollouts/Flagger 以分析模板与指标循环自动暂停、提升或回滚；OpenFeature 于 2025-04 进入 CNCF 孵化。[Argo CD 调查](https://www.cncf.io/announcements/2025/07/24/cncf-end-user-survey-finds-argo-cd-as-majority-adopted-gitops-solution-for-kubernetes/) [Argo Rollouts](https://argoproj.github.io/argo-rollouts/features/analysis/)
6. **混沌工程走向标准分级与 ML 管道化**。Chaos Mesh、LitmusChaos 覆盖 K8s 故障注入，AWS FIS 提供托管实验；信通院 YD/T 6485-2025《混沌工程能力成熟度模型》于 2025-07-02 发布、2025-11-01 实施，CEMM 分 3 域 5 级。[YD/T 6485](https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html) [CEMM](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407)
7. **可观测性升级为 AI 决策与操作层**。OTel 于 2026-05-21 成为 CNCF 毕业项目，GenAI/MCP/Feature Flag 语义约定扩展；KubeCon NA 2025 主线是"AI 成为操作者"，Salesforce 在 1,400 个集群用多 Agent 诊断并回滚升级（据 InfoQ 转述）；但 LLM 全自动 RCA 尚不成熟，自愈须有最小权限、可逆、审批与审计护栏。[OTel 毕业](https://opentelemetry.io/blog/2026/otel-graduates/) [KubeCon 观察](https://rootly.com/blog/5-takeaways-from-kubecon-2025-atlanta)
8. **AI 工作负载需独立的推理 SLO、评测/护栏与 AI 供应链**。K8s 1.34 DRA GA、Kueue、KServe（2025-11 孵化）、Gateway API Inference Extension、vLLM 指标构成推理栈；CNCF AI Conformance 于 2025-11-11 启动、2026-03 认证平台数近翻倍；模型/数据需 BOM 与签名（SPDX/CycloneDX AI profile、OpenSSF OMS）；提示注入与 MCP 工具滥用是新增攻击面。[AI Conformance](https://www.cncf.io/announcements/2025/11/11/cncf-launches-certified-kubernetes-ai-conformance-program-to-standardize-ai-workloads-on-kubernetes/) [OMS](https://openssf.org/blog/2025/06/25/an-introduction-to-the-openssf-model-signing-oms-specification/)

## 二、特殊挑战与总体框架

云原生质量看护有六类挑战：变更高频使爆炸半径与回滚速度成为核心；供应链长且动态；配置即代码使配置与策略成为主要故障与风险源；多租户共享内核与网络带来横向移动、逃逸与密钥滥用风险；分布式异步/重试/级联故障只在真实流量与故障注入下暴露；AI 工作负载的非确定性、漂移、GPU 稀缺与 token 级 SLO 超出传统测试。[CNCF 调查](https://linuxfoundation.org/hubfs/Research%20Reports/CNCF_Annual_Survey_Report_1.15.26.pdf) [TAG Security v2](https://tag-security.cncf.io/blog/software-supply-chain-security-best-practices-v2/)

**判断**：云原生质量看护的本质是用可执行策略与可验证证据，把供应链、配置、运行时与模型四类不确定性约束在可接受的爆炸半径内。参考架构分六层：身份与信任、供应链与工件、策略即代码、渐进交付与 SLO 门禁、韧性验证、可观测与 AgentOps；治理层贯穿证据链与反馈飞轮（表 1）。闭环为：需求/设计把合规与风险转成策略、评测集与实验假设 → 构建生成 SBOM/证明并签名 → 准入验证证明与策略 → 发布按 SLO/错误预算渐进放量并自动暂停/回滚 → 运行以遥测、运行时检测、混沌与 LLM 评测发现偏差 → 复盘回写策略、评测集、实验与 SLO。

## 三、供应链安全：SBOM、SLSA、Sigstore、attestation 与零信任身份

**合规驱动**。EO 14028（2021-05-12）要求 SBOM 透明；NTIA 于 2021-07-12 给出最小要素；CISA 于 2025-08 发布《2025 SBOM 最小要素》征求意见稿，推动 SBOM 从静态清单转为动态可操作数据源；2025-09-03 CISA 与 NSA 联合 19 方发布"SBOM 共同愿景"。[NTIA](https://www.ntia.doc.gov/files/ntia/publications/sbom_minimum_elements_report.pdf) [CISA 2025](https://www.cisa.gov/sites/default/files/2025-08/2025_CISA_SBOM_Minimum_Elements.pdf) [共同愿景](https://www.cisa.gov/news-events/news/cisa-nsa-and-19-international-partners-release-shared-vision-software-bill-materials-cybersecurity) CRA（EU 2024/2847）要求机器可读 SBOM 至少覆盖顶层依赖，报告义务 2026-09-11 适用、其余 2027-12-11 全面适用。[CRA](https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32024R2847) 国内已实施 GB/T 43698-2024（2024-11-01）与 T/CCSA 569-2024（2025-01-01），TC260 于 2025-01 下达《软件物料清单数据格式》国标计划。[GB/T 43698](https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=94FEB278E715BD48566C48804F1A56EC) [T/CCSA 569](https://www.ccsa.org.cn/standardDetail/?standardNum=T%2FCCSA%20569-2024) [TC260](https://www.tc260.org.cn/tc260/tzgg/202501/95831e8e317f40d7aa284701b1ce012d.shtml)

**格式与标准**。SPDX 3.0（2024-04-16）引入 profile 并含 AI/Dataset 支持；CycloneDX 1.7（2025-12）成为 ECMA-424 第 2 版并支持 ML-BOM。[SPDX](https://www.linuxfoundation.org/press/spdx-3-revolutionizes-software-management-in-systems-with-enhanced-functionality-and-streamlined-use-cases) [ECMA-424](https://ecma-international.org/publications-and-standards/standards/ecma-424/) CNCF TAG Security《软件供应链安全最佳实践 v2》（2024-11-08）援引 Juniper Research 称 2023 年供应链攻击损失超 450 亿美元、2026 年预计超 800 亿美元，被 NIST SSDF 引用。[TAG Security v2](https://tag-security.cncf.io/blog/software-supply-chain-security-best-practices-v2/)

**SLSA、签名与证明**。SLSA v1.0（2023-04-19）→v1.1（2025-04-21）→v1.2（2025-11-24），分 Build/Source 双轨并推荐 provenance/VSA；[SLSA v1.0](https://slsa.dev/blog/2023/04/slsa-v1-final) [v1.1](https://slsa.dev/blog/2025/04/slsa-v1.1) [v1.2](https://slsa.dev/spec/v1.2/) in-toto 于 2025-04-23 从 CNCF 毕业；[in-toto](https://www.cncf.io/announcements/2025/04/23/cncf-announces-graduation-of-in-toto-security-framework-enhancing-software-supply-chain-integrity-across-industries/) Sigstore（cosign/Fulcio/Rekor）于 2024-03 在 OpenSSF 毕业，提供无长期密钥签名与透明日志。[Sigstore](https://openssf.org/blog/2024/03/20/sigstore-graduates-a-monumental-step-towards-secure-software-supply-chains/) K8s 发布已用 cosign 无密钥签名；kpromo 在 20+ 区域复制签名并生成 SLSA 证明，2026-03 起默认启用。[K8s 签名](https://kubernetes.io/docs/tasks/administer-cluster/verify-signed-artifacts/) [kpromo](https://kubernetes.io/zh-cn/blog/2026/03/17/image-promoter-rewrite/)

**零信任工作负载身份**。NIST SP 800-207（2020-08）确立"不默认信任网络位置、按资源逐请求鉴权"；[NIST ZTA](https://csrc.nist.gov/pubs/sp/800/207/final) SPIFFE/SPIRE 于 2022-09-20 从 CNCF 毕业，签发可验证短时身份、去除共享密钥；[SPIFFE](https://www.cncf.io/announcements/2022/09/20/spiffe-and-spire-projects-graduate-from-cloud-native-computing-foundation-incubator/) 云上用 EKS Pod Identity 把角色绑定到 ServiceAccount，避免长期凭据进容器；[EKS Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) 外部密钥库同步（ESO）与 KMS 加密并用。[ESO](https://tag-security.cncf.io/community/assessments/projects/external-secrets/self-assessment/)

**AI 供应链**。模型、数据集、提示与 Agent 配置成为新"构建产物"：OpenSSF 于 2025-06-25 发布 Model Signing（OMS），配合 CycloneDX ML-BOM 与 SPDX AI profile，可把"模型来源可信"纳入与镜像同一门禁。[OMS](https://openssf.org/blog/2025/06/25/an-introduction-to-the-openssf-model-signing-oms-specification/) [SPDX](https://www.linuxfoundation.org/press/spdx-3-revolutionizes-software-management-in-systems-with-enhanced-functionality-and-streamlined-use-cases)

**闭环与判断**：SBOM/证明生成 → 签名与透明日志 → 制品/模型登记 → 准入验证（Kyverno verifyImages 校验 cosign 签名与 in-toto 证明）→ 运行期持续扫描（Trivy Operator）→ 漏洞/事故回写策略。[Kyverno verifyImages](https://kyverno.io/docs/policy-types/cluster-policy/verify-images/) [Trivy Operator](https://pkg.go.dev/github.com/aquasecurity/trivy-operator) **判断**：签名只证明来源与完整性，不证明安全；须与 SLSA 级别、准入策略、运行时行为联合判定，避免"签过名即安全"的错觉。

## 四、策略即代码与运行时安全

**准入控制**。K8s 1.25 起内置 Pod Security Admission，按命名空间执行 Privileged/Baseline/Restricted 三档 PSS；[PSS](https://kubernetes.io/docs/concepts/security/pod-security-standards/) 1.30 起 ValidatingAdmissionPolicy GA，提供不依赖 webhook 的声明式校验。[VAP GA](https://v1-32.docs.kubernetes.io/blog/2024/04/24/validating-admission-policy-ga/) OPA/Gatekeeper 以 Rego 做校验/变更 webhook 与存量资源审计；[Gatekeeper](https://open-policy-agent.github.io/gatekeeper/website/docs/v3.7.x/) Kyverno 以原生 YAML/CEL 实现 validate/mutate/generate，2026-03-24 从 CNCF 毕业，采用者含 Bloomberg、Coinbase、LinkedIn、Spotify 等。[Kyverno 毕业](https://www.cncf.io/announcements/2026/03/24/cloud-native-computing-foundation-announces-kyvernos-graduation/) 关键是策略库—例外审批—到期回收；缺策略测试、到期与 owner 的策略即代码会沦为 audit 模式与告警疲劳（**判断**）。

**最小权限与扫描**。默认拒绝 NetworkPolicy、最小 RBAC、只读根文件系统、禁特权/hostPath 是 Restricted 档核心，同时应限制 ServiceAccount 令牌自动挂载。[PSS](https://kubernetes.io/docs/concepts/security/pod-security-standards/) [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/) Trivy 覆盖镜像、仓库与 K8s 的 CVE、SBOM、许可证、密钥与配置扫描，Trivy Operator 以 CRD 持续扫描集群。[Trivy](https://www.chainguard.dev/docs/chainguard/containers/security-and-compliance/working-with-scanners/trivy-tutorial.md) [Trivy Operator](https://pkg.go.dev/github.com/aquasecurity/trivy-operator) 扫描分三层：CI 阻断、准入门禁、运行期新增 CVE/漂移，并结合 KEV/VEX 降噪。**判断**：漏洞数量不是质量指标，"高危可利用漏洞修复时长"与"逃逸率"更有意义。

**运行时安全**。Falco 于 2024-02-29 从 CNCF 毕业，是 K8s 事实上的威胁检测引擎，有 30+ 公开采用者与 400% 贡献者增长；[Falco](https://www.cncf.io/announcements/2024/02/29/cloud-native-computing-foundation-announces-falco-graduation/) Tetragon（Cilium 子项目）用 eBPF 做进程/文件/网络可观测与执行时阻断，Splunk 案例显示其替换 3 套旧工具并降低开销。[Splunk](https://www.cncf.io/case-studies/splunk/) 两者应与 SIEM/事件响应联动，把检测结果变成可复盘、可回写规则的证据。**闭环**：合规 → 可测试策略库 → CI 检查 → 准入阻断/告警 → 运行时检测 → 审计/例外 → 复盘更新策略。

## 五、渐进式交付：GitOps、金丝雀/蓝绿、Feature Flag 与 SLO 门禁

**GitOps**。CNCF 2025 Argo CD 调查显示近 60% 受访集群使用 Argo CD、NPS 79；CNCF 2025 年度调查显示 GitOps 采用率从"探索者"的 0% 升至"创新者"的 58%，成熟组织 CI/CD 达 91%。[Argo CD 调查](https://www.cncf.io/announcements/2025/07/24/cncf-end-user-survey-finds-argo-cd-as-majority-adopted-gitops-solution-for-kubernetes/) [CNCF 调查](https://linuxfoundation.org/hubfs/Research%20Reports/CNCF_Annual_Survey_Report_1.15.26.pdf) Git 声明式期望状态提供审计轨迹，漂移检测与自动同步使配置可验证。

**渐进发布与 Feature Flag**。Argo Rollouts 以 Rollout 替代 Deployment，支持 canary/blueGreen，通过 AnalysisTemplate/AnalysisRun 周期查询 Prometheus 指标并据此推进或中止回滚；[Argo Rollouts](https://argoproj.github.io/argo-rollouts/features/analysis/) Flagger 以控制循环逐步切流，按 HTTP 成功率、平均时延、Pod 健康等 KPI 自动提升或中止金丝雀，并支持 A/B 与蓝绿。[Flagger](https://docs.flagger.app/main/usage/deployment-strategies) OpenFeature 于 2025-04 进入 CNCF 孵化，OTel 语义约定已包含 Feature Flag 属性。[OpenFeature](https://openfeature.dev/blog/open-invite-vendor-commitee/) [semconv](https://opentelemetry.io/docs/specs/semconv/) **判断**：Flag 与部署解耦让回滚从分钟级变为秒级，但 Flag 生命周期（命名、owner、过期清理、审计）常被忽视，形成配置债务与安全后门。

**SLO/错误预算门禁**：金丝雀期间错误预算消耗超阈值即暂停/回滚，预算耗尽则冻结高风险发布。Salesforce 的 Agentic AIOps 中 Agent 会在升级异常时回滚，说明"发布—观测—自动回滚"已进入生产闭环（据 InfoQ 转述）；[InfoQ 转述](https://www.infoq.com/news/2025/11/salesforce-self-healing-aiops/) Gremlin 等提出把韧性测试嵌入 AI 编码/Agent 流水线作为阻断性护栏。[Gremlin](https://www.gremlin.com/whitepapers/how-to-build-reliability-guardrails-for-ai-driven-development) **闭环**：Git 声明 → 验证 → 渐进放量 → 指标/预算评估 → 提升/暂停/回滚 → 回写 SLO 与发布策略。核心不是"慢"，而是用真实流量检验假设并限定爆炸半径（**判断**）。

## 六、混沌工程：Chaos Mesh、LitmusChaos、AWS FIS 与 ML 管道

**工具**。Chaos Mesh（2022-02 进入 CNCF 孵化）以 CRD 编排网络、Pod、IO、压力、DNS、时间、内核、JVM、HTTP 等故障；CNCF 2025 调查显示 11% 评估、3% 生产使用；[Chaos Mesh](https://www.cncf.io/blog/2022/02/16/chaos-mesh-moves-to-the-cncf-incubator/) [CNCF 调查](https://linuxfoundation.org/hubfs/Research%20Reports/CNCF_Annual_Survey_Report_1.15.26.pdf) LitmusChaos（2022-01 孵化）提供实验库与工作流，2026-10 推出面向开发者与 Agent 的 litmus-lite，把故障注入前移到开发/CI；[Litmus](https://www.cncf.io/blog/2026/08/06/litmuschaos-q1-q2-2026-update-community-contributions-and-project-progress/) [litmus-lite](https://litmuschaos.io/blog/break-it-before-you-merge-it-introducing-litmus-lite-4bo2) AWS Fault Injection Service 提供托管故障注入与停止条件。[AWS FIS](https://docs.aws.amazon.com/fis/latest/userguide/what-is.html)

**中国实践与标准化**。信通院 2021 年成立稳定性保障实验室；2025 年发布 CCSA 标准 YD/T 6485-2025《混沌工程能力成熟度模型》（2025-07-02 发布、2025-11-01 实施），推动 5 项 CCSA 标准立项与 1 项 ITU 国际标准；CEMM 分工程熟练度、应用成效度、组织建设度三域与初始/基础/全面/优秀/卓越五级。[YD/T 6485](https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html) [CEMM](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407) [信通院 2025 总结](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247493058&idx=1&sn=1b8b605cc21e6487c2fcc4ef00502ec9) 2025 上半年可信云评估中，中电金信"源启混沌工程平台"通过混沌工程平台能力要求，农业银行分布式核心系统通过 Q/KXY SS003-2024《服务韧性工程（SRE）能力要求》卓越级。[可信云结果](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247492693&idx=1&sn=563276d80c03787f5aa646db72122a8b) [农行](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247492874&idx=1&sn=4cd601726424d448def1f47871bdc8e2) 实验室还推进《运维智能体（SRE Agent）技术能力要求》《AI 云智能体运维（AgentOps）标准体系》《面向 LLM 应用的可观测性能力要求》等标准。[信通院](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247493058&idx=1&sn=1b8b605cc21e6487c2fcc4ef00502ec9)

**ML 管道与静默失败**。ML 故障常不抛错：特征过期、重训数据损坏、训练/推理特征不一致、模型版本错配，会持续输出"看起来正常"的错误结果。[The New Stack](https://thenewstack.io/why-you-should-break-your-ml-pipelines-on-purpose/) Google《ML Test Score》提出数据、模型、基础设施、监控各 7 项共 28 项测试；[ML Test Score](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/) 早期《机器学习系统的隐藏技术债》亦指出"静默失败"与数据依赖风险。[Hidden Debt](https://papers.nips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems.pdf) AWS 金融行业 Lens 建议开展生成式 AI 专项混沌工程，覆盖模型 API 失败、限流、质量退化与偏见放大。[AWS FSI Lens](https://docs.aws.amazon.com/pdfs/wellarchitected/latest/financial-services-industry-lens/wellarchitected-financial-services-industry-lens.pdf) **判断**：ML/LLM 混沌应把数据与模型纳入稳态假设：注入数据延迟/缺失/漂移、特征服务降级、推理超时、模型版本回退、检索/工具返回投毒，并验证评测集与业务指标是否触发停止条件。

**闭环**：事故复盘/依赖拓扑/合规要求生成假设 → 按爆炸半径与停止条件执行 → 观测稳态与护栏 → 修复并固化为回归实验 → 更新 SLO/runbook。价值在于把系统对故障的响应变成可度量、可审计、可持续验证的证据（**判断**）。

## 七、可观测性、AIOps 与"AI 作为操作者"

**统一遥测**。OTel 于 2026-05-21 成为 CNCF 毕业项目，统一 traces/metrics/logs（并扩展 profiles）与语义约定，当前 semconv 1.46.0 已含 GenAI、MCP、Feature Flag 属性；[OTel 毕业](https://opentelemetry.io/blog/2026/otel-graduates/) [semconv](https://opentelemetry.io/docs/specs/semconv/) Prometheus + Grafana 仍是指标与可视化事实标准，eBPF 侧 Falco/Tetragon/Cilium 提供内核级低开销可观测。[Falco](https://www.cncf.io/announcements/2024/02/29/cloud-native-computing-foundation-announces-falco-graduation/) [Splunk](https://www.cncf.io/case-studies/splunk/)

**LLM RCA 与多 Agent 运维**。KubeCon NA 2025 复盘把"AI 不再只是助手而是操作者"列为首要趋势：它能扩缩容、回滚坏发布、迁移节点、开事故并更新状态页；平台工程转向 AI-native，可观测性成为"AI 决策引擎"，可靠性聚焦 GPU、数据与模型端点，安全治理成为可靠性前提。[Rootly](https://rootly.com/blog/5-takeaways-from-kubecon-2025-atlanta) Salesforce 在 Hyperforce（AWS/GCP/阿里云）运营 1,400 个集群、数百万 Pod、40+ Operator、200+ 监控插件，用多 Agent 从遥测取证、诊断并执行回滚以缩短 MTTI/MTTR（据 InfoQ 转述）。[InfoQ 转述](https://www.infoq.com/news/2025/11/salesforce-self-healing-aiops/) 开源侧 K8sGPT、HolmesGPT（ReAct）、Kagent（2025-03 推出，原生 OTel/MCP）把 Agent 接入集群与工具链。[K8sGPT](https://k8sgpt.ai/) [HolmesGPT](https://www.cncf.io/blog/2026/01/07/holmesgpt-agentic-troubleshooting-built-for-the-cloud-native-era/) [Kagent](https://www.cncf.io/blog/2025/08/19/celebrating-100-days-of-kagent/) 但 APSys 2025 对 LLM 全自动微服务 RCA 的系统评估显示该方向仍活跃而未成熟。[APSys 2025](https://dl.acm.org/doi/10.1145/3725783.3764388)

**MCP 运维与安全**。AKS MCP Server 让 Copilot/Claude 对 AKS 诊断、CRUD 并操作多集群 Fleet；[AKS MCP](https://learn.microsoft.com/en-us/azure/aks/aks-model-context-protocol-server) OpenCost 于 2025 年推出 AI-ready MCP server；[OpenCost](https://www.cncf.io/blog/2026/01/12/opencost-reflecting-on-2025-and-looking-ahead-to-2026/) 风险同步放大：CVE-2025-66404 显示 mcp-server-kubernetes 2.9.8 之前的 `exec_in_pod` 可被直接/间接提示注入用于命令注入，[CVE-2025-66404](https://vulnerability.circl.lu/vuln/brew-mcp-server-kubernetes-cve-2025-66404) 微软零信任文档记录了 MCP "rug-pull"（工具定义批准后被静默改写），[Microsoft ZT](https://learn.microsoft.com/en-us/security/zero-trust/catalog-ai-attack-techniques/rug-pull-attack) IBM 提出 Agentic Networking 以治理 Agent 间、工具与模型流量。[IBM](https://research.ibm.com/publications/agentic-networking-securing-ai-agents-on-kubernetes) **判断**：MCP 运维需默认只读、按工具分级授权（OAuth 2.1）、写操作人工审批/二次确认、干跑与回滚、工具定义与版本签名、全量审计；LLM 自愈必须有自动停止条件。[MCP 授权](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/authorization.md)

**闭环**：遥测 → 检测/告警 → LLM 生成 RCA 与操作建议 → 人审或受限自动执行 → 验证并回滚上一动作 → 复盘更新告警、runbook、策略与评测集；Agent 本身也要评测 RCA 准确率、幻觉率、工具调用正确性与越权率。

## 八、AI 工作负载本身：GPU 调度、推理可观测、评测/护栏与提示注入

**平台与 GPU 调度**。CNCF 于 2025-11-11 启动 Certified Kubernetes AI Conformance，2026-03 认证平台数接近翻倍，v1.35 起加入 Agentic 工作流要求；[AI Conformance](https://www.cncf.io/announcements/2025/11/11/cncf-launches-certified-kubernetes-ai-conformance-program-to-standardize-ai-workloads-on-kubernetes/) [2026 进展](https://www.cncf.io/announcements/2026/03/24/cncf-nearly-doubles-certified-kubernetes-ai-platforms/) 为 AI on K8s 建立可移植性与可靠性基线。K8s 1.34（2025-08）DRA 核心 API GA，可按设备属性、MIG、多节点 NVLink 表达需求；[DRA GA](https://kubernetes.io/blog/2025/09/01/kubernetes-v1-34-dra-updates/) [NVIDIA DRA](https://dra-driver-nvidia-gpu.sigs.k8s.io/dev/docs/) Kueue 管理队列、配额与借用/抢占；[Kueue](https://kueue.sigs.k8s.io/docs/concepts/admission_check/capacity_buffer/) KServe 于 2025-11 进入 CNCF 孵化，统一预测式与生成式推理。[KServe](https://www.cncf.io/blog/2025/11/11/kserve-becomes-a-cncf-incubating-project/)

**推理服务与可观测**。vLLM 原生暴露 Prometheus 指标，覆盖首 token 时延、token 吞吐与 KV 缓存，是推理 SLO 的核心信号；[vLLM](https://docs.vllm.ai/en/v0.31.0/design/metrics/) Gateway API Inference Extension（2025-06）提供模型感知路由与 KV 缓存感知；[Inference Extension](https://kubernetes.io/blog/2025/06/05/introducing-gateway-api-inference-extension/) CNCF 参考架构展示 Envoy AI Gateway + KServe 两级网关，以解决凭据散落、策略不一致与成本失控。[Envoy+KServe](https://www.cncf.io/blog/2025/08/28/building-a-scalable-flexible-cloud-native-genai-platform-with-open-source-solutions/) 语义上，OTel GenAI 约定定义 `gen_ai.*` 属性、Token 用量与评测指标（如 `gen_ai.evaluation.name`），MCP 亦有独立属性组。[GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/) [注册表](https://opentelemetry.io/docs/specs/semconv/registry/attributes/gen-ai/)

**LLM 评测与护栏**。离线侧，UK AISI 的 Inspect 内置 200+ 评测，覆盖基准、红队与 Agent 任务；[Inspect](https://inspect.aisi.org.uk/) LLM-as-judge 是扩展评测主要手段，但 ACL 2025《Judging the Judges》发现 13 个评审模型中仅最强/最大模型与人类较一致，且仍可能相差 5 分；[Judging](https://aclanthology.org/2025.gem-1.33/) 在线侧，Llama Guard 4（2025-04，多模态 12B）与 Prompt Guard 2 做输入/输出安全分类，[Llama Guard 4](https://huggingface.co/blog/llama-guard-4) Azure Prompt Shields 检测越狱与对抗输入，[Prompt Shields](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/concepts/jailbreak-detection) NeMo Guardrails 以 NIM 微服务在 LLM 外编排护栏。[NeMo](https://blogs.nvidia.com.tw/blog/nemo-guardrails-nim-microservices/) **判断**：评测必须进入 CI/CD 与发布证据链（golden set、LLM-judge、人评、红队、线上采样），护栏按输入—工具—输出三层部署。

**提示注入与脱敏**。OWASP LLM Top 10（2025）将提示注入列为 LLM01，并指出 RAG 与微调不能完全缓解；[OWASP](https://genai.owasp.org/llm-top-10/) 2025 年研究显示 8 种间接提示注入防御在自适应攻击下均被绕过、攻击成功率超 50%（据论文摘要）；[Adaptive Attacks](https://aclanthology.org/2025.findings-naacl.395/) Google DeepMind 的 CaMeL 以控制/数据流分离与能力标签从系统层防御，在 77% 任务上取得安全保证，但业界仍缺大规模可验证落地。[CaMeL](https://ieeexplore.ieee.org/document/11691650/) 数据侧，OTel 明确遥测可能夹带敏感数据的责任边界，redaction processor 提供白名单与掩码，结合 Presidio 等 PII 识别可在网关或 Collector 侧脱敏。[OTel 敏感数据](https://opentelemetry.io/docs/security/handling-sensitive-data/) [redaction processor](https://pkg.go.dev/github.com/open-telemetry/opentelemetry-collector-contrib/processor/redactionprocessor) [Presidio](https://microsoft.github.io/presidio/) **判断**：提示、响应与工具返回默认不应原文入遥测/日志，需分级、采样、脱敏、短保留与访问审计；模型/数据/提示/Agent 配置应与容器一样版本化、签名并附评测报告。

**闭环**：版本化与签名 → 离线评测（golden set + judge + 人评 + 红队）→ 护栏（输入/工具/输出）→ 在线指标（质量、延迟、成本、拒答、注入拦截、漂移）→ 漂移/事故/红队触发再训练与评测集更新。AI 工作负载的质量门禁应是"评测通过 + 护栏命中率 + 推理 SLO + 成本"四位一体（**判断**）。

## 九、平台工程、多集群/多区域/灾备与成本

**平台工程**。DORA 指出到 2025 年平台工程采用已近普及，约 90% 组织报告使用；[DORA Platform](https://dora.dev/capabilities/platform-engineering/) CNCF 平台工程成熟度模型从投入、采用、接口、运营、度量的五方面分四阶段评估，多数团队停留在第二阶段；[CNCF 成熟度](https://www.cncf.io/blog/2026/09/01/platform-engineering-maturity-from-toolchain-to-self-service/) Backstage 等开发者门户把服务目录、Golden Path 与脚手架产品化。[Backstage](https://www.cncf.io/announcements/2026/03/25/cncf-backstage-documentary-highlights-project-evolution-from-development-to-global-open-source-standard-for-platform-engineering/) **判断**：质量门禁若不以平台"铺好的路"提供就会被绕过；应成为平台默认项（默认安全、可观测、带证据）。

**多集群、多区域与灾备**。Karmada 于 2023-12 进入 CNCF 孵化，2025-03 成立 Adopter Group、2025-10 发布 v1.15，用于多集群统一编排与跨集群滚动升级；[Karmada](https://www.cncf.io/blog/2025/03/26/karmada-launches-adopter-group/) Istio ambient 多集群于 2026-03 进入 beta；[Istio](https://www.cncf.io/announcements/2026/03/25/istio-brings-future-ready-service-mesh-to-the-ai-era-with-new-ambient-multicluster-gateway-api-inference-extension-and-more/) Velero 于 2026-03 进入 CNCF Sandbox，支持集群资源与持久卷备份/迁移；[Velero](https://www.broadcom.com/company/news/articles/cloud/2026-kubernetes-ecosystem) Azure 提供 AKS 跨区域恢复。[Azure](https://learn.microsoft.com/en-us/azure/backup/tutorial-restore-aks-backups-across-regions) 国内信通院把应用多活、变更管控、"一云多芯"信创云平台稳定性成熟度纳入稳保体系。[稳保体系](https://mp.weixin.qq.com/s/7nUVU8pSf7D-u4CMG2IY3Q) **判断**：多活/灾备的证据不是架构图，而是定期跨区切换演练的实测 RTO/RPO、数据一致性校验与变更管控记录。

**成本**。FinOps FOCUS 1.2 于 2025-05-29 批准，统一云、SaaS、PaaS 计费并支持发票对账；[FOCUS 1.2](https://www.finops.org/insights/focus-1-2-available/) OpenCost（CNCF 孵化）2025 年发布 11 个版本，推出推理成本追踪与 MCP server。[OpenCost](https://www.cncf.io/blog/2026/01/12/opencost-reflecting-on-2025-and-looking-ahead-to-2026/) **判断**：GPU 时代应把每请求/每 token 成本、GPU 利用率与闲置成本纳入发布门禁与 SLO 复盘。

## 十、参考架构、对比与启示

**表 1 云原生质量看护参考架构**

| 层 | 门禁/动作 | 证据 | 关键度量 |
|---|---|---|---|
| 身份与信任 | 短时凭据、最小权限、零信任分段 | SPIFFE ID、审计日志 | 静态密钥数、越权告警 |
| 供应链与工件 | 构建门：扫描+签名+证明；准入门：验证签名/证明 | SBOM、provenance、签名 | 签名/SBOM 覆盖率、高危修复时长 |
| 策略即代码 | CI 检查、准入阻断、审计 | 策略决策日志、豁免单 | 策略覆盖率、例外数 |
| 运行时安全 | 检测、隔离、阻断 | 运行时事件、扫描报告 | MTTD、逃逸与误报 |
| 渐进交付 | SLO/错误预算门禁、自动暂停/回滚 | 发布分析、变更记录 | 变更失败率、回滚率、MTTR |
| 韧性验证 | 实验准入、爆炸半径、停止条件 | 实验报告、稳态对比 | 实验覆盖、RTO/RPO |
| 可观测与 AgentOps | 告警、RCA、受限自愈 | 遥测、操作审计 | 告警有效性、自愈成功率 |
| 治理与反馈 | 发布冻结、整改、路线图 | 审计包、评测与复盘报告 | 缺陷逃逸、SLO 达成、单位成本 |

**表 2 AI 时代云原生质量看护对比**

| 维度 | 传统云原生质量 | AI 时代云原生质量 |
|---|---|---|
| 看护对象 | 容器、配置、服务 | + 模型/数据/提示/Agent/GPU |
| 供应链 | 镜像扫描、签名 | SBOM+SLSA+AI BOM+模型签名+数据集溯源 |
| 测试/验证 | 单测、集成、混沌 | + LLM 评测、红队、数据/特征混沌、漂移验证 |
| 发布 | 金丝雀+人工判断 | SLO/错误预算+自动分析+Agent 辅助/自动回滚 |
| 运行 | 监控告警、值班 | 统一语义+LLM RCA+MCP 工具+受限自愈+人在环 |
| 度量 | 可用性、变更失败率、MTTR | + 评测通过率、注入拦截率、每 token 成本、GPU 利用率、证据覆盖率 |

**启示（判断）**
1. **先建证据链，再堆工具**：SBOM、签名、证明、策略日志、发布分析、评测报告与复盘串成可审计的"质量证据包"，是应对 CRA 与内审的共同底座。
2. **三道自动门禁 + 到期例外**：构建门（扫描/签名/证明）、准入门（验证/策略/PSA）、发布门（SLO/错误预算/渐进分析）；例外须有 owner 与到期日，发布、自愈、告警、混沌共用同一套 SLI/SLO。
3. **混沌与评测常态化**：K8s 故障、ML 静默失败、提示注入/工具滥用、GPU/推理过载进入定期实验，结果回写 runbook、SLO 与评测集。
4. **Agent 按"不可信代码 + 特权操作者"双重治理**：最小权限、默认只读、写操作审批/回滚、工具签名与变更监控、全量审计；MCP 不应成为绕过 RBAC/策略的旁路。
5. **平台化与合规并行**：以内部开发者平台承载 Golden Path 与门禁；对接信通院稳保体系/CEMM、GB/T 43698、T/CCSA 569 与 TC260 SBOM 国标；出海产品把 CRA 的 SBOM 与报告时限纳入发布日历。

**局限**：公开资料存在厂商宣传与幸存者偏差；Salesforce 等为会议转述，未见完整量化报告；国内实践公开细节有限；LLM RCA/自愈等快速演进，结论需更新。

## 参考文献

**标准、监管与合规**
- 欧盟《网络韧性法案》Regulation (EU) 2024/2847：https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A32024R2847 ；实施时间线：https://cra.nbu.gov.sk/en/getting-started/dates/
- 美国 EO 14028 与 NTIA SBOM 最小要素：https://www.ntia.doc.gov/files/ntia/publications/sbom_minimum_elements_report.pdf ；https://www.govinfo.gov/content/pkg/FR-2021-06-02/html/2021-11592.htm
- CISA《2025 SBOM 最小要素》公开征求意见稿：https://www.cisa.gov/sites/default/files/2025-08/2025_CISA_SBOM_Minimum_Elements.pdf
- CISA/NSA 与 19 方"SBOM 共同愿景"：https://www.cisa.gov/news-events/news/cisa-nsa-and-19-international-partners-release-shared-vision-software-bill-materials-cybersecurity
- NIST SP 800-207 零信任架构：https://csrc.nist.gov/pubs/sp/800/207/final ；NIST SSDF（SP 800-218）：https://csrc.nist.gov/pubs/sp/800/218/final
- SLSA 规范与发布：https://slsa.dev/spec/v1.2/ ；https://slsa.dev/blog/2025/04/slsa-v1.1 ；https://slsa.dev/blog/2023/04/slsa-v1-final
- SPDX 3.0：https://www.linuxfoundation.org/press/spdx-3-revolutionizes-software-management-in-systems-with-enhanced-functionality-and-streamlined-use-cases ；CycloneDX/ECMA-424：https://ecma-international.org/publications-and-standards/standards/ecma-424/
- OpenSSF Model Signing（OMS）：https://openssf.org/blog/2025/06/25/an-introduction-to-the-openssf-model-signing-oms-specification/
- 中国 GB/T 43698-2024：https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=94FEB278E715BD48566C48804F1A56EC
- 中国 T/CCSA 569-2024：https://www.ccsa.org.cn/standardDetail/?standardNum=T%2FCCSA%20569-2024
- 全国网安标委 SBOM 国标计划：https://www.tc260.org.cn/tc260/tzgg/202501/95831e8e317f40d7aa284701b1ce012d.shtml
- YD/T 6485-2025《混沌工程能力成熟度模型》：https://www.spc.org.cn/online/c885fd3906c72d90dcc3b7f0e3bff6a6.html

**CNCF/开源官方资料**
- CNCF 2025 年度云原生调查：https://www.cncf.io/announcements/2026/01/20/kubernetes-established-as-the-de-facto-operating-system-for-ai-as-production-use-hits-82-in-2025-cncf-annual-cloud-native-survey/ ；报告：https://linuxfoundation.org/hubfs/Research%20Reports/CNCF_Annual_Survey_Report_1.15.26.pdf
- CNCF TAG Security《软件供应链安全最佳实践 v2》：https://tag-security.cncf.io/blog/software-supply-chain-security-best-practices-v2/
- in-toto 毕业：https://www.cncf.io/announcements/2025/04/23/cncf-announces-graduation-of-in-toto-security-framework-enhancing-software-supply-chain-integrity-across-industries/
- SPIFFE/SPIRE 毕业：https://www.cncf.io/announcements/2022/09/20/spiffe-and-spire-projects-graduate-from-cloud-native-computing-foundation-incubator/
- Sigstore 毕业（OpenSSF）：https://openssf.org/blog/2024/03/20/sigstore-graduates-a-monumental-step-towards-secure-software-supply-chains/
- Kubernetes 签名验证：https://kubernetes.io/docs/tasks/administer-cluster/verify-signed-artifacts/ ；kpromo 重写：https://kubernetes.io/zh-cn/blog/2026/03/17/image-promoter-rewrite/
- Kyverno 毕业：https://www.cncf.io/announcements/2026/03/24/cloud-native-computing-foundation-announces-kyvernos-graduation/ ；verifyImages：https://kyverno.io/docs/policy-types/cluster-policy/verify-images/
- Falco 毕业：https://www.cncf.io/announcements/2024/02/29/cloud-native-computing-foundation-announces-falco-graduation/
- Splunk × Tetragon 案例：https://www.cncf.io/case-studies/splunk/
- Kubernetes Pod Security Standards：https://kubernetes.io/docs/concepts/security/pod-security-standards/ ；ValidatingAdmissionPolicy GA：https://v1-32.docs.kubernetes.io/blog/2024/04/24/validating-admission-policy-ga/
- Argo CD 2025 用户调查：https://www.cncf.io/announcements/2025/07/24/cncf-end-user-survey-finds-argo-cd-as-majority-adopted-gitops-solution-for-kubernetes/
- Argo Rollouts 分析：https://argoproj.github.io/argo-rollouts/features/analysis/ ；Flagger：https://docs.flagger.app/main/usage/deployment-strategies
- OpenFeature：https://openfeature.dev/blog/open-invite-vendor-commitee/
- Chaos Mesh 进入孵化：https://www.cncf.io/blog/2022/02/16/chaos-mesh-moves-to-the-cncf-incubator/ ；LitmusChaos：https://www.cncf.io/blog/2026/08/06/litmuschaos-q1-q2-2026-update-community-contributions-and-project-progress/
- OpenTelemetry 毕业：https://opentelemetry.io/blog/2026/otel-graduates/ ；语义约定：https://opentelemetry.io/docs/specs/semconv/ ；GenAI：https://opentelemetry.io/docs/specs/semconv/gen-ai/ ；敏感数据：https://opentelemetry.io/docs/security/handling-sensitive-data/
- HolmesGPT：https://www.cncf.io/blog/2026/01/07/holmesgpt-agentic-troubleshooting-built-for-the-cloud-native-era/ ；Kagent：https://www.cncf.io/blog/2025/08/19/celebrating-100-days-of-kagent/
- KServe 孵化：https://www.cncf.io/blog/2025/11/11/kserve-becomes-a-cncf-incubating-project/
- Kubernetes AI Conformance：https://www.cncf.io/announcements/2025/11/11/cncf-launches-certified-kubernetes-ai-conformance-program-to-standardize-ai-workloads-on-kubernetes/ ；2026 进展：https://www.cncf.io/announcements/2026/03/24/cncf-nearly-doubles-certified-kubernetes-ai-platforms/
- Kubernetes 1.34 DRA GA：https://kubernetes.io/blog/2025/09/01/kubernetes-v1-34-dra-updates/ ；Gateway API Inference Extension：https://kubernetes.io/blog/2025/06/05/introducing-gateway-api-inference-extension/
- Envoy AI Gateway + KServe 参考架构：https://www.cncf.io/blog/2025/08/28/building-a-scalable-flexible-cloud-native-genai-platform-with-open-source-solutions/
- OpenCost 2025 回顾：https://www.cncf.io/blog/2026/01/12/opencost-reflecting-on-2025-and-looking-ahead-to-2026/
- Karmada：https://www.cncf.io/blog/2025/03/26/karmada-launches-adopter-group/ ；Istio 2026：https://www.cncf.io/announcements/2026/03/25/istio-brings-future-ready-service-mesh-to-the-ai-era-with-new-ambient-multicluster-gateway-api-inference-extension-and-more/
- CNCF 平台工程成熟度：https://www.cncf.io/blog/2026/09/01/platform-engineering-maturity-from-toolchain-to-self-service/ ；Backstage：https://www.cncf.io/announcements/2026/03/25/cncf-backstage-documentary-highlights-project-evolution-from-development-to-global-open-source-standard-for-platform-engineering/
- DORA 平台工程能力：https://dora.dev/capabilities/platform-engineering/
- FinOps FOCUS 1.2：https://www.finops.org/insights/focus-1-2-available/
- Velero 进入 CNCF Sandbox（Broadcom）：https://www.broadcom.com/company/news/articles/cloud/2026-kubernetes-ecosystem

**论文、报告与会议**
- Zhan et al., Adaptive Attacks Break Defenses Against Indirect Prompt Injection Attacks on LLM Agents, NAACL Findings 2025：https://aclanthology.org/2025.findings-naacl.395/
- Deb et al., Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges, ACL GEM 2025：https://aclanthology.org/2025.gem-1.33/
- CaMeL（IEEE）：https://ieeexplore.ieee.org/document/11691650/
- APSys 2025, Between Promise and Pain: The Reality of Automating Failure Analysis in Microservices with LLMs：https://dl.acm.org/doi/10.1145/3725783.3764388
- Breck et al., The ML Test Score (Google, 2017)：https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/
- Sculley et al., Hidden Technical Debt in Machine Learning Systems (NeurIPS 2015)：https://papers.nips.cc/paper/5656-hidden-technical-debt-in-machine-learning-systems.pdf
- AWS Well-Architected Financial Services Industry Lens（含生成式 AI 混沌建议）：https://docs.aws.amazon.com/pdfs/wellarchitected/latest/financial-services-industry-lens/wellarchitected-financial-services-industry-lens.pdf
- UK AISI Inspect：https://inspect.aisi.org.uk/
- OWASP Top 10 for LLM Applications 2025：https://genai.owasp.org/llm-top-10/
- Llama Guard 4：https://huggingface.co/blog/llama-guard-4

**行业报道与国内实践**
- Rootly, KubeCon NA 2025 观察：https://rootly.com/blog/5-takeaways-from-kubecon-2025-atlanta
- InfoQ, Salesforce Self-Healing AIOps and Agentic AI：https://www.infoq.com/news/2025/11/salesforce-self-healing-aiops/
- The New Stack, Why You Should Break Your ML Pipelines on Purpose：https://thenewstack.io/why-you-should-break-your-ml-pipelines-on-purpose/
- Gremlin, Reliability Guardrails for AI-Driven Development：https://www.gremlin.com/whitepapers/how-to-build-reliability-guardrails-for-ai-driven-development
- 信通院稳定性保障实验室 2025 总结：http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247493058&idx=1&sn=1b8b605cc21e6487c2fcc4ef00502ec9
- 2025 上半年可信云·系统稳定性评估结果：http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247492693&idx=1&sn=563276d80c03787f5aa646db72122a8b
- 农业银行分布式核心系统 SRE 卓越级认证：http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247492874&idx=1&sn=4cd601726424d448def1f47871bdc8e2
- 信通院稳保体系评估：https://mp.weixin.qq.com/s/7nUVU8pSf7D-u4CMG2IY3Q
- AKS MCP Server：https://learn.microsoft.com/en-us/azure/aks/aks-model-context-protocol-server
- CVE-2025-66404：https://vulnerability.circl.lu/vuln/brew-mcp-server-kubernetes-cve-2025-66404
- Microsoft Zero Trust, Rug-Pull Attack：https://learn.microsoft.com/en-us/security/zero-trust/catalog-ai-attack-techniques/rug-pull-attack
- IBM Research, Agentic Networking: Securing AI Agents on Kubernetes：https://research.ibm.com/publications/agentic-networking-securing-ai-agents-on-kubernetes
