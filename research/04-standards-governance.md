# 标准、监管、治理与评测框架：AI 时代质量看护的规则底座

**调研简报 04**｜2026-12-25｜标准与治理研究员

> 公开资料截至 2026-12-25。事实附来源；判断以“判断”标明；未直接抓取原文的 PDF/付费标准标注“转引/据摘要”。

## 摘要：7 条关键发现

1. **2026 年是监管换挡年。** [SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm)（2026-04-17，[OCC 2026-13](https://occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html) 与 FDIC FIL 同步）取代 SR 11-7，并排除生成式/智能体 AI；欧盟 [Reg 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng)（2026-07-27 生效）将 Annex III 高风险义务延至 2027-12-02；中国 [NFRA 金发〔2026〕8 号](https://www.hnswjrb.gov.cn/2026/08-26/3657373.html)（2026-06-18，32 条）成为银行业保险业首份 AI 专项监管文件。
2. **“可审计证据”成为合规核心。** AI Act 以 Art. 9–17、27、72–73 要求风险、数据、文档、日志、透明、人工监督、鲁棒性、QMS、FRIA 与上市后监测；NFRA 要求应用清单、五维分级、人工复核、日志≥业务存续期、定期算法审计与报告；DORA 要求重要实体至少每三年 TLPT。
3. **中国形成“法律—监管文件—国家/行业/团体标准”矩阵。** 数据三法、生成式 AI 暂行办法、标识办法与强制性 GB 45438-2025 是底线；GB/T 45654/45288/45081、JR/T 0221、T/BFIA 056、TR/CBA 228、“3+12+X”、YD/T 6485 提供标尺。
4. **国际标准是通用骨架。** ISO 25010:2023（九特性）、25059、TS 25058、29119/TR 29119-11、42001（38 控制/9 域）/42006:2025；NIST AI RMF、GenAI Profile（600-1）与 SI RMF 2.0 草案；OECD 原则（2024 更新）；TMMi v2.0、CT-AI 2.0、CMMI V3.0。
5. **LLM/Agent 评测走向工程化。** golden set、LLM-as-judge（有偏）、human eval、RAG 忠实度、幻觉检测、红队/注入、工具调用与 Agent 轨迹（pass^k、Agent-as-a-Judge、AgentRewardBench）分层组合；尚无公认 Agent 评测标准。
6. **Agent 治理成为独立议题。** 信通院《驾驭工程》（2026-09）提出连接、编排、循环、效能、安全、评估优化六能力，基础/执行/保障/进化四层与 L1–L5，强调执行与评估隔离、全链路审计；对应 OWASP LLM Top 10 2025、NIST AI 100-2。
7. **强制与最佳实践须分层。** 42001 认证≠合规；欧盟成本口径为单系统合规 €6,000–7,000、符合性评估 €3,000–7,500、审计 €1,000–2,000/天，SWD(2025) 836 估文档/信息行政负担约 €8,000/系统；建议以“标准—环节—证据”映射与证据复用降本。

## 一、软件质量与测试标准

**质量模型。** [ISO/IEC 25010:2023](https://www.iso.org/standard/78176.html) 将产品质量模型更新为九项特性：功能适合性、性能效率、兼容性、交互能力、可靠性、安全性（security）、可维护性、灵活性、安全（safety）；相较 2011 版，usability 改为 interaction capability、portability 并入 flexibility、新增 safety（ISO 官网抓取受限，据 [AS/NZS 采用页](https://store.standards.org.au/reader/as-nzs-iso-iec-25010-2025?preview=1)、[NEN 预览](https://www.nen.nl/en/norm/pdf/preview/document/318088/)与研究文献）。[ISO/IEC 25059:2023](https://www.iso.org/standard/80655.html) 是面向 AI 系统的 SQuaRE 扩展质量模型，补充鲁棒性、透明性、可解释性、公平性等 AI 特有（子）特性；[ISO/IEC TS 25058:2024](https://www.iso.org/standard/82570.html) 提供 AI 质量评价指南。**判断：** 对 LLM，可将九特性操作化为任务正确性/拒答恰当性、时延与 token 成本、系统集成、交互可理解性、多次运行一致性（pass^k）、抗提示注入、prompt/模型可维护性、模型路由灵活性、护栏与人工兜底（作者映射，非标准原文）。

**测试与组织能力。** [ISO/IEC/IEEE 29119-1:2022](https://www.iso.org/standard/81291.html) 给出测试通用概念；[ISO/IEC TR 29119-11:2020](https://www.iso.org/fr/standard/79016.html) 聚焦 AI 测试，核心难点是非确定性输出下的测试预言（oracle）与验收标准。ISTQB 于 2026-04 发布 [CT-AI 2.0](https://istqb.org/istqb-releases-certified-tester-ai-testing-ct-ai-syllabus-version-2-0/)：由 11 章精简为 7 章，新增生成式 AI/LLM 测试（含探索式测试与红队），把“用 AI 做测试”移入 CT-GenAI。TMMi v2.0（2026-06）引入 PPT 框架、对齐 CMMI V3.0、附录 A 讨论 AI 与测试，R1.3 评估/认证于 2027-08-01 截止（[TMMi](https://www.tmmi.org.cn/tmmi-v2/)）。[CMMI V3.0](https://www.isaca.org/about-us/newsroom/press-releases/2023/isaca-updates-cmmi-model-with-three-new-domains-that-help-organizations-improve-quality)（2023-04）含 Development、Services、People、Security、Safety、Suppliers、Data、Virtual 八领域。**判断：** 认证/成熟度模型适合提升组织能力，不宜直接作为高风险 AI 发布门禁；门禁应基于评测证据与独立模型验证。

**AI 管理体系与治理框架。** [ISO/IEC 42001:2023](https://www.iso.org/standard/81230.html) 是可认证的 AI 管理体系（AIMS），按 PDCA 运行；附录 A 含 38 项控制、分布于 9 个领域（[CSA](https://cloudsecurityalliance.org/blog/2026/07/21/iso-42001-the-importance-of-knowing-your-role-before-building-your-ai-system)）；ISO/IEC 42006:2025 规定认证机构要求（[RSI](https://blog.rsisecurity.com/iso-42001-how-it-works/)）；中国等同采用为 [GB/T 45081-2024](https://std.samr.gov.cn/gb/search/gbDetailed?id=gHMZXbbHJOw%3D&mode=p)。[NIST AI RMF 1.0](https://www.nist.gov/itl/ai-risk-management-framework)（2023-01）以 Govern/Map/Measure/Manage 组织可信 AI 风险治理；[AI 600-1](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence)（2024-07-26）列 12 类生成式 AI 风险与 200+ 行动；[AI 100-2e2023](https://csrc.nist.gov/pubs/ai/100/2/e2023/final) 提供对抗性机器学习分类法；NIST 于 2026-12-09 发布 SI RMF 2.0 草案（征求意见至 2027-02-08）。[OECD AI 原则](https://www.oecd.org/en/topics/sub-issues/ai-principles.html)（2019，2024 更新）含五项价值原则（包容性增长/可持续发展与福祉、以人为本与公平、透明与可解释、稳健/安全与保障、问责）与五项政策建议，47 个司法辖区认可。**判断：** 42001 解决“有无治理体系”，NIST/OECD 解决“风险如何治理”，25059/29119 解决“质量如何定义与验证”，均不替代行业监管。

## 二、金融监管：从原则到证据

### 2.1 欧盟：AI Act、EBA 映射与 DORA

[AI Act](https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng) 对高风险系统要求风险管理（Art. 9）、数据治理（Art. 10）、技术文档（Art. 11）、自动日志（Art. 12）、透明（Art. 13）、人工监督（Art. 14）、准确性/鲁棒性/网络安全（Art. 15）、QMS（Art. 17），以及符合性评估、CE 标识与注册（Art. 43/48/49）。自然人信用评估/评分属 [Annex III 5(b)](https://artificialintelligenceact.eu/annex/3/) 高风险，寿险/健康险风险评估与定价属 5(c)；部署者须保留至少 6 个月日志并报告严重事件（Art. 26），5(b)(c) 场景还须部署前完成 [FRIA（Art. 27）](https://artificialintelligenceact.eu/article/27/)。罚则最高为全球营业额 7% 或 3500 万欧元、3% 或 1500 万欧元（[Reed Smith](https://www.reedsmith.com/articles/entertainment-media-guide-to-ai-three-years-on/regulation-of-ai-in-the-eu/)）。时间线：2024-08-01 生效；2025-02-02 禁止性条款；2025-08-02 GPAI 义务；2026-08-02 Art. 50 透明度与执法条款（[Chambers](https://chambers.com/articles/eu-ai-act-the-latest-compliance-checkpoint)）；[Reg 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng)（2026-07-27 生效）将 Annex III 延至 2027-12-02、Annex I(a) 延至 2028-08-02（[欧委会答复](https://www.europarl.europa.eu/doceo/document/E-10-2026-003572-ASW_EN.pdf)），FRIA 于 2027-12-02 适用，模板草案 2026-12 发布（[Addleshaw Goddard](https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/eu-ai-act-commission-publishes-draft-fundamental-rights-impact-assessment-template/)）。GPAI 行为准则（2025-07-10 终版）为自愿工具，系统性风险推定门槛 10^25 FLOP，要求安全与安保框架（含红队、事件报告）（[欧委会](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai)、[摘要](https://safeguard.sh/resources/blog/gpai-code-of-practice-signatory-landscape-2025)）。

EBA 于 2025-01 设工作组对照 AI Act 与银行/支付业法规（聚焦 5(b)）；2025-11-21 结论为“无重大矛盾”、AI Act 与既有立法互补、暂无需新增或修订 EBA 指南（[EBA 信函](https://eba.europa.eu/sites/default/files/2025-11/2019d1b5-59f8-4149-ad3b-23cfcd4388a1/EBA%20Chair%20letter%20to%20Mr%20Berrigan%20and%20Mr%20Viola%20on%20outcome%20of%20EBA%E2%80%99s%20AI%20Act%20mapping%20exercise.pdf)、[DataGuidance](https://www.dataguidance.com/news/eu-eba-publishes-information-implications-ai-act-eu)）。**判断：** 仅覆盖 5(b)，不应外推至保险、财富管理或通用 GenAI；机构仍须自行映射 CRR/CRD、EBA 贷款指南与 GDPR。

[DORA](https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng) 自 2025-01-17 适用（[BaFin](https://www.bafin.de/SharedDocs/Fragen-antworten/EN/faq-dora/faq-dora_node_en.html)），要求 ICT 风险管理、事件报告、韧性测试与第三方风险管理；重要实体至少每三年开展一次 TLPT，覆盖关键/重要职能并在生产环境实施（[Art. 26](https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R2554&from=FR)）。**判断：** AI 系统同时落入 DORA 与 AI Act，TLPT、事件报告与第三方登记应纳入 AI 证据链。

### 2.2 美国：SR 26-2 取代 SR 11-7

2026-04-17，美联储、OCC、FDIC 联合发布 Revised Guidance on Model Risk Management（[Fed SR 26-2](https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm)、[OCC 2026-13](https://occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html)、[FDIC FIL](https://www.fdic.gov/news/financial-institution-letters/2026/agencies-revise-interagency-model-risk-management-guidance)），即日生效，取代 SR 11-7（2011）与 SR 21-8（2021）。指引适用于总资产超 300 亿美元的银行机构，转向原则导向、与规模/复杂度/模型风险状况匹配的风险为本方法，覆盖模型开发与使用、验证与监测、治理与控制，保留独立验证与“有效挑战”（[FDIC](https://www.fdic.gov/news/press-releases/2026/agencies-issue-revised-model-risk-guidance)）。OCC 明确“生成式 AI 与智能体 AI 模型新颖且快速演进，不在本指引范围内”，但原则仍可参考（[OCC](https://occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html)、[KDOA 简报](https://kdoden.com/KDOA_SR_26-2_Briefing_Banks_Over_30B.pdf)）。**判断：** 美国出现 GenAI/Agentic AI“监管留白”，银行需建立与 SR 26-2 平行的 AI 治理与验证；这是 2026 年美欧路径分化核心。

### 2.3 BIS/FSB 取向

[FSB 2025-11-18 报告](https://www.fsb.org/publications/?dps_paged=2&policy_area%5b0%5d=42)总结 AI 采用、金融稳定含义与监测挑战（定义不一致、数据缺口、第三方集中、羊群行为）；[BIS 2026-01-26 讲话](https://www.bis.org/speeches/20260126-financial-stability-implications-artificial-intelligence-and-digital-finance)强调共同技术依赖、第三方集中、网络与模型治理风险。**判断：** 国际仍以“现行监管框架+加强监测+针对性指引”为主，尚无统一 AI 专项资本或审批规则；跨境机构需按辖区叠加合规。

### 2.4 中国：法律、监管文件与金融标准矩阵

**法律与规章。** 《数据安全法》（2021-09-01）、[《个人信息保护法》](http://www.npc.gov.cn/npc/c2/c30834/202108/t20210820_313088.html)（2021-11-01；含自动化决策、敏感个人信息与影响评估义务）、《网络数据安全管理条例》（国令第 790 号，2025-01-01）构成数据合规底座。[《生成式人工智能服务管理暂行办法》](https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm)（2023-08-15）要求训练数据合法、安全措施、内容标识、投诉与未成年人保护，具有舆论属性/社会动员能力的服务须安全评估与算法备案。《人工智能生成合成内容标识办法》（2025-09-01 施行）与强制性 [GB 45438-2025](https://www.spc.org.cn/online/f32ea2a561f1886cd8d606513512d547.html)（2025-09-01 实施）建立显式/隐式标识；《人工智能安全治理框架》2.0（2025-09）细化风险分类与治理机制（[网信办解读](https://www.cac.gov.cn/2025-09/28/c_1760779758683488.htm)）。

**技术标准。** [GB/T 45654-2025](https://www.tc260.org.cn/upload/2025-06-30/1751257342816036759.pdf)（2025-04-25 发布、2025-11-01 实施）从训练数据安全、模型安全、安全措施三方面提出要求，支撑备案与检测评估（数据来源、训练/输出安全、审计与漏洞修复、后门监测、内容标识、持续监测、更新安全、训练/推理环境隔离）。[GB/T 45288.2-2025](https://www.iscn.org.cn/uploadfile/2025/0702/20250702032621176.pdf)（2025-02-28 发布实施）规定理解与生成能力评测指标、数据集/环境/工具/实施及附录 A 客观/主观（MOS）方法；同系列 .1（通用要求）、.3（服务能力成熟度评估）构成大模型标准族。

**金融监管。** [NFRA 金发〔2026〕8 号（2026-06-18，32 条）](https://www.hnswjrb.gov.cn/2026/08-26/3657373.html)（[答记者问](https://jr.jl.gov.cn/jrzc/zcjd/202606/t20260622_3644044.html)）确立“谁使用谁负责、自主可控、务实高效、安全发展”；要求董事会指定专门委员会，建立覆盖需求分析/数据准备/训练开发/部署运行/维护迭代/评估退出的全生命周期体系；按业务场景重要性、应用规模、对客影响度、模型依赖度、模型复杂度五维分类分级并制定应用清单；涉及资金交易、资产评估、信贷审批、承保理赔、风险管理等及影响金融合约达成的生成式 AI 场景为高风险，须经风委会批准；高风险环节建立人工监督干预、紧急停用与退出条件、备用或人工替代；日志保存不低于业务存续期，关键决策人工复核并完整保留原始数据、推理路径与阈值触发记录；外部生成式模型须经网信备案；面向公众或高风险场景使用生成式 AI 须向 NFRA 报告；建设测试工具链、测评指标与用例集，覆盖基础/金融业务/安全可靠性；定期算法审计；防范提示词注入、思维链注入、多模态攻击、上下文污染，以及智能体数据泄露、记忆污染、身份越权、工具滥用、运行失控。

**行业/团体标准。** [JR/T 0221-2021](https://finance.sina.com.cn/wm/2023-09-22/doc-imznqxqf2118127.shtml)（2021-03-26）从安全性、可解释性、精准性、性能等提出金融算法评价框架，覆盖资金/非资金场景及数据、建模、部署可追溯性。北京金融科技产业联盟 [T/BFIA 056-2025](https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html)（2025-09-23）从系统性、任务能力、安全可信三方面规定 LLM 金融评测方法（工商银行牵头，2025-11-19 发布）；[TR/CBA 228-2025](http://china-cba.net/Uploads/ueditor/file/20260104/695a523decbe5.pdf) 覆盖知识应用、文本理解、内容生成、逻辑推理、AI 智能体与安全防护，引用 GB/T 45288.2-2025。**“3+12+X”有两个口径：** 国金认证（2025-06）指通用基础、安全合规、场景表现 3 方面，12 类能力（信息理解/生成、数理逻辑、行动规划、交互能力及内容/数据/指令/模型/框架安全、金融通识等）、71 个子域，X 为按需场景（[国金认证](http://mp.weixin.qq.com/s?__biz=Mzg2NzU5NjcyMQ==&mid=2247502944&idx=1&sn=3cce5a0ab9bb79e1f2591ed40cdf1e53)）；国家金融与发展实验室《金融业大模型应用指南》（2025-11-19）指体系化测评方法、智能化测评平台、行业化测评数据集 3 项基础，12 项关键能力指标，X 为扩展指标（[移动支付网](https://m.mpaypass.com.cn/news/202512/01095534.html)）。**判断：** 两种口径说明评测仍在收敛，引用须注明版本与发布方，不宜视为单一强制标准；中国已形成“监管定底线、标准给标尺”的协同（[高峰](https://gifts.szu.edu.cn/info/1023/3314.htm)）。

**稳定性与工程能力。** [YD/T 6485-2025《混沌工程能力成熟度模型》](https://std.samr.gov.cn/hb/search/stdHBDetailed?id=3F5A54577028451CE06397BE0A0A269F)（2025-07-02 发布、2025-11-01 实施）以工程熟练度、应用成效度、组织建设度三维度划分初始/基础/全面/优秀/卓越五级；《混沌工程平台能力要求》分基础/增强/先进三级，覆盖基础设施、平台功能/性能与支撑能力近 100 项（[信通院](http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407)）。[信通院《驾驭工程：赋能智能原生软件工程研究报告（2026 年）》](https://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020260928603514637493.pdf)（2026-09）提出连接、编排、循环、效能、安全、评估优化六能力，基础/执行/保障/进化四层，L1–L5（L1 工具接入级、L2 运行底座级，向治理闭环、协同自治、规模生产递进）；强调探索/实现/验证/评估四类智能体分工、执行与评估角色物理隔离、预算超限自动暂停与告警、全链路审计（[解读](https://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247502001&idx=2&sn=00e02881f78f63189cb584a5c20c51e7)）；相关能力成熟度模型标准由信通院联合 30+ 单位编制并评估。**判断：** 可视为 AI 版 TMMi/CMMI 雏形，目前属行业报告/团体标准层面，非强制要求。

## 三、LLM/Agent 评测：方法、指标与证据

**分层与 golden set。** 评测至少六层：语料与数据安全、模型基础能力、金融/业务任务能力、RAG 忠实度、Agent 工具调用与轨迹、安全对抗与运行期行为；GB/T 45288.2、T/BFIA 056、TR/CBA 228 与国金认证框架分层相近。**判断：** golden set 应按风险与任务分层抽样、版本化、标注来源与人工复核、定期污染检查（训练截止时间、公开基准可获取性、是否用于训练），保留生产同分布留出集，业务/模型风险/合规共同签认，失败案例回流；TC260 征求意见稿已提出基准集污染检查与披露（转引，未生效）。

**LLM-as-judge 与 human eval。** LLM-as-judge 可低成本扩展开放评测，但 [Zheng 等（2023）](https://arxiv.org/abs/2306.05685) 证实位置、冗长、自我增强偏差与推理局限；缓解包括交换位置、成对比较、评分细则与参考答案、多裁判投票、人工标注校准；GB/T 45288.2 与 TR/CBA 228 采用 MOS（相关度、完整度、真实性等）加权。**判断：** 高风险场景放行应“人工复核+自动评测”双轨，LLM 裁判仅作筛查/回归信号，并记录裁判模型/提示版本、定期再校准。

**RAG 忠实度与幻觉。** [RAGAS（2023）](https://arxiv.org/abs/2309.15217) 以忠实度（答案是否由检索上下文支持）、答案相关性与上下文相关性做无参考评估；[语义熵（Nature 2024）](https://www.nature.com/articles/s41586-024-07421-0) 以语义层不确定性识别“confabulation”。**判断：** 金融 RAG 应“可引用、可追溯、拒答有据”，把引用覆盖率、忠实度、幻觉率、拒答准确率、人工抽检不一致率纳入门禁，并监控检索库版本与刷新。

**红队、提示注入与工具/轨迹。** [Anthropic 红队研究（2022）](https://arxiv.org/abs/2209.07858) 与 [HarmBench（2024）](https://arxiv.org/abs/2402.04249) 提供红队方法与标准化评测；[OWASP LLM Top 10 2025](https://genai.owasp.org/llm-top-10/) 将提示注入列为 LLM01，并覆盖敏感信息泄露、供应链、投毒、不当输出处理、过度代理（LLM06）、系统提示泄露、向量/嵌入弱点、虚假信息、无界消耗；[NIST AI 100-2e2023](https://csrc.nist.gov/pubs/ai/100/2/e2023/final) 提供对抗性机器学习分类法；[AgentDojo（2024）](https://arxiv.org/abs/2406.13352) 以 97 个任务评测工具调用 Agent 在不可信输出下的注入攻防。工具调用与轨迹方面，[BFCL](https://gorilla.cs.berkeley.edu/leaderboard.html) 覆盖单轮/多轮/智能体、幻觉测量与格式敏感性；[τ-bench](https://arxiv.org/abs/2406.12045) 以工具-智能体-用户交互与策略遵循为核心，提出 pass^k 衡量多次运行可靠性；[Agent-as-a-Judge（ICML 2025）](https://icml.cc/virtual/2025/poster/45485) 用智能体评审中间步骤与需求满足度；[AgentRewardBench（2025）](https://arxiv.org/abs/2504.08942) 评估网页 Agent 轨迹自动评测并指出需人工校准。**判断：** Agent 红队应覆盖直接/间接注入、工具描述投毒、记忆污染、越权调用与数据外泄；控制用最小权限、工具白名单、高风险动作人工确认、数据/指令隔离、输入输出过滤、预算熔断与沙箱；发布门禁同时看任务成功率、pass^k、策略违规率、工具参数正确率、注入成功率与人工接管率，而非仅看单次成功率。

**可解释性、漂移与审计追溯。** AI Act [第 13 条](https://artificialintelligenceact.eu/article/13/)要求向部署者提供透明信息与使用说明，[第 86 条](https://artificialintelligenceact.eu/article/86/)赋予个人就高风险 AI 决策获得解释的权利；NFRA 要求高风险场景制定透明度与可解释性标准，可解释性不足时仅能作为辅助工具并由人工最终决策。但链式思维不等于忠实解释（[Turpin 2023](https://arxiv.org/abs/2305.04388)；[Anthropic 2025](https://www.anthropic.com/research/reasoning-models-dont-say-think)），应记录可验证证据（检索引用、特征/规则触发、阈值与人工决定）。AI Act 要求上市后监测（Art. 72）、持续风险管理（Art. 9）、严重事件 15 日内报告（Art. 73）；NFRA 要求持续监测数据分布漂移、运行监测、定期算法审计与责任追溯；SR 26-2 保留持续监测与验证（GenAI 除外）。**判断：** 漂移监控应覆盖输入/数据分布、检索库、模型版本、工具/API、策略规则与人工干预率；评测、发布、变更与人工复核以统一 trace/ID 串联。[OpenTelemetry GenAI 语义约定](https://opentelemetry.io/docs/specs/semconv/registry/attributes/gen-ai/) 已定义 agent 调用、规划、工具执行、会话与 token 等属性，但截至 2026-12 仍为 Development，生产应锁版本并补齐审计字段。审计基线：模型/数据集卡、prompt/模型版本、数据来源、评测集与报告、红队报告、独立验证、变更审批、日志（AI Act≥6 个月、NFRA≥业务存续期）、严重事件报告、上市后监测、内审与管理评审、FRIA/DPIA、模型退出记录；42006/42001 提供认证与内审程序基础。

## 四、“标准—环节—证据”映射表

说明：按主要辖区列举，非穷尽；NFRA 文件属监管指导意见，不等同于法律/行政法规，但在监管检查与问责中具强约束。

| 环节 | 关键门禁 | 强制/监管要求（示例） | 标准/方法（最佳实践） | 证据链 |
|---|---|---|---|---|
| 需求 | 分级、风险/影响评估、可验收指标、模型准入与人工监督设计 | AI Act 高风险判定/FRIA、PIPL 影响评估；NFRA 五维分类、应用清单、高风险准入 | ISO 25010/25059、29119 策略、NIST Map、42001 6.1、OECD | 分级清单、风险评估、FRIA/DPIA、追踪矩阵、指标阈值、伦理审查 |
| 设计 | 威胁建模、架构评审、数据流/权限、护栏、可解释/可观测设计 | AI Act Art. 9/10/13/14/15；NFRA 人机协同、功能边界、权限、责任可追溯；DORA ICT 风险 | 25059、27001/42001、OWASP、AI 100-2、ISO 5259、驾驭工程四层 | 威胁模型、ADR、数据流图、护栏/日志方案、测试策略、供应链评估 |
| 开发 | 数据质量/污染检查、代码/模型/Prompt 版本、供应链与开源台账、静态扫描 | NFRA 数据全生命周期、开源台账、代码审计/漏洞扫描；生成式 AI 办法；GB/T 45654；DORA 第三方 | 29119、5259、42001、CMMI、CT-AI、驾驭工程 | 变更记录、模型/数据集卡、污染检查、SAST/SCA、SBOM、评审、训练日志 |
| 测试 | 功能/性能/压测、RAG 忠实度、幻觉、红队/注入、工具调用与轨迹、UAT、混沌/容灾、安全 | AI Act Art. 15；NFRA 测评体系（工具链/指标/用例集、基础+金融+安全、人工监督与报告）；DORA 韧性测试/TLPT；生成式 AI 安全评估 | 29119/TR 29119-11、ISTQB、TMMi、T/BFIA 056、TR/CBA 228、3+12+X、GB/T 45288.2、CEMM、AI 600-1、AgentDojo/τ-bench/BFCL/HarmBench | 测试计划/用例、评测集版本与基线、judge 校准/人工抽检、红队报告、pass^k/攻击成功率、缺陷与回归、UAT 签署、混沌报告 |
| 发布 | 门禁与签署、模型/供应商准入、风委会审批、透明告知、备案/注册、灰度/双跑、限额/熔断/回滚 | NFRA 风委会批准与报告；AI Act Art. 27/43/47/48/49、Art. 50；生成式 AI 备案/安全评估；标识办法/GB 45438；SR 26-2（非 GenAI） | 29119 入口/出口、NIST Manage、42001、25010 | 评审与风委会决议、备案/合规文件、FRIA、模型卡、标识样例、灰度/双跑/限额配置、回滚预案、准入与合同 |
| 运行/复盘 | 运行监控（质量/安全/漂移/成本）、人工介入、事件报告、退出、定期审计、复盘与评测集回补 | AI Act Art. 26/72/73/86；NFRA 持续监测/人工干预/紧急停用/退出/报告/年度评估/定期审计/日志≥业务存续期；DORA 事件报告；内容标识 | 42001 9/10、NIST Measure/Manage、29119 回归、CEMM、驾驭工程 L1–L5、OTel GenAI | 监控与 SLO、漂移告警、日志、事件与 15 日报告、复盘、新增用例、审计报告、管理评审、退出记录 |

## 五、强制要求 vs 行业最佳实践、合规成本与落地建议

**效力分层。** 强制：欧盟 AI Act、DORA、GDPR；中国数据三法、生成式 AI 暂行办法、标识办法、强制性 GB 45438、NFRA 金发〔2026〕8 号；美国 SR 26-2 属监管指引（非规则），通过监督检查产生约束。自愿/最佳实践：ISO、NIST、OECD、ISTQB、TMMi、CMMI；GB/T 推荐性；JR/T 行业推荐性；T/BFIA、TR/CBA 为团体标准/技术报告；“3+12+X”为行业测评框架。**转化：** 中国通过备案/安全评估、监管报告、采购招标、评级与检查问责将推荐性/团体标准变为事实门槛；欧盟通过协调标准（Art. 40）产生“推定符合”，但高风险协调标准未就绪，也是 Omnibus 延期原因之一（转引）。**判断：** 42001 认证不等于满足 AI Act/NFRA 实体义务，须逐项映射并留证。

**成本。** 欧委会 SWD(2025) 836 显示，初始影响评估中高风险系统“文档与可追溯性+信息提供”行政负担约 €8,000/系统，扩围中小企业优惠至 SMC 可省约 €2,000/系统（[SWD](https://www.eerstekamer.nl/bijlage/20251121/swd_2025_836_commission_staff_9/document3/f=/vmsod3bpysya.pdf)）；欧洲议会 2026 研究给出单系统合规约 €6,000–7,000、符合性评估 €3,000–7,500、审计 €1,000–2,000/天，并批评对中小企业评估不对称（[EP](https://www.europarl.europa.eu/RegData/etudes/STUD/2026/772660/ECTI_STU(2026)772660_EN.pdf)）。**判断：** 上述多为一次性/行政口径，未充分计入评测集、红队、持续监测、人工复核、TLPT、审计与报告等经常性投入；对高频迭代的大模型，后者通常显著高于一次性合规评估。

**落地建议（判断）。**（1）先建“监管义务—标准条款—门禁—证据”四列台账，优先高风险场景（NFRA 五维/Annex III），勿从工具采购开始。（2）证据复用：FRIA/DPIA、模型/数据集卡、评测与红队报告、发布审批、日志、审计报告一次生产多处复用；模型/提示/数据变更触发增量评估。（3）评测工程化：版本化 golden set、judge+人工双轨、注入测试与红队常态化、pass^k 与人工接管率进发布门禁、失败案例回流。（4）平行治理：美国银行在 MRM 内补充 GenAI/Agentic AI 专项治理；欧盟机构交叉映射 AI Act/DORA/GDPR；中国以 NFRA 32 条为纲、国标/行标/团标为尺。（5）供应链：准入评估、外部生成式模型网信备案、集中度管理、审计权、退出/替换、开源台账/SBOM，供应商变更视同重要变更。（6）组织制衡：董事会/专门委员会、风委会、独立模型验证、AI 伦理审查、门禁 owner；执行与评估分离、人工最终决策、四眼原则。（7）路线图：0–3 月盘点与差距；3–6 月高风险门禁与证据链试点；6–12 月规模化评测监控、红队/审计常态化、供应商与退出机制；随后年度评估与再认证。（8）避免“认证即合规”“覆盖率/用例数至上”，以评测通过率、红队拦截率、漂移告警闭环时长、人工复核率、事件与缺陷逃逸反哺门禁。

**方法与局限。** EBA 信函、SR 26-2 附件、CAICT 报告全文为 PDF，直接抓取受限，要点据可检索段落/摘要与第三方解读；ISO 全文付费，25010 特性与 42001 控制数据预览与研究文献；“3+12+X”有两口径；NIST SI RMF 2.0 为草案；截至 2026-12-25，使用前核对原文与最新版本。

## 参考文献

### 标准与框架
1. ISO/IEC 25010:2023, *Product quality model* — https://www.iso.org/standard/78176.html；AS/NZS ISO/IEC 25010:2025（等同采用）— https://store.standards.org.au/reader/as-nzs-iso-iec-25010-2025?preview=1
2. ISO/IEC 25059:2023, *Quality model for AI systems* — https://www.iso.org/standard/80655.html；IEC 解读 — https://www.iec.ch/blog/new-international-standard-ensuring-quality-ai-systems
3. ISO/IEC TS 25058:2024, *Guidance for quality evaluation of AI systems* — https://www.iso.org/standard/82570.html
4. ISO/IEC/IEEE 29119-1:2022 — https://www.iso.org/standard/81291.html；ISO/IEC TR 29119-11:2020 — https://www.iso.org/fr/standard/79016.html
5. ISO/IEC 42001:2023 — https://www.iso.org/standard/81230.html；ISO/IEC 42006:2025（认证机构要求，据 RSI 介绍）— https://blog.rsisecurity.com/iso-42001-how-it-works/
6. GB/T 45081-2024《人工智能 管理体系》（等同采用 ISO/IEC 42001:2023）— https://std.samr.gov.cn/gb/search/gbDetailed?id=gHMZXbbHJOw%3D&mode=p
7. GB/T 45288.1/.2/.3-2025《人工智能 大模型》系列 — https://www.iscn.org.cn/uploadfile/2025/0702/20250702032621176.pdf
8. GB/T 45654-2025《网络安全技术 生成式人工智能服务安全基本要求》— https://www.tc260.org.cn/upload/2025-06-30/1751257342816036759.pdf
9. GB 45438-2025《网络安全技术 人工智能生成合成内容标识方法》— https://www.spc.org.cn/online/f32ea2a561f1886cd8d606513512d547.html
10. NIST AI RMF 1.0 (NIST AI 100-1) — https://www.nist.gov/itl/ai-risk-management-framework；NIST AI 600-1 Generative AI Profile — https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence；NIST AI 100-2e2023 — https://csrc.nist.gov/pubs/ai/100/2/e2023/final
11. OECD AI Principles — https://www.oecd.org/en/topics/sub-issues/ai-principles.html；https://oecd.ai/en/ai-principles；https://legalinstruments.oecd.org/en/instruments/OECD-LEGAL-0449
12. ISTQB CT-AI 2.0 — https://istqb.org/istqb-releases-certified-tester-ai-testing-ct-ai-syllabus-version-2-0/；https://istqb.org/help/ct-ai-v2/
13. TMMi Framework Model v2.0 — https://www.tmmi.org/tmmi-documents/；https://www.tmmi.org.cn/tmmi-v2/
14. CMMI V3.0 — https://www.isaca.org/about-us/newsroom/press-releases/2023/isaca-updates-cmmi-model-with-three-new-domains-that-help-organizations-improve-quality
15. ISO/IEC 5259-3:2024/EN ISO/IEC 5259-3:2025（AI 数据质量管理要求）— https://ilnas.services-publics.lu/ecnor/downloadPreview.action?documentReference=312628
16. ISO/IEC 27001:2022（信息安全管理体系，通用引用）— https://www.iso.org/standard/27001

### 监管与官方解读
17. Regulation (EU) 2024/1689 (AI Act) — https://eur-lex.europa.eu/eli/reg/2024/1689/oj/eng；Annex III — https://artificialintelligenceact.eu/annex/3/；Art. 27 — https://artificialintelligenceact.eu/article/27/；Art. 13 — https://artificialintelligenceact.eu/article/13/；Art. 86 — https://artificialintelligenceact.eu/article/86/
18. Regulation (EU) 2026/1744 (Digital Omnibus on AI) — https://eur-lex.europa.eu/eli/reg/2026/1744/oj/eng；欧洲议会新闻稿 — https://www.europarl.europa.eu/pdfs/news/expert/2026/5/press_release/20260427IPR42011/20260427IPR42011_en.pdf；欧委会答复 E-003572/2026 — https://www.europarl.europa.eu/doceo/document/E-10-2026-003572-ASW_EN.pdf
19. 欧委会 AI Act 页面 / GPAI Code of Practice — https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai；https://safeguard.sh/resources/blog/gpai-code-of-practice-signatory-landscape-2025
20. FRIA 模板（Addleshaw Goddard 解读，2026-12-03）— https://www.addleshawgoddard.com/en/insights/insights-briefings/2026/technology/eu-ai-act-commission-publishes-draft-fundamental-rights-impact-assessment-template/
21. 罚则与时间线（Reed Smith；Chambers）— https://www.reedsmith.com/articles/entertainment-media-guide-to-ai-three-years-on/regulation-of-ai-in-the-eu/；https://chambers.com/articles/eu-ai-act-the-latest-compliance-checkpoint
22. EBA AI Act mapping 信函（2025-11-21）— https://eba.europa.eu/sites/default/files/2025-11/2019d1b5-59f8-4149-ad3b-23cfcd4388a1/EBA%20Chair%20letter%20to%20Mr%20Berrigan%20and%20Mr%20Viola%20on%20outcome%20of%20EBA%E2%80%99s%20AI%20Act%20mapping%20exercise.pdf；DataGuidance 摘要 — https://www.dataguidance.com/news/eu-eba-publishes-information-implications-ai-act-eu
23. DORA — https://eur-lex.europa.eu/eli/reg/2022/2554/oj/eng；BaFin FAQ — https://www.bafin.de/SharedDocs/Fragen-antworten/EN/faq-dora/faq-dora_node_en.html；Art. 26 原文 — https://eur-lex.europa.eu/legal-content/FR/TXT/PDF/?uri=CELEX:32022R2554&from=FR
24. Fed SR 26-2 — https://www.federalreserve.gov/supervisionreg/srletters/sr2602.htm；OCC Bulletin 2026-13 — https://occ.gov/news-issuances/bulletins/2026/bulletin-2026-13.html；FDIC FIL — https://www.fdic.gov/news/financial-institution-letters/2026/agencies-revise-interagency-model-risk-management-guidance；FDIC 新闻稿 — https://www.fdic.gov/news/press-releases/2026/agencies-issue-revised-model-risk-guidance；KDOA 简报 — https://kdoden.com/KDOA_SR_26-2_Briefing_Banks_Over_30B.pdf
25. FSB AI 监测报告（2025-11-18，据 FSB 出版物页）— https://www.fsb.org/publications/?dps_paged=2&policy_area%5b0%5d=42；BIS 讲话（2026-01-26）— https://www.bis.org/speeches/20260126-financial-stability-implications-artificial-intelligence-and-digital-finance
26. 《生成式人工智能服务管理暂行办法》— https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm
27. 《人工智能生成合成内容标识办法》— https://www.gov.cn/lianbo/bumen/202503/content_7014283.htm；答记者问 — https://www.cac.gov.cn/2025-03/14/c_1743654685896173.htm
28. 《数据安全法》— http://www.npc.gov.cn/c2/c30834/202106/t20210610_311888.html；《个人信息保护法》— http://www.npc.gov.cn/npc/c2/c30834/202108/t20210820_313088.html；《网络数据安全管理条例》— https://www.gov.cn/zhengce/content/202409/content_6977766.htm
29. 《人工智能安全治理框架》2.0（2025-09）— https://www.cac.gov.cn/2025-09/28/c_1760779758683488.htm
30. NFRA《关于银行业保险业人工智能安全开发应用的指导意见》（金发〔2026〕8 号）— https://www.hnswjrb.gov.cn/2026/08-26/3657373.html；答记者问 — https://jr.jl.gov.cn/jrzc/zcjd/202606/t20260622_3644044.html；NFRA 英文 — https://www.nfra.gov.cn/en/view/pages/ItemDetail.html?docId=1264488

### 行业标准、报告与评测框架
31. JR/T 0221-2021《人工智能算法金融应用评价规范》— https://finance.sina.com.cn/wm/2023-09-22/doc-imznqxqf2118127.shtml
32. T/BFIA 056-2025《大语言模型金融应用评测规范》— https://www.spc.org.cn/online/70c002d6e07a33363fa7a99a8653d220.html；联盟发布 — http://mp.weixin.qq.com/s?__biz=MzkzMTE3OTE5OQ==&mid=2247489009&idx=1&sn=a5807fc671faaa3470bc9846efa9583f
33. TR/CBA 228-2025《大语言模型在银行业应用的基础能力评测方法》— http://china-cba.net/Uploads/ueditor/file/20260104/695a523decbe5.pdf
34. 国金认证“3+12+X”测评框架（2025-06）— http://mp.weixin.qq.com/s?__biz=Mzg2NzU5NjcyMQ==&mid=2247502944&idx=1&sn=3cce5a0ab9bb79e1f2591ed40cdf1e53
35. 国家金融与发展实验室《金融业大模型应用指南》及“3+12+X”（2025-11）— https://m.mpaypass.com.cn/news/202512/01095534.html
36. 高峰《以监管制度与行业标准护航金融 AI 规模化落地》— https://gifts.szu.edu.cn/info/1023/3314.htm
37. YD/T 6485-2025《混沌工程能力成熟度模型》— https://std.samr.gov.cn/hb/search/stdHBDetailed?id=3F5A54577028451CE06397BE0A0A269F；信通院 CEMM/平台能力评估说明 — http://mp.weixin.qq.com/s?__biz=MzkyMTQ1MDIzNQ==&mid=2247491121&idx=1&sn=c57a6bc3e5548a417d97378b95bba407
38. 中国信通院《驾驭工程：赋能智能原生软件工程研究报告（2026 年）》— https://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020260928603514637493.pdf；报告页 — https://www.caict.ac.cn/kxyj/qwfb/ztbg//202609/t20260928_741306.htm；标准评估解读 — https://mp.weixin.qq.com/s?__biz=MzU2OTM4MTU1Mg==&mid=2247502001&idx=2&sn=00e02881f78f63189cb584a5c20c51e7

### 评测方法与工具
39. Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena* (2023) — https://arxiv.org/abs/2306.05685
40. Es et al., *RAGAS: Automated Evaluation of Retrieval Augmented Generation* (2023) — https://arxiv.org/abs/2309.15217
41. Farquhar et al., *Detecting hallucinations in large language models using semantic entropy*, Nature 630 (2024) — https://www.nature.com/articles/s41586-024-07421-0
42. Yao et al., *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains* (2024) — https://arxiv.org/abs/2406.12045
43. Debenedetti et al., *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents* (2024) — https://arxiv.org/abs/2406.13352
44. Zhuge et al., *Agent-as-a-Judge: Evaluate Agents with Agents* (ICML 2025) — https://icml.cc/virtual/2025/poster/45485
45. Lu et al., *AgentRewardBench: Evaluating Automatic Evaluations of Web Agent Trajectories* (2025) — https://arxiv.org/abs/2504.08942
46. Berkeley Function Calling Leaderboard (BFCL) — https://gorilla.cs.berkeley.edu/leaderboard.html
47. Mazeika et al., *HarmBench* (2024) — https://arxiv.org/abs/2402.04249；Ganguli et al., *Red Teaming Language Models to Reduce Harms* (2022) — https://arxiv.org/abs/2209.07858
48. Turpin et al., *Language Models Don't Always Say What They Think* (2023) — https://arxiv.org/abs/2305.04388；Anthropic, *Reasoning models don't always say what they think* (2025) — https://www.anthropic.com/research/reasoning-models-dont-say-think
49. OWASP Top 10 for LLM Applications 2025 — https://genai.owasp.org/llm-top-10/；OpenTelemetry GenAI Semantic Conventions — https://opentelemetry.io/docs/specs/semconv/registry/attributes/gen-ai/

### 合规成本
50. European Commission Staff Working Document SWD(2025) 836 (2025-11-19) — https://www.eerstekamer.nl/bijlage/20251121/swd_2025_836_commission_staff_9/document3/f=/vmsod3bpysya.pdf
51. European Parliament study ECTI_STU(2026)772660 — https://www.europarl.europa.eu/RegData/etudes/STUD/2026/772660/ECTI_STU(2026)772660_EN.pdf
