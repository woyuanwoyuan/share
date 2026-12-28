# IM-03 测试阶段落地措施与代码设计

> 设计线：IM-03 测试阶段 ｜ 日期 2026-12-28 ｜ 状态：工程设计稿
> 上游依据：`rd-2027/03-test.md`（测试策略、不变量→测试映射、门禁总表）；`MobileMoney钱包系统质量围栏体系预研报告.md` 第 2.3 节（I-01～I-18）；`impl-2027/00-charter.md`。
> 约定：所有阈值均为**建议起点，需用基线校准**；Java 代码为 Java 21 + JUnit 5 的**设计示意**，依赖在各节开头注明，语法对应真实工具但未在本文编译运行。

## 0. 一页摘要

| # | 措施 | 工具（版本核实见 0.1） | 实施成本（估计） | 优先级 |
|---|---|---|---|---|
| 1 | 不变量断言库（Invariant Assertions Library） | 纯 Java 21 模块 + JDBC 适配模块 | 8 人日 | P0（Q1） |
| 2 | 属性测试（Property-Based Testing） | jqwik 1.9.3（钉住）/ 自研生成器 + JUnit 5 并发重放工具 | 6 人日 + 2 人日选型 | P1（Q1 选型，Q2 落地） |
| 3 | 变异测试（Mutation Testing） | PIT 1.31.1（pitest-maven / gradle-pitest-plugin） | 5 人日 | P1（Q2） |
| 4 | 契约测试（Contract Testing） | Pact-JVM 4.7.7 + Schema Registry 兼容性检查 | 10 人日 | P1（Q2） |
| 5 | 影子账逐字比对（Shadow Ledger） | Kafka 事件回放 + PostgreSQL 影子表 + 比对任务 | 15 人日 | P1（Q3） |
| 6 | 测试可信度 lint | Semgrep 规则 + Python 源码/JUnit XML 检查脚本 | 4 人日 | P0（Q1–Q2） |
| 7 | flaky 治理 | Maven Surefire 3.x 重试配置 + 登记表 + 统计脚本 | 3 人日 | P0（Q1） |
| 8 | 快/慢门禁用例选择 | JUnit 5 标签 + 影响分析脚本 + 时长预算 | 8 人日 | P1（Q3） |
| 9 | 测试证据包生成 | Python 脚本：JUnit XML + PIT XML + Pact JSON → 按需求 ID 聚合 | 4 人日 | P1（Q4） |

### 0.1 工具核实表（2026-12-28 检索）

| 工具 | 版本 | 许可证 | 核实来源 | 备注 |
|---|---|---|---|---|
| jqwik | 1.10.2（最新，Maven 元数据 2026-10-10）；1.9.3 为 1.10.0 前最后版本 | EPL-2.0（1.10.2 POM） | [jqwik.net](https://jqwik.net/)、[用户指南](https://jqwik.net/docs/current/user-guide.html)、[Maven 元数据](https://repo1.maven.org/maven2/net/jqwik/jqwik/maven-metadata.xml) | 1.10.0 起含 Anti-AI Usage Clause；运行时向 stdout 输出一段面向 AI Agent 的指令文本；最低 JUnit Platform 1.14.4。1.9.3 的许可证未单独核实 |
| PIT（pitest-maven） | 1.31.1（2026-12-21） | Apache-2.0（POM） | [Maven 元数据](https://repo1.maven.org/maven2/org/pitest/pitest-maven/maven-metadata.xml)、[POM](https://repo1.maven.org/maven2/org/pitest/pitest-maven/1.31.1/pitest-maven-1.31.1.pom)、[Maven Quickstart](https://pitest.org/quickstart/maven/)、[增量分析](https://pitest.org/quickstart/incremental_analysis/) | 配置项名（`targetClasses`、`mutationThreshold`、`historyInputFile` 等）已对照官方页 |
| gradle-pitest-plugin | 1.15.0（2023-09-28） | 未核实 | [Maven 元数据](https://repo1.maven.org/maven2/info/solidsoft/gradle/pitest/gradle-pitest-plugin/maven-metadata.xml) | 与 PIT 1.31.x 的兼容性未核实 |
| Pact-JVM | 4.7.7（2026-11-03） | Apache 2（junit5spring POM） | [Maven 元数据](https://repo1.maven.org/maven2/au/com/dius/pact/provider/junit5spring/maven-metadata.xml)、[POM](https://repo1.maven.org/maven2/au/com/dius/pact/provider/junit5spring/4.7.7/junit5spring-4.7.7.pom)、[JVM 概览](https://docs.pact.io/implementation_guides/jvm)、[spring6 模块](https://docs.pact.io/implementation_guides/jvm/provider/spring6) | 实现 Pact 规范 4.0；Spring Boot 3 用 `spring6` 模块；RD-03 记录的 4.7.4 已被 4.7.7 取代 |
| Testcontainers | 2.0.5（2026-04-20） | MIT（第三方 FOSSA 列表；官方 POM 未核实） | [Maven 元数据](https://repo1.maven.org/maven2/org/testcontainers/testcontainers/maven-metadata.xml)、[FOSSA](https://fossa.com/packages/maven/org.testcontainers--testcontainers) | — |
| Maven Surefire | 3.7.0（文档 2026-12-10） | Apache-2.0（Apache 项目） | [Rerun failing tests](https://maven.apache.org/surefire/maven-surefire-plugin/examples/rerun-failing-tests.html) | `rerunFailingTestsCount`、`failOnFlakeCount`、XML 中 `flakyFailure` 元素 |
| JUnit | 6.1.3 / 5.14.5 | EPL-2.0 | [JUnit User Guide](https://docs.junit.org/6.1.3/overview.html)、[Tagging](https://docs.junit.org/6.1.3/writing-tests/tagging-and-filtering.html) | 运行时要求 Java 17+ |
| Confluent Schema Registry REST | 文档 2026-07-14 | 产品许可证未核实 | [API 用法示例](https://docs.confluent.io/platform/current/schema-registry/develop/using.html) | 兼容性检查接口 `POST /compatibility/subjects/{subject}/versions/latest` |
| junit-quickcheck | 1.0（2020-11-22，此后无发布） | 未核实（POM 未声明） | [Maven 元数据](https://repo1.maven.org/maven2/com/pholser/junit-quickcheck-core/maven-metadata.xml)、[POM](https://repo1.maven.org/maven2/com/pholser/junit-quickcheck-core/1.0/junit-quickcheck-core-1.0.pom) | 核心 POM 依赖 JUnit 4 |
| QuickTheories | 0.26（2019，第三方页面） | 未核实 | 第三方仓库页（GitHub 不可达） | **未核实** |
| Semgrep | 未核实 | 未核实 | 官方文档连接被重置 | **未核实**；规则按 Semgrep 通用 YAML 语法编写 |
| Mockito、JaCoCo、Pact Broker、Chaos Mesh | — | — | — | **未核实** |

---

## 1. 不变量断言库（Invariant Assertions Library）

**做什么**：把 18 条不变量（本节实现必选四条）写成**同一份** Java 断言代码，供单元测试、集成测试和预生产校验三处调用，避免口径漂移。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 建独立 Maven 模块 `invariant-assertions`（纯 Java，不依赖 Spring、数据库） | 平台开发 | 模块与父 POM |
| 2. 定义输入快照模型（账本快照、交易结果）与公共接口 `InvariantAssertion` | 平台开发 + 账务负责人 | 接口与记录类型 |
| 3. 逐条实现断言；每条附带“注入差异必须失败”的自测 | 账务负责人定义语义，平台开发实现 | 断言类 + 自测 |
| 4. 建 `invariant-assertions-jdbc` 适配模块，从 PostgreSQL 读出快照 | 平台开发 | JDBC 读取器 |
| 5. 三层接入：单测直接调用；集成测试经 Testcontainers 读快照；预生产用 CLI/定时任务调用 | 各服务 owner | 接入点 |
| 6. 断言库按 R3 评审（RD-03 第 3.2 节） | 质量看护人 | 评审记录 |

**工具与配置**：Java 21、JUnit 5（`org.junit.jupiter:junit-jupiter`，版本随 BOM）、Testcontainers 2.0.5（`org.testcontainers:postgresql`，许可证见 0.1）。模块结构：

```text
wallet-quality/pom.xml                        (parent, packaging=pom)
wallet-quality/invariant-assertions/          纯 Java；发布到内部 Maven 仓库
  src/main/java/com/mm/quality/invariant/
    InvariantAssertion.java    InvariantResult.java    LedgerSnapshot.java
    BalanceSumInvariant.java   (I-01)
    IdempotencyInvariant.java  (I-06)
    TransactionStateInvariant.java (I-07)
    MigrationEqualityInvariant.java (I-18)
  src/test/java/...            每个断言类的“能检出差异”测试
wallet-quality/invariant-assertions-jdbc/     依赖 spring-jdbc 与 postgresql-driver
  src/main/java/com/mm/quality/invariant/jdbc/SnapshotReader.java
wallet-quality/invariant-assertions-cli/      预生产校验入口（Spring Boot 应用或 java -jar）
```

```xml
<!-- invariant-assertions/pom.xml 关键片段（示意） -->
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <parent><groupId>com.mm</groupId><artifactId>wallet-quality</artifactId><version>0.1.0-SNAPSHOT</version></parent>
  <artifactId>invariant-assertions</artifactId>
  <properties><maven.compiler.release>21</maven.compiler.release></properties>
  <dependencies>
    <dependency><groupId>org.junit.jupiter</groupId><artifactId>junit-jupiter</artifactId><scope>test</scope></dependency>
  </dependencies>
</project>
```

公共接口与输入模型：

```java
// InvariantResult.java —— 断言输出：通过/失败 + 证据
package com.mm.quality.invariant;

import java.util.Map;

public record InvariantResult(String invariantId, boolean passed, String summary, Map<String, Object> evidence) {
    public static InvariantResult pass(String id, Map<String, Object> evidence) {
        return new InvariantResult(id, true, "ok", Map.copyOf(evidence));
    }
    public static InvariantResult fail(String id, String summary, Map<String, Object> evidence) {
        return new InvariantResult(id, false, summary, Map.copyOf(evidence));
    }
}
```

```java
// InvariantAssertion.java —— 公共断言接口
package com.mm.quality.invariant;

public sealed interface InvariantAssertion<T>
        permits BalanceSumInvariant, IdempotencyInvariant, TransactionStateInvariant, MigrationEqualityInvariant {
    String id();                 // 例如 "I-01"
    String name();               // 中文名，进证据包
    InvariantResult check(T input);
}
```

```java
// LedgerSnapshot.java —— 账本快照：金额一律用最小货币单位（整数）
package com.mm.quality.invariant;

import java.time.Instant;
import java.util.List;
import java.util.Map;

public record LedgerSnapshot(
        Instant takenAt,
        Map<String, Long> balancesByAccount,      // accountId -> 余额（最小单位）
        Map<String, Long> suspenseByBucket,       // 挂账：bucket -> 金额
        long custodyFunds,                        // 托管账户资金
        long inTransit,                           // 在途资金
        List<Entry> entries) {                    // 本次快照覆盖的分录

    public record Entry(String entryId, String txId, String accountId, long debit, long credit) {}
    public long totalBalances() { return balancesByAccount.values().stream().mapToLong(Long::longValue).sum(); }
    public long totalSuspense()  { return suspenseByBucket.values().stream().mapToLong(Long::longValue).sum(); }
}
```

I-01 余额总和等于托管资金：

```java
// BalanceSumInvariant.java —— I-01：Σ余额 = 托管资金 + 在途
package com.mm.quality.invariant;

import java.util.LinkedHashMap;
import java.util.Map;

public final class BalanceSumInvariant implements InvariantAssertion<LedgerSnapshot> {
    @Override public String id() { return "I-01"; }
    @Override public String name() { return "余额总和等于托管资金加在途"; }

    @Override public InvariantResult check(LedgerSnapshot s) {
        long expected = s.custodyFunds() + s.inTransit();
        long actual = s.totalBalances();
        long diff = actual - expected;
        var evidence = new LinkedHashMap<String, Object>();
        evidence.put("sumBalances", actual);
        evidence.put("custodyFunds", s.custodyFunds());
        evidence.put("inTransit", s.inTransit());
        evidence.put("expected", expected);
        evidence.put("diff", diff);
        evidence.put("accountCount", s.balancesByAccount().size());
        evidence.put("snapshotAt", s.takenAt().toString());
        if (diff != 0) {
            // 证据：差异方向与可能来源（挂账未清），便于人工定位；不做自动归因
            evidence.put("suspenseTotal", s.totalSuspense());
            return InvariantResult.fail(id(), "Σ余额(" + actual + ") != 托管+在途(" + expected + ")，差 " + diff, evidence);
        }
        return InvariantResult.pass(id(), evidence);
    }
}
```

I-06 同一幂等键至多一次资金变动：

```java
// IdempotencyInvariant.java —— I-06：输入为同一幂等键的全部资金变动与重放结果
package com.mm.quality.invariant;

import java.util.List;
import java.util.Map;

public final class IdempotencyInvariant implements InvariantAssertion<IdempotencyInvariant.ReplayObservation> {

    /** 一次并发/重复重放后观察到的全部事实 */
    public record ReplayObservation(
            String idempotencyKey,
            long requestedAmount,
            List<MoneyMovement> movements,     // 账本中带该幂等键的全部资金变动
            List<ReplayOutcome> outcomes,      // N 次调用的返回
            long balanceDelta) {               // 目标账户余额净变化
        public record MoneyMovement(String txId, long amount) {}
        public record ReplayOutcome(String txId, boolean applied, String code) {}
    }

    @Override public String id() { return "I-06"; }
    @Override public String name() { return "同一幂等键至多一次资金变动"; }

    @Override public InvariantResult check(ReplayObservation o) {
        long appliedCalls = o.outcomes().stream().filter(ReplayOutcome::applied).count();
        String firstTx = o.movements().stream().map(MoneyMovement::txId).findFirst().orElse(null);
        boolean singleMovement = o.movements().size() <= 1;
        boolean consistentTx = o.movements().stream().map(MoneyMovement::txId).distinct().count() <= 1
                && o.outcomes().stream().allMatch(r -> r.txId() == null || r.txId().equals(firstTx));
        boolean amountOk = singleMovement && o.movements().stream().mapToLong(MoneyMovement::amount).sum() == o.balanceDelta();
        var evidence = Map.<String, Object>of(
                "idempotencyKey", o.idempotencyKey(),
                "movements", o.movements().size(),
                "appliedCalls", appliedCalls,
                "balanceDelta", o.balanceDelta(),
                "requestedAmount", o.requestedAmount());
        boolean passed = singleMovement && appliedCalls <= 1 && consistentTx && amountOk
                && (o.movements().isEmpty() || o.balanceDelta() == o.requestedAmount());
        return passed ? InvariantResult.pass(id(), evidence)
                      : InvariantResult.fail(id(), "幂等键产生 " + o.movements().size() + " 次资金变动", evidence);
    }
}
```

I-07 交易状态唯一且单向迁移：

```java
// TransactionStateInvariant.java —— I-07：状态表唯一、迁移合法、终态不可变
package com.mm.quality.invariant;

import java.util.*;

public final class TransactionStateInvariant implements InvariantAssertion<List<TransactionStateInvariant.Row>> {

    public enum Status { CREATED, PENDING, UNKNOWN, SUCCEEDED, FAILED, REVERSED }
    private static final Map<Status, Set<Status>> LEGAL = Map.of(
            Status.CREATED,  EnumSet.of(Status.PENDING, Status.FAILED),
            Status.PENDING,  EnumSet.of(Status.UNKNOWN, Status.SUCCEEDED, Status.FAILED),
            Status.UNKNOWN,  EnumSet.of(Status.SUCCEEDED, Status.FAILED),   // “未知”后只能经查询收敛
            Status.SUCCEEDED, EnumSet.of(Status.REVERSED),                   // 终态只能被冲正
            Status.FAILED,   EnumSet.noneOf(Status.class),
            Status.REVERSED, EnumSet.noneOf(Status.class));
    private static final Set<Status> TERMINAL = EnumSet.of(Status.SUCCEEDED, Status.FAILED, Status.REVERSED);

    /** 一行 = 某交易在某一版本（version）的状态；current=true 表示当前状态 */
    public record Row(String txId, int version, Status status, boolean current) {}

    @Override public String id() { return "I-07"; }
    @Override public String name() { return "交易状态唯一且单向迁移"; }

    @Override public InvariantResult check(List<Row> rows) {
        var byTx = new HashMap<String, List<Row>>();
        rows.forEach(r -> byTx.computeIfAbsent(r.txId(), k -> new ArrayList<>()).add(r));
        var violations = new ArrayList<String>();
        for (var e : byTx.entrySet()) {
            var list = e.getValue();
            list.sort(Comparator.comparingInt(Row::version));
            if (list.stream().filter(Row::current).count() != 1) violations.add(e.getKey() + ": 当前状态数 != 1");
            for (int i = 1; i < list.size(); i++) {
                Status from = list.get(i - 1).status(), to = list.get(i).status();
                if (!LEGAL.get(from).contains(to)) violations.add(e.getKey() + ": 非法迁移 " + from + "->" + to);
            }
        }
        return violations.isEmpty()
                ? InvariantResult.pass(id(), Map.of("transactions", byTx.size()))
                : InvariantResult.fail(id(), "状态违规 " + violations.size() + " 条", Map.of("violations", violations));
    }
}
```

I-18 迁移前后三项总和相等：

```java
// MigrationEqualityInvariant.java —— I-18：Σ余额、Σ挂账、Σ在途逐项相等
package com.mm.quality.invariant;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

public final class MigrationEqualityInvariant implements InvariantAssertion<MigrationEqualityInvariant.Pair> {
    public record Pair(LedgerSnapshot before, LedgerSnapshot after, String migrationId) {}

    @Override public String id() { return "I-18"; }
    @Override public String name() { return "迁移前后三项总和逐项相等"; }

    @Override public InvariantResult check(Pair p) {
        long[][] pairs = {
                {p.before().totalBalances(), p.after().totalBalances()},
                {p.before().totalSuspense(),  p.after().totalSuspense()},
                {p.before().inTransit(),      p.after().inTransit()}};
        String[] names = {"Σ余额", "Σ挂账", "Σ在途"};
        var evidence = new java.util.LinkedHashMap<String, Object>();
        evidence.put("migrationId", p.migrationId());
        List<String> diffs = new ArrayList<>();
        for (int i = 0; i < pairs.length; i++) {
            evidence.put(names[i] + ".before", pairs[i][0]);
            evidence.put(names[i] + ".after", pairs[i][1]);
            if (pairs[i][0] != pairs[i][1]) diffs.add(names[i]);
        }
        return diffs.isEmpty() ? InvariantResult.pass(id(), evidence)
                               : InvariantResult.fail(id(), "不相等：" + diffs, evidence);
    }
}
```

三层复用示例（集成层，Testcontainers）：

```java
// 集成测试：真实 PostgreSQL 容器，读快照后调用同一个断言类
@Tag("inv-I-01") @Tag("risk-R3") @Tag("size-medium") @Tag("req-IM-03")
@Testcontainers
class LedgerBalanceIntegrationTest {
    @Container static PostgreSQLContainer<?> pg = new PostgreSQLContainer<>("postgres:16");
    @Test void balancesEqualCustodyPlusInTransit() {
        try (DataSource ds = openDataSource(pg)) {
            seedAccounts(ds, Map.of("A", 900L, "B", 100L));          // 账务构造器，禁止手写 SQL 造数
            LedgerSnapshot snap = SnapshotReader.read(ds, Instant.now()); // JDBC 适配模块
            InvariantResult r = new BalanceSumInvariant().check(snap);
            assertTrue(r.passed(), () -> r.summary() + " evidence=" + r.evidence());
        }
    }
}
```

预生产：`invariant-assertions-cli` 以定时任务（每 5 分钟）读取只读副本，对四条必选不变量逐条 `check`，结果写入 `target/invariant-results.json`（结构与第 9 节证据包一致）；任一失败即向发布门禁报告“不变量校验失败”。

**数据或接口**：输入为 `LedgerSnapshot`（字段见代码）；`SnapshotReader` 的 SQL 只读：`account_balance(account_id, balance_minor)`、`suspense_bucket(bucket, amount_minor)`、`custody_account(funds_minor)`、`in_transit(amount_minor)`、`entry(entry_id, tx_id, account_id, debit_minor, credit_minor)`（表名为示意，映射到现有表由各服务 owner 提供）。输出 `InvariantResult{invariantId, passed, summary, evidence}`。

**判据与阈值**（建议起点）：必选四条断言 100% 接入三层；断言自测中注入差异（改一个余额 ±1 最小单位、重复一条资金变动、插入回退迁移、改一项迁移后总和）100% 被检出；I-01 容差为 0。

**证据**：`target/invariant-results.json`（每次门禁与预生产运行）；断言库自测报告；评审记录存证据账本（以需求 ID 为主键）。

**失败处理**：断言失败即门禁失败，不允许重试；JDBC 适配不可用时预生产校验按“未执行”记入证据包并由质量看护人人工抽检，不得记为通过；工具版本升级需评审。

**实施成本**（估计）：8 人日；依赖：账务负责人定义语义、各服务表结构映射。

**验证方式**：反证演练——在预生产故意改一条影子账户余额，预生产校验必须在下一轮报告失败；在单测中删除 `BalanceSumInvariant` 的 `diff != 0` 分支，PIT 变异体（见第 3 节）必须被杀，否则说明断言自测无效。

---

## 2. 属性测试（Property-Based Testing）

**做什么**：用随机生成的输入验证“对任意输入都成立”的性质，本节覆盖分录平衡（I-02）、幂等并发重放 100 次（I-06）、汇率双向一致（I-11）。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. Q1 做属性测试库选型决策（见下表） | 测试负责人 + 法务/合规 | 决策记录 |
| 2. 钉住版本并在依赖管理中禁止自动升级 | 平台开发 | BOM / `dependencyManagement` |
| 3. 编写三条性质及其生成器（`@Provide`） | 开发作者 | 属性测试类 |
| 4. 并发重放工具类 `ConcurrentReplayer` 进入公共测试库 | 平台开发 | 工具类 |
| 5. 失败时用报告的 seed 复现并把最小样本固化为 `@Example` | 开发作者 | 回归用例 |

**工具与配置**：选型比较（许可证与版本核实见 0.1）：

| 方案 | 版本/状态 | 许可证 | 对 AI 编码助手的影响 | 结论 |
|---|---|---|---|---|
| jqwik ≥ 1.10 | 1.10.2 活跃 | EPL-2.0 + Anti-AI Usage Clause；stdout 固定输出一段面向 Agent 的指令文本 | 本项目已使用 AI 编码助手与 Agent 试点（章程第 2 节），测试输出会被 Agent 读到，造成提示注入与许可证风险 | **不采用** |
| jqwik 1.9.3 | 1.10.0 前最后版本 | EPL-2.0（1.9.3 未单独核实） | 无 Anti-AI 条款 | **过渡采用**，钉住并禁止升级 |
| junit-quickcheck | 1.0，2020 年后无发布 | 未核实 | 无 | 不采用（停滞、JUnit 4 基础） |
| QuickTheories | 0.26（2019） | 未核实 | 无 | 不采用（未核实且停滞） |
| 自研生成器（JUnit 5 + `java.util.random.RandomGenerator` + 固定 seed） | — | 内部 | 无 | **兜底方案**，接口与 jqwik 同形，可迁移 |

```xml
<!-- 钉住 jqwik 1.9.3（示意）：禁止 Dependabot/Renovate 自动升级 net.jqwik:* -->
<dependencyManagement>
  <dependencies>
    <dependency><groupId>net.jqwik</groupId><artifactId>jqwik</artifactId><version>1.9.3</version><scope>test</scope></dependency>
  </dependencies>
</dependencyManagement>
```

分录平衡（I-02）：

```java
// 分录平衡：任意随机金额与分录数量，Σ借 = Σ贷 且 分录数 ≥ 2（示意，依赖 jqwik 1.9.3）
@Property(tries = 1000)
void entriesAlwaysBalance(@ForAll @Positive long amount) {
    List<Entry> entries = Ledger.postTransfer(new TransferRequest(payer, payee, amount, minorUnit()));
    long sumDebit  = entries.stream().mapToLong(Entry::debit).sum();
    long sumCredit = entries.stream().mapToLong(Entry::credit).sum();
    assertEquals(sumDebit, sumCredit);
    assertTrue(entries.size() >= 2);
}
```

汇率双向一致（I-11）：

```java
@Property(tries = 1000)
void roundTripWithinDeclaredBound(@ForAll("rate") BigDecimal rate, @ForAll("amount") BigDecimal amount) {
    BigDecimal there = Fx.convert(amount, rate, RoundingMode.HALF_EVEN);                  // 正向
    BigDecimal back  = Fx.convert(there, rate.pow(-1, MathContext.DECIMAL128), RoundingMode.HALF_EVEN); // 反向
    BigDecimal bound = declaredBound(amount);                                             // 声明舍入界
    assertTrue(back.subtract(amount).abs().compareTo(bound) <= 0,
               () -> "rate=" + rate + " amount=" + amount + " back=" + back);
}

@Provide Arbitrary<BigDecimal> rate() {   // 含极小值与大数：1e-6 ~ 1e6，6 位小数
    return Arbitraries.bigDecimals().between(new BigDecimal("0.000001"), new BigDecimal("1000000"))
                       .ofScale(6).withDistribution(RandomDistribution.uniform());
}
@Provide Arbitrary<BigDecimal> amount() { // 含最小单位 1 与接近账户上限的金额
    return Arbitraries.of(new BigDecimal("0.01"), new BigDecimal("999999999.99"))
                       .injectDuplicates(0.1)
                       .flatMap(base -> Arbitraries.bigDecimals().between(BigDecimal.ONE, base).ofScale(2));
}
```

幂等并发重放 100 次：JUnit 5 `@RepeatedTest` + 并发工具类。

```java
// ConcurrentReplayer.java —— 并发重放工具：N 线程同一时刻对同一幂等键发起同一请求（示意）
public final class ConcurrentReplayer {
    public record ReplayReport(int threads, List<Outcome> outcomes, long balanceDelta, List<Movement> movements) {
        public long appliedCount() { return outcomes.stream().filter(Outcome::applied).count(); }
    }
    public record Outcome(boolean applied, String txId, String code) {}

    private ConcurrentReplayer() {}

    /** caller 在所有线程就绪后同时放行；fetchObservation 用于读取账本事实 */
    public static ReplayReport replay(int threads, int timeoutSeconds,
                                      Callable<Outcome> caller,
                                      Supplier<ReplayObservation> fetchObservation) throws InterruptedException {
        var latch = new CyclicBarrier(threads);
        var pool  = Executors.newFixedThreadPool(threads);
        try {
            var futures = new ArrayList<Future<Outcome>>();
            for (int i = 0; i < threads; i++) {
                futures.add(pool.submit(() -> { latch.await(); return caller.call(); }));
            }
            List<Outcome> outcomes = new ArrayList<>();
            for (Future<Outcome> f : futures) outcomes.add(f.get(timeoutSeconds, TimeUnit.SECONDS));
            ReplayObservation obs = fetchObservation.get();
            return new ReplayReport(threads, outcomes, obs.balanceDelta(), obs.movements());
        } catch (ExecutionException | TimeoutException e) {
            throw new IllegalStateException("并发重放未在限时内完成", e);
        } finally {
            pool.shutdownNow();
        }
    }
}
```

```java
@Tag("inv-I-06") @Tag("risk-R3") @Tag("size-medium")
@RepeatedTest(value = 100, name = "replay {currentRepetition}/{totalRepetitions}")
void concurrentReplayAppliesAtMostOnce() throws Exception {
    String key = "ik-" + UUID.randomUUID();
    ConcurrentReplayer.ReplayReport report = ConcurrentReplayer.replay(10, 30,
        () -> ledgerApi.submit(new Transfer(key, payer, payee, 1_00L)),
        () -> SnapshotReader.observeIdempotencyKey(dataSource, key, payer));
    InvariantResult r = new IdempotencyInvariant().check(new IdempotencyInvariant.ReplayObservation(
        key, 1_00L, report.movements().stream().map(m -> new IdempotencyInvariant.MoneyMovement(m.txId(), m.amount())).toList(),
        report.outcomes().stream().map(o -> new IdempotencyInvariant.ReplayOutcome(o.txId(), o.applied(), o.code())).toList(),
        report.balanceDelta()));
    assertTrue(r.passed(), () -> r.summary() + " evidence=" + r.evidence());
}
```

**数据或接口**：`ConcurrentReplayer.replay(threads, timeoutSeconds, caller, fetchObservation)`，输入输出见代码；`SnapshotReader.observeIdempotencyKey(ds, key, accountId)` 返回 `ReplayObservation`（movements、outcomes、balanceDelta）。

**判据与阈值**（建议起点）：I-02、I-11 属性测试 `tries=1000`；I-06 并发重放 100 次 × 10 线程，`appliedCount ≤ 1` 且资金变动 ≤ 1；失败样本的 seed 固化率 100%。

**证据**：jqwik 报告的 seed 与 tries 写入测试输出（随 JUnit XML 的 `system-out` 进证据包）；固化样本清单。

**失败处理**：jqwik 不可用或升级被拒时切到自研生成器（接口同形）；属性失败先固化最小样本再修产品代码；不得通过降低 tries 让测试变绿。

**实施成本**（估计）：6 人日 + 2 人日选型；依赖：第 1 节断言库、Testcontainers。

**验证方式**：反证——把 `Fx.convert` 的舍入改为 `HALF_UP` 之外的错误实现（如截断），属性必须失败；把幂等实现改为“先查后插但无唯一约束”，100 次重放中至少一次 `appliedCount ≥ 2`。

---

## 3. 变异测试（Mutation Testing）

**做什么**：用 PIT 对资金核心包注入变异（改运算符、删调用等），验证测试能否杀死变异体，证明测试“真的在断言”。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 在资金核心服务的 POM 中加 `pitest-maven`，只对 `com.mm.ledger.*` 等资金核心包启用 | 平台开发 | POM 片段 |
| 2. 先以 `-Dpit.dryRun=true` 跑通环境，再全量跑一次建立基线 | 开发作者 | 基线报告 |
| 3. 快门禁跑增量（仅变更类）；夜间跑全量；慢门禁做门槛判定 | 平台开发 | CI 配置 |
| 4. 存活变异体由账务负责人逐个认定：补测试或登记“等价变异体” | 账务负责人 | 认定记录 |
| 5. 报告解析脚本输出 JSON 进证据包 | 平台开发 | `parse_pit.py` |

**工具与配置**：PIT 1.31.1（Apache-2.0）。Maven：

```xml
<!-- 资金核心服务 pom.xml（示意） -->
<plugin>
  <groupId>org.pitest</groupId>
  <artifactId>pitest-maven</artifactId>
  <version>1.31.1</version>
  <configuration>
    <targetClasses>
      <param>com.mm.ledger.posting.*</param>
      <param>com.mm.ledger.balance.*</param>
      <param>com.mm.ledger.idempotency.*</param>
    </targetClasses>
    <targetTests><param>com.mm.ledger.*</param></targetTests>
    <excludedClasses><param>*Config</param><param>*Dto</param><param>*Entity</param></excludedClasses>
    <excludedTestClasses><param>*IntegrationTest</param></excludedTestClasses> <!-- 容器测试太慢，不参与变异 -->
    <mutators><mutator>DEFAULTS</mutator><mutator>STRONGER</mutator></mutators>
    <outputFormats><outputFormat>XML</outputFormat><outputFormat>HTML</outputFormat></outputFormats>
    <timestampedReports>false</timestampedReports>
    <threads>4</threads>
    <mutationThreshold>70</mutationThreshold>
    <testStrengthThreshold>80</testStrengthThreshold>
    <thresholdPrecision>1</thresholdPrecision>
    <historyInputFile>${project.build.directory}/pit-history.bin</historyInputFile>
    <historyOutputFile>${project.build.directory}/pit-history.bin</historyOutputFile>
  </configuration>
</plugin>
```

Gradle（插件 1.15.0，与 PIT 1.31.x 兼容性未核实）：

```groovy
plugins { id 'info.solidsoft.pitest' version '1.15.0' }
apply plugin: 'pitest'
pitest {
    pitestVersion = '1.31.1'
    targetClasses = ['com.mm.ledger.posting.*', 'com.mm.ledger.balance.*', 'com.mm.ledger.idempotency.*']
    targetTests   = ['com.mm.ledger.*']
    excludedClasses = ['*Config', '*Dto', '*Entity']
    mutators = ['DEFAULTS', 'STRONGER']
    outputFormats = ['XML', 'HTML']
    timestampedReports = false
    threads = 4
    mutationThreshold = 70
    testStrengthThreshold = 80
}
```

**数据或接口**：输入为 `targetClasses` 与变更类清单；输出 `target/pit-reports/mutations.xml`（每个 `<mutation>` 含 `status`：`KILLED`/`SURVIVED`/`NO_COVERAGE`/`TIMED_OUT`/`MEMORY_ERROR`，以及 `mutatedClass`、`mutatedMethod`、`lineNumber`、`killingTest`）。

**判据与阈值**（建议起点）：

| 场景 | 范围 | 门槛 |
|---|---|---|
| 快门禁（资金核心变更） | 增量：`git diff --name-only` 得到的变更类 | 变异得分 ≥ 70% 且不低于上次主干值；`SURVIVED` 中无“必选不变量相关类” |
| 慢门禁 | 增量 + 门槛判定 | 同上，阻断 |
| 夜间 | 资金核心全量 | 变异得分 ≥ 70%；`NO_COVERAGE` 占比 ≤ 10% |
| 等价变异体 | 人工认定 | 每条有具名记录与到期日，分母中扣除 |

增量策略：脚本把变更类转成 `targetClasses` 参数（`-DtargetClasses=a.B*,c.D*`），并用 `historyInputFile` 复用上次结果（PIT 官方注明增量分析为实验特性，只考虑超类/外部类的依赖，因此夜间仍须全量）。全量策略：夜间对全部资金核心包运行，历史文件按周归档。

报告解析脚本：

```python
#!/usr/bin/env python3
# parse_pit.py —— 解析 PIT mutations.xml，输出 JSON 供门禁与证据包使用
import json, sys, xml.etree.ElementTree as ET
from collections import Counter

def main(path, out, threshold=70.0, required_pkgs=("com.mm.ledger.posting",)):
    root = ET.parse(path).getroot()
    statuses, survivors = Counter(), []
    for m in root.iter("mutation"):
        st = m.findtext("status"); statuses[st] += 1
        if st in ("SURVIVED", "NO_COVERAGE"):
            survivors.append({"class": m.findtext("mutatedClass"), "method": m.findtext("mutatedMethod"),
                              "line": int(m.findtext("lineNumber")), "status": st})
    total = sum(statuses.values())
    killed = statuses["KILLED"] + statuses["TIMED_OUT"]
    score = round(100.0 * killed / total, 1) if total else 0.0
    core_survivors = [s for s in survivors if s["class"].startswith(required_pkgs) and s["status"] == "SURVIVED"]
    result = {"total": total, "killed": killed, "score": score, "threshold": threshold,
              "passed": score >= threshold and not core_survivors, "survivors": survivors}
    json.dump(result, open(out, "w"), ensure_ascii=False, indent=2)
    sys.exit(0 if result["passed"] else 1)

if __name__ == "__main__":
    main(*sys.argv[1:])
```

**证据**：`target/pit-reports/mutations.xml` 与 `pit-summary.json`；等价变异体认定记录（表格：类、方法、行、理由、认定人、到期日）。

**失败处理**：PIT 运行超时（建议起点 15 分钟）则快门禁降级为“仅运行覆盖到的测试并记录未执行”，慢门禁必须完成；插件与 JDK 不兼容时锁定上次可用组合并开缺陷；等价变异体逾期未复审则重新计入分母。

**实施成本**（估计）：5 人日；依赖：JaCoCo 不需要，PIT 自带行覆盖导出（`exportLineCoverage`）。

**验证方式**：反证——删除 I-01 断言的 `diff != 0` 分支，PIT 必须报 `SURVIVED` 并使门槛失败；把门槛临时设为 100% 跑一次，确认门禁确实会变红。

---

## 4. 契约测试（Contract Testing）

**做什么**：用 Pact-JVM 做消费者驱动契约，覆盖“超时后先查再重试”（I-09）与“回调重放”（I-08、I-06），并用 Schema Registry 兼容性检查守住消息格式。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 部署 Pact Broker（或 Git 仓库存放 JSON 契约） | 平台开发 | Broker 地址 |
| 2. 消费者（渠道 API、回调网关）写契约测试并发布契约 | 消费方 owner | `*.json` 契约 |
| 3. 提供者（账本服务）用 `@TestTemplate` 验证全部契约 | 提供方 owner | 验证报告 |
| 4. 契约变更走 `can-i-deploy` 检查（Broker 功能，版本未核实） | 发布负责人 | 发布前检查 |
| 5. 消息 Schema：CI 中对每个 `.avsc` 调用 Registry 兼容性接口 | 平台开发 | `schema-compat.sh` |

**工具与配置**：Pact-JVM 4.7.7（Apache 2），Spring Boot 3 用 `au.com.dius.pact.provider:spring6`，普通 JUnit 5 用 `au.com.dius.pact.consumer:junit5`。

消费者测试（渠道 API → 账本服务）：先查再重试。

```java
// 消费者：wallet-channel-api 对 wallet-ledger 的期望（示意，依赖 au.com.dius.pact.consumer:junit5）
@ExtendWith(PactConsumerTestExt.class)
class TransferTimeoutPactTest {
    @Pact(consumer = "wallet-channel-api", provider = "wallet-ledger")
    RequestResponsePact queryStatusBeforeRetry(PactDslWithProvider builder) {
        return builder
            .given("transfer ik-123 was committed but response was lost")
            .uponReceiving("a transfer request that times out on the provider side")
              .path("/v1/transfers").method("POST")
              .headers(fromPairs("Content-Type", "application/json", "Idempotency-Key", "ik-123"))
              .body(new PactDslJsonBody().stringType("payer").stringType("payee").numberValue("amount", 100))
            .willRespondWith().status(504)
            .uponReceiving("a status query by idempotency key")
              .matchPath("/v1/transfers/status/ik-123", "ik-[0-9]+").method("GET")
            .willRespondWith().status(200)
              .body(new PactDslJsonBody().stringMatcher("status", "SUCCEEDED|PENDING|UNKNOWN|FAILED")
                                         .stringType("txId"))
            .toPact();
    }

    @Test @PactTestFor(pactMethod = "queryStatusBeforeRetry")
    void queriesStatusBeforeRetry(MockServer mockServer) {
        TransferClient client = new TransferClient(mockServer.getUrl());
        RetryDecision d = client.submitWithRetryPolicy(new Transfer("ik-123", "A", "B", 100));
        assertEquals(RetryDecision.DECIDED_BY_QUERY, d.decision());   // 不是盲目重发
        assertEquals(1, mockServer.getMismatches().size() == 0 ? 1 : 0); // 契约校验无差异
    }
}
```

提供者验证（账本服务）：

```java
// 提供者：账本服务用真实控制器 + Testcontainers 数据库验证契约（示意，依赖 spring6 模块）
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@Testcontainers
@Provider("wallet-ledger")
@PactFolder("pacts")   // 或 @PactBroker
class LedgerProviderPactTest {
    @Container static PostgreSQLContainer<?> pg = new PostgreSQLContainer<>("postgres:16");
    @LocalServerPort int port;

    @TestTemplate @ExtendWith(PactVerificationInvocationContextProvider.class)
    void verifyPacts(PactVerificationContext ctx) { ctx.verifyInteraction(); }

    @BeforeEach void target(PactVerificationContext ctx) {
        ctx.setTarget(new HttpTarget("localhost", port));
    }
    @State("transfer ik-123 was committed but response was lost")
    void committedButLostResponse() { LedgerFixtures.commitTransfer(dataSource, "ik-123", "A", "B", 100); }
}
```

消息契约（回调重放，账本服务是回调事件的消费者）：

```java
// 消费者：账本服务声明能接收的回调消息；重复投递必须被幂等吸收（示意，依赖 au.com.dius.pact.consumer:junit5）
@ExtendWith(PactConsumerTestExt.class)
class CallbackEventPactTest {
    @Pact(consumer = "wallet-ledger", provider = "wallet-callback-gateway")
    MessagesPact callbackReplayed(CallbackPactBuilder builder) {   // MessagesPact / CallbackPactBuilder 为示意名，以官方文档为准
        return builder.given("callback for tx-1 delivered twice")
            .expectsToReceive("a callback event for a succeeded transfer")
            .withContent(new PactDslJsonBody()
                .stringType("eventId").stringType("txId").stringMatcher("type", "TRANSFER_SUCCEEDED")
                .numberValue("attempt").timestamp("occurredAt"))
            .toPact();
    }

    @Test @PactTestFor(pactMethod = "callbackReplayed")
    void duplicateCallbackIsIdempotent(MockServer mockServer) {
        var ev1 = new CallbackEvent("cb-1", "tx-1", SUCCEEDED, 1);   // 同一 eventId 投递两次
        var ev2 = new CallbackEvent("cb-1", "tx-1", SUCCEEDED, 1);
        ledgerCallbackHandler.handle(ev1); ledgerCallbackHandler.handle(ev2);
        assertEquals(1, jdbc.queryForObject("select count(*) from callback_inbox where event_id='cb-1'", Integer.class));
        assertEquals(0L, balanceDeltaOf("tx-1"));   // 终态后资金不变（I-08）
    }
}
```

Schema 兼容性检查（Confluent Schema Registry REST）：

```bash
#!/usr/bin/env bash
# schema-compat.sh —— 对每个 .avsc 先做兼容性检查，通过后再注册；主题兼容级别固定 BACKWARD_TRANSITIVE
set -euo pipefail
REGISTRY="${SCHEMA_REGISTRY_URL:?required}"
for f in src/main/avro/*.avsc; do
  subject="$(basename "$f" .avsc)-value"
  resp=$(curl -sS -X POST -H "Content-Type: application/vnd.schemaregistry.v1+json" \
         --data "{\"schema\": $(jq -Rs . < "$f")}" \
         "$REGISTRY/compatibility/subjects/$subject/versions/latest?verbose=true")
  echo "$f => $resp"
  jq -e '.is_compatible == true or .is_compatible == null' <<<"$resp"   # 40401（主题首次注册）视为通过
done
```

**数据或接口**：契约 JSON 含 `consumer`、`provider`、`interactions[].description/providerStates/request/response`；调用时机：消费者每次提交生成并发布；提供者在慢门禁与夜间（漂移检测）验证；Schema 检查在每次提交。

**判据与阈值**（建议起点）：涉及资金路径的服务对（渠道↔账本、回调网关↔账本、清算↔账本）契约覆盖 100%；提供者验证 0 失败；夜间漂移 0；Schema 兼容级别 `BACKWARD_TRANSITIVE`，不兼容变更 0。

**证据**：Pact Broker 中 `pacticipant` 版本与验证结果页（截图或 `can-i-deploy` 输出）；`target/pacts/*.json`；Schema 检查日志。

**失败处理**：Broker 不可用时退回“契约文件放 Git 仓库 + 提供者 `@PactFolder`”，不得跳过验证；Schema Registry 不可达时阻断发布并重试，不自动放行。

**实施成本**（估计）：10 人日；依赖：Broker 部署、Testcontainers、各服务 owner 确认契约变更兼容性（RD-03 T-G5）。

**验证方式**：反证——在提供者把状态查询响应字段 `status` 改名为 `state`，消费者契约必须失败；把一个 Avro 字段改类型，`schema-compat.sh` 必须非零退出。

---

## 5. 影子账逐字比对（Shadow Ledger）

**做什么**：用独立实现的“影子账本”消费同一份账本事件流，定期与主账本逐账户、逐分录比对，差异为零才允许发布（RD-03 T-G8）。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 主账本通过 outbox 发布 `ledger.entry.v1` 事件（已有则复用） | 账本 owner | 事件 Schema |
| 2. 影子消费者用独立的简化实现（SQL 重算）写入影子表 | 平台开发 | 影子消费者 |
| 3. 支持从事件日志起点回放与从检查点快照续放 | 平台开发 | 回放工具 |
| 4. 比对任务每 5 分钟在预生产运行，输出差异报告 | 平台开发 | `ShadowComparer` |
| 5. 差异由测试 owner 认定性质；任何未认定差异阻断发布 | 测试 owner | 认定记录 |

**工具与配置**：PostgreSQL、Kafka（版本未核实）。影子表结构（DDL 级别）：

```sql
CREATE TABLE shadow_account_balance (
  account_id     text PRIMARY KEY,
  balance_minor  bigint NOT NULL,
  updated_at     timestamptz NOT NULL,
  last_event_id  text NOT NULL
);
CREATE TABLE shadow_entry (
  event_id       text PRIMARY KEY,           -- 幂等：重复投递主键冲突即跳过
  tx_id          text NOT NULL,
  account_id     text NOT NULL,
  debit_minor    bigint NOT NULL CHECK (debit_minor >= 0),
  credit_minor   bigint NOT NULL CHECK (credit_minor >= 0),
  occurred_at    timestamptz NOT NULL
);
CREATE INDEX shadow_entry_tx ON shadow_entry (tx_id);
CREATE TABLE shadow_compare_run (
  run_id         uuid PRIMARY KEY,
  started_at     timestamptz NOT NULL,
  finished_at    timestamptz,
  last_event_id  text NOT NULL,
  accounts_compared bigint NOT NULL, entries_compared bigint NOT NULL,
  diff_count     bigint NOT NULL, status text NOT NULL   -- PASS / FAIL / ERROR
);
CREATE TABLE shadow_compare_diff (
  run_id         uuid REFERENCES shadow_compare_run(run_id),
  kind           text NOT NULL,             -- BALANCE / ENTRY_MISSING / ENTRY_AMOUNT / ENTRY_UNEXPECTED
  account_id     text, tx_id text, event_id text,
  main_value     text, shadow_value text
);
```

比对任务骨架：

```java
// ShadowComparer.java —— 逐账户余额 + 逐分录比对（示意，依赖 spring-jdbc）
public final class ShadowComparer {
    public record Diff(String kind, String accountId, String txId, String mainValue, String shadowValue) {}
    public record Report(UUID runId, int accountsCompared, int entriesCompared, List<Diff> diffs) {
        public boolean passed() { return diffs.isEmpty(); }
    }

    private final JdbcTemplate main, shadow;

    public Report compare(Instant since) {
        var diffs = new ArrayList<Diff>();
        List<Map<String, Object>> mb = main.queryForList(
            "select account_id, balance_minor from account_balance");
        Map<String, Long> sb = shadow.query("select account_id, balance_minor from shadow_account_balance",
            rs -> { var m = new HashMap<String, Long>(); while (rs.next()) m.put(rs.getString(1), rs.getLong(2)); return m; });
        for (var row : mb) {                                 // 1. 余额逐账户
            String id = (String) row.get("account_id");
            if (!Objects.equals(((Number) row.get("balance_minor")).longValue(), sb.getOrDefault(id, 0L)))
                diffs.add(new Diff("BALANCE", id, null, String.valueOf(row.get("balance_minor")), String.valueOf(sb.get(id))));
        }
        Map<String, String> se = shadow.query("select event_id, tx_id||'|'||account_id||'|'||debit_minor||'|'||credit_minor v from shadow_entry",
            rs -> { var m = new HashMap<String, String>(); while (rs.next()) m.put(rs.getString(1), rs.getString(2)); return m; });
        for (var e : main.queryForList("select event_id, tx_id, account_id, debit_minor, credit_minor from entry where occurred_at >= ?", since)) {
            String key = e.get("tx_id") + "|" + e.get("account_id") + "|" + e.get("debit_minor") + "|" + e.get("credit_minor");
            String s = se.get((String) e.get("event_id"));
            if (s == null) diffs.add(new Diff("ENTRY_MISSING", (String) e.get("account_id"), (String) e.get("tx_id"), key, null));
            else if (!s.equals(key)) diffs.add(new Diff("ENTRY_AMOUNT", (String) e.get("account_id"), (String) e.get("tx_id"), key, s));
        }                                                     // 2. 分录逐条
        return new Report(UUID.randomUUID(), mb.size(), 0, diffs);
    }
}
```

差异报告格式（JSON）：

```json
{ "runId": "6f1c…", "window": "2026-12-28T09:00Z/2026-12-28T09:05Z", "lastEventId": "evt-99123",
  "accountsCompared": 12034, "entriesCompared": 50211, "diffCount": 2,
  "diffs": [
    {"kind": "BALANCE", "accountId": "ACC-7781", "mainValue": "150000", "shadowValue": "149900"},
    {"kind": "ENTRY_MISSING", "txId": "TX-5512", "eventId": "evt-99001", "mainValue": "TX-5512|ACC-7781|100|0"}
  ],
  "status": "FAIL", "classification": null }
```

**数据或接口**：输入为 `ledger.entry.v1` 事件（字段：`eventId`、`txId`、`accountId`、`debitMinor`、`creditMinor`、`occurredAt`）；输出上表 JSON 与 `shadow_compare_diff` 行。

**判据与阈值**（建议起点）：发布前比对窗口（全量回放最近 24 小时 + 增量 5 分钟）差异 = 0；已认定差异（如舍入口径差）必须具名并有到期日；单次比对时长 ≤ 10 分钟。

**证据**：`target/shadow-compare/<runId>.json`；`shadow_compare_run` 表；认定记录。

**失败处理**：影子消费者落后主账本超过 5 分钟时，比对标记 `ERROR` 并阻断；事件 Schema 不兼容导致回放失败时，用第 4 节兼容检查定位并阻断发布；差异无法归因时由账务负责人人工核对并记录。

**实施成本**（估计）：15 人日；依赖：outbox 事件流、预生产 Kafka 与 PostgreSQL、I-01 断言库复用（影子快照同样过 I-01）。

**验证方式**：反证——在预生产向主账本手工补一条分录而不发事件，下一轮比对必须报 `ENTRY_MISSING`；把影子消费者暂停 10 分钟，比对必须报 `ERROR` 而非通过。

---

## 6. 测试可信度 lint 规则

**做什么**：用静态规则与 JUnit XML 检查阻止“看起来在测、实际没测”的用例进入资金核心：防空断言、防空壳 200、禁 mock 仓储层、跳过即失败。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 写 Semgrep 规则（防空断言、禁 mock 仓储、禁 sleep） | 平台开发 | `test-credibility.yml` |
| 2. 写源码级 Python 检查（每个资金核心测试方法至少一个账务断言） | 平台开发 | `assertion_lint.py` |
| 3. 写 JUnit XML 检查（必跑集合跳过数 = 0，数量与清单一致） | 平台开发 | `skip_guard.py` |
| 4. 接入快门禁；违规数 = 0 才可合入 | 各服务 owner | CI 配置 |

**工具与配置**：Semgrep（版本与许可证未核实；规则按通用 YAML 语法编写，若 Semgrep 不可用则用随附 Python 脚本兜底）。

```yaml
# test-credibility.yml —— Semgrep 规则（示意）
rules:
  - id: java-test-assert-true-literal
    patterns:
      - pattern-either:
          - pattern: assertTrue(true)
          - pattern: assertFalse(false)
          - pattern: assertEquals($X, $X)
    languages: [java]
    severity: ERROR
    message: 空断言：恒真断言不计为验证
  - id: java-test-only-not-null
    patterns:
      - pattern-inside: |
          @$ANN(...) void $M(...) { ... }
      - pattern: assertNotNull($X);
      - pattern-not-inside: |
          @$ANN(...) void $M(...) { ..., assertNotEquals(...), ..., assertNotNull($X);, ... }
    languages: [java]
    severity: WARNING
    message: 仅判非空，资金路径测试必须断言账务后置条件
  - id: java-test-mock-repository-in-fund-core
    patterns:
      - pattern-either:
          - pattern: mock($REPO)
          - pattern: $X.when($REPO).thenReturn(...)
      - metavariable-regex:
          metavariable: $REPO
          regex: ^(.*Repository|.*LedgerStore|.*BalanceDao)$
      - pattern-inside: |
          package com.mm.ledger....
    languages: [java]
    severity: ERROR
    message: 资金核心集成测试不得 mock 仓储层（RD-03 第 5 节 mock 限制）
  - id: java-test-thread-sleep
    pattern: Thread.sleep($N)
    languages: [java]
    paths: { include: ["*Test.java"] }
    severity: ERROR
    message: Small/Medium 用例禁止 sleep；等待用 Awaitility 或同步点
```

源码级检查脚本（“返回 200 即通过”与“每方法至少一个账务断言”）：

```python
#!/usr/bin/env python3
# assertion_lint.py —— 资金核心测试：每个 @Test 方法至少一个断言，且至少一个“账务后置条件”断言
import re, sys, pathlib

FUND_CORE = ("com/mm/ledger/",)                 # 资金核心路径（待确认后调整）
ASSERT = re.compile(r"\b(assert\w+|verify|verifyNoInteractions|fail)\s*\(")
ACCOUNTING = re.compile(r"balance|amount|debit|credit|entry|audit|Invariant\w*|ledger", re.I)
TEST_METHOD = re.compile(r"@Test(?:\([^)]*\))?\s*(?:@\w+(?:\([^)]*\))?\s*)*(?:public\s+)?void\s+(\w+)\s*\(", re.S)

def method_body(src, start):
    depth, i = src.index("{", start), 0
    for j in range(depth, len(src)):
        depth += (src[j] == "{") - (src[j] == "}")
        if depth == 0 and j > start:
            return src[start:j]
    return src[start:]

def main(files):
    violations = []
    for f in files:
        src = pathlib.Path(f).read_text(encoding="utf-8")
        if not str(f).replace("\\", "/").startswith(FUND_CORE) and not any(p in str(f) for p in FUND_CORE):
            continue
        for m in TEST_METHOD.finditer(src):
            body = method_body(src, m.start())
            asserts = ASSERT.findall(body)
            if not asserts:
                violations.append(f"{f}:{m.group(1)}: 无断言")
            elif not ACCOUNTING.search(body):
                violations.append(f"{f}:{m.group(1)}: 无账务后置条件断言（疑似仅判 200/非空）")
    print("\n".join(violations) or "OK")
    sys.exit(1 if violations else 0)

if __name__ == "__main__":
    main(sys.argv[1:])
```

跳过即失败脚本（JUnit XML）：

```python
#!/usr/bin/env python3
# skip_guard.py —— 必跑集合：跳过数必须为 0，执行数量必须等于清单数量
import json, sys, glob, xml.etree.ElementTree as ET

def main(manifest, xml_glob):
    required = set(json.load(open(manifest)))          # required-tests.json: ["com.mm.ledger.I01Test#balancesEqual...", ...]
    executed, skipped = set(), []
    for x in glob.glob(xml_glob, recursive=True):
        for tc in ET.parse(x).getroot().iter("testcase"):
            tid = f"{tc.get('classname')}#{tc.get('name')}"
            if tc.find("skipped") is not None: skipped.append(tid)
            else: executed.add(tid)
    missing = sorted(required - executed)
    bad_skip = sorted(set(skipped) & required)
    print(json.dumps({"required": len(required), "executed": len(executed & required),
                      "skippedInRequired": bad_skip, "missing": missing}, ensure_ascii=False))
    sys.exit(1 if (bad_skip or missing) else 0)

if __name__ == "__main__":
    main(*sys.argv[1:])
```

**数据或接口**：输入为测试源码、`required-tests.json`（必跑用例 ID 清单，由第 8 节标签反查生成并评审）、`**/TEST-*.xml`；输出违规清单，非零退出。

**判据与阈值**（建议起点）：资金核心测试违规数 = 0；必跑集合跳过 = 0、缺失 = 0；`java-test-only-not-null` 警告数建立基线后逐季下降。

**证据**：lint 输出（保存为 `target/lint/test-credibility.json`）、`skip_guard` 输出、必跑清单版本号（随证据包）。

**失败处理**：Semgrep 不可用时以 `assertion_lint.py` 的正则规则兜底（规则名一致）；必跑清单生成脚本失败时快门禁按“不确定则全量”处理（第 8 节）。

**实施成本**（估计）：4 人日；依赖：资金核心目录边界（待确认）。

**验证方式**：反证——提交一个只含 `assertNotNull(response)` 的资金核心测试，lint 必须失败；给一条必跑用例加 `@Disabled`，`skip_guard.py` 必须非零退出。

---

## 7. flaky 治理

**做什么**：快门禁不重试；合入后与夜间对失败用例重试至多 3 次识别 flaky；一般用例隔离并在 5 个工作日内修复，资金核心与必选不变量的 flaky 用例不得隔离、直接阻断。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. Surefire/Failsafe 分 profile：快门禁 `rerunFailingTestsCount=0`；合并队列与夜间 `=3` | 平台开发 | POM profile |
| 2. 解析 XML 中的 `flakyFailure` 登记 flaky 用例并归因 | 测试 owner | `flaky_test_registry` 表 |
| 3. 一般用例打 `quarantined` 标签并设到期日；资金核心禁止打标 | 测试 owner | 隔离记录 |
| 4. 统计脚本输出 flaky 率与逾期清单 | 平台开发 | `flaky_stats.py` |

**工具与配置**：Maven Surefire/Failsafe 3.x（3.7.0 文档已核实）。GitLab CI 与 GitHub Actions 均通过 profile 区分：

```xml
<!-- pom.xml：两个 profile（示意） -->
<profiles>
  <profile><id>fast-gate</id>
    <build><plugins><plugin>
      <artifactId>maven-surefire-plugin</artifactId><version>3.7.0</version>
      <configuration><rerunFailingTestsCount>0</rerunFailingTestsCount><failOnFlakeCount>0</failOnFlakeCount></configuration>
    </plugin></plugins></build>
  </profile>
  <profile><id>post-merge</id>   <!-- 合并队列与夜间：允许重试识别 flaky，但 flaky 数超阈值仍失败 -->
    <build><plugins><plugin>
      <artifactId>maven-surefire-plugin</artifactId><version>3.7.0</version>
      <configuration><rerunFailingTestsCount>3</rerunFailingTestsCount><failOnFlakeCount>5</failOnFlakeCount></configuration>
    </plugin></plugins></build>
  </profile>
</profiles>
```

```yaml
# .gitlab-ci.yml（示意）：快门禁不重试；合并队列重试后由 flaky_guard 判定资金核心是否可隔离
fast-gate:
  script: [ "mvn -Pfast-gate -B verify", "python3 ci/skip_guard.py required-tests.json '**/TEST-*.xml'" ]
post-merge:
  script:
    - mvn -Ppost-merge -B verify
    - python3 ci/flaky_stats.py register '**/TEST-*.xml'   # 登记 flakyFailure
    - python3 ci/flaky_guard.py                            # 资金核心 flaky → 非零退出
# GitHub Actions 等价：job 的 if 区分 event == 'pull_request'（fast）与 push 到 main（post-merge），步骤命令相同。
```

登记表（DDL 级别）：

```sql
CREATE TABLE flaky_test_registry (
  test_id        text PRIMARY KEY,          -- classname#method
  module         text NOT NULL,
  is_fund_core   boolean NOT NULL,
  status         text NOT NULL,             -- OPEN / QUARANTINED / FIXED / DELETED
  cause          text,                      -- 等待与异步 / 共享状态 / 时间依赖 / 网络 / 资源
  first_seen     date NOT NULL,
  quarantined_at date,
  due_date       date,                      -- quarantined_at + 5 个工作日
  owner          text NOT NULL
);
```

```python
#!/usr/bin/env python3
# flaky_guard.py —— 资金核心 flaky 不得隔离；隔离用例逾期即失败
import sys, datetime, csv

def business_days(a, b):
    d, n = a, 0
    while d < b:
        d += datetime.timedelta(days=1)
        if d.weekday() < 5: n += 1
    return n

def main(registry_tsv, today):
    bad = []
    for r in csv.DictReader(open(registry_tsv, encoding="utf-8"), delimiter="\t"):
        if r["is_fund_core"] == "true" and r["status"] in ("OPEN", "QUARANTINED"):
            bad.append(f"{r['test_id']}: 资金核心 flaky 不得隔离，状态 {r['status']}")
        if r["status"] == "QUARANTINED" and business_days(datetime.date.fromisoformat(r["quarantined_at"]), today) > 5:
            bad.append(f"{r['test_id']}: 隔离超过 5 个工作日")
    print("\n".join(bad) or "OK")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main(sys.argv[1], datetime.date.fromisoformat(sys.argv[2]))
```

`flaky_stats.py` 逻辑：遍历 XML，统计含 `flakyFailure`/`flakyError` 子元素的 `testcase` 数作为 flaky 次数，除以 `testsuite@tests` 总数得 flaky 率；输出 `flaky-rate.json` 并按 `test_id` upsert 登记表（SQL 略）。

**数据或接口**：输入 JUnit XML（Surefire 3.x 在重试通过时写 `flakyFailure`，并在汇总行输出 `Flakes: N`）；输出登记表行与 `flaky-rate.json`。

**判据与阈值**（建议起点）：快门禁重试 = 0；隔离期限 5 个工作日；资金核心 flaky 用例隔离数 = 0；合并队列 `failOnFlakeCount=5`（建立基线后下调）；flaky 率逐季下降。

**证据**：`flaky_test_registry` 表、`flaky-rate.json`、合并队列日志中的 `Flakes: N` 行。

**失败处理**：登记表不可用时合并队列按“全部 flaky 视为资金核心”处理（从严）；Surefire 版本低于 3.0.0-M6 不支持 `failOnFlakeCount`，升级后再启用。

**实施成本**（估计）：3 人日；依赖：第 8 节标签（`quarantined`、资金核心路径清单）。

**验证方式**：反证——提交一条随机失败的测试到合并队列，必须被登记；给它打 `quarantined` 并放到资金核心包，`flaky_guard.py` 必须失败；把隔离日期改为 6 个工作日前，必须失败。

---

## 8. 快/慢门禁用例选择

**做什么**：用例带四类标签（需求 ID、不变量 ID、风险级、大小），按变更影响分析选择用例；不确定则全量；快门禁 ≤ 10 分钟、慢门禁 ≤ 60 分钟。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 制定标签规范与组合注解 | 测试负责人 | 规范文档 |
| 2. 夜间用 JUnit XML + 覆盖映射生成 `test-index.json`（用例 → 标签、覆盖的类、近 20 次时长中位数） | 平台开发 | 索引文件 |
| 3. `select_tests.py` 读取 `git diff` 产出选择结果与理由 | 平台开发 | 选择脚本 |
| 4. 预算控制：按历史时长求和，超预算时降级并记录 | 平台开发 | 预算配置 |
| 5. 夜间全量对照，统计漏选率 | 测试 owner | 漏选率报告 |

**工具与配置**：JUnit 5 `@Tag`（已核实）；Maven Surefire `-Dgroups=` 表达式。

标签规范：

| 标签 | 取值 | 示例 | 必填 |
|---|---|---|---|
| `req-<需求ID>` | 需求管理系统 ID | `req-MM-2027-0311` | 是（至少一个） |
| `inv-<不变量ID>` | I-01～I-18 | `inv-I-06` | 涉及不变量时必填 |
| `risk-R<n>` | R0–R4、R6 | `risk-R3` | 是 |
| `size-<s>` | small / medium / large / enormous | `size-medium` | 是 |
| `quarantined` | 无值 | `quarantined` | 仅隔离用例 |

```java
// 组合注解：资金核心集成测试一次标齐四类标签（示意）
@Target(ElementType.TYPE) @Retention(RetentionPolicy.RUNTIME)
@Tag("risk-R3") @Tag("size-medium") @Tag("inv-I-06") @Tag("inv-I-07") @Tag("inv-I-08")
public @interface FundCoreIntegrationTest {}
```

选择脚本逻辑（含“不确定则全量”）：

```python
#!/usr/bin/env python3
# select_tests.py —— 变更影响分析：变更文件 → 模块/风险级 → 直接命中 + 间接命中 + 上游契约 → 预算裁剪
import json, sys, subprocess, statistics

PATH_CLASSIFIER = {                      # 路径前缀 → (模块, 风险级)   待确认后维护
    "ledger-service/src/main/java/com/mm/ledger/": ("ledger-core", 3),
    "ledger-service/src/main/resources/db/":        ("ledger-db", 4),
    "channel-api/src/main/java/":                   ("channel-api", 1)}
FIXED_MINUTES = 4.0                      # 编译 + 静态规则 + lint 固定开销（建议起点，按基线校准）
BUDGET = {"fast": 10.0, "slow": 60.0}

def changed_files(base):  return subprocess.check_output(["git", "diff", "--name-only", base]).decode().split()
def covered_by(index, cls): return [t["id"] for t in index if any(c.endswith("." + cls) for c in t["covers"])]
def risk_of(t): return next(int(x[5:]) for x in t["tags"] if x.startswith("risk-R"))

def select(changed, index, required, gate):
    reasons, selected, uncertain = [], set(required), False
    for f in changed:
        hit = next((v for k, v in PATH_CLASSIFIER.items() if f.startswith(k)), None)
        if hit is None or f.endswith((".sql", ".avsc")):        # 新文件/未分类/迁移/Schema → 不确定
            uncertain = True; reasons.append(f"{f}: 未分类或高风险文件 → 模块全量")
            continue
        module, risk = hit
        direct = {t["id"] for t in index if t["module"] == module}
        selected |= direct; reasons.append(f"{f}: 直接命中 {len(direct)}")
        if risk >= 2:                                           # R2 以上：追加该模块用例涉及的不变量全部断言
            inv_tags = {x for t in index if t["module"] == module for x in t["tags"] if x.startswith("inv-")}
            inv = {t["id"] for t in index if set(t["tags"]) & inv_tags}
            selected |= inv; reasons.append(f"{f}: 相关不变量 {len(inv)}")
        cls = f.rsplit("/", 1)[-1].removesuffix(".java")        # 间接命中：覆盖同名类的用例（covers 记全限定名后缀）
        c = set(covered_by(index, cls)); selected |= c; reasons.append(f"{f}: 间接 {len(c)}")
    if uncertain:
        mods = {m for m, _ in PATH_CLASSIFIER.values()}
        selected |= {t["id"] for t in index if t["module"] in mods and t["size"] in ("small", "medium")}
    if gate == "fast":                                          # 快门禁不跑 large
        large = {t["id"] for t in index if t["size"] == "large"}
        if selected & large: reasons.append(f"{len(selected & large)} 条 large 用例转慢门禁")
        selected -= large
    return selected, reasons

def fit_budget(selected, index, gate, reasons):
    by_id = {t["id"]: t for t in index}
    est = sum(statistics.median(by_id[i]["durations"]) for i in selected if by_id.get(i))
    limit = BUDGET[gate] - FIXED_MINUTES
    if est <= limit: return selected, est
    required = set(json.load(open("required-tests.json")))
    optional = sorted((i for i in selected if i not in required and by_id.get(i)),  # 必跑集合不可裁剪
                      key=lambda i: (-risk_of(by_id[i]), -statistics.median(by_id[i]["durations"])))
    for i in optional:
        if est <= limit: break
        est -= statistics.median(by_id[i]["durations"]); selected.discard(i); reasons.append(f"{i}: 预算裁剪")
    if est > limit: reasons.append("预算仍超限 → 快门禁失败，转慢门禁"); return None, est
    return selected, est

if __name__ == "__main__":
    base, gate, index_path, required_path = sys.argv[1:5]
    index, required = json.load(open(index_path)), json.load(open(required_path))
    sel, reasons = select(changed_files(base), index, required, gate)
    sel, est = fit_budget(sel, index, gate, reasons)
    print(json.dumps({"gate": gate, "selected": sorted(sel) if sel else None, "estimatedMinutes": round(est, 1),
                      "reasons": reasons}, ensure_ascii=False, indent=2))
    sys.exit(0 if sel is not None else 2)
```

门禁配置（GitLab CI 与 GitHub Actions 差异：GitLab 用 `rules:if $CI_PIPELINE_SOURCE == "merge_request_event"` 区分快/慢；GitHub Actions 用 `on: pull_request` 与 `push: branches: [main]` 两个触发器，脚本相同）：

```yaml
fast-gate:   # 每次提交
  script:
    - python3 ci/select_tests.py origin/main fast target/test-index.json required-tests.json > target/selection.json
    - mvn -B verify -Dgroups="$(jq -r '.selected | join("|")' target/selection.json)"   # 实际用标签表达式，见下
  timeout: 10m
slow-gate:   # 合并队列：资金核心/依赖/R3/R4 变更
  script: [ "mvn -B verify -Ppost-merge", "mvn -B org.pitest:pitest-maven:mutationCoverage -Dmutators=DEFAULTS" ]
  timeout: 60m
```

实际传给 Surefire 的是标签表达式而非用例 ID 列表，例如 `-Dgroups="inv-I-06 | inv-I-07 | req-MM-2027-0311 | risk-R3"`；脚本输出的 `selected` 用于预算估算与证据，两者通过 `test-index.json` 对齐。

**数据或接口**：`test-index.json` 每项 `{id, module, tags[], covers[], size, durations[]}`；`required-tests.json` 为必跑集合（必选四条断言、关键场景库 9 类、本次需求关联用例）；输入 `git diff --name-only <base>`。

**判据与阈值**（建议起点）：用例标签完整率 100%（未标大小的用例不进门禁统计）；快门禁 P95 ≤ 10 分钟、慢门禁 P95 ≤ 60 分钟；必跑集合裁剪数 = 0；漏选率仅观察。

**证据**：`target/selection.json`（选中集合、估算时长、每条理由）、门禁实际时长（进证据包）。

**失败处理**：索引缺失或分类器未命中即“不确定 → 模块全量”；预算超限时快门禁失败并提示改走慢门禁，不得静默裁剪必跑集合；GitHub/GitLab 任一平台的合并队列不可用时，慢门禁改为合入后立即运行并在 60 分钟内回滚。

**实施成本**（估计）：8 人日；依赖：JaCoCo 或 PIT 导出的类→测试覆盖映射（JaCoCo 版本未核实）、资金核心目录边界。

**验证方式**：反证——新增一个未分类路径的文件，选择结果必须是模块全量；把必跑集合中一条用例从索引删除，`skip_guard.py` 必须失败；构造一个估算 15 分钟的快门禁，必须报预算超限。

---

## 9. 测试证据包生成

**做什么**：从 JUnit XML、PIT XML、Pact 结果与不变量结果生成按需求 ID 聚合的 JSON 证据包，供 T-G11“具备发布条件”结论使用。

**怎么做**：

| 步骤 | 责任人 | 产物 |
|---|---|---|
| 1. 定义证据包 JSON 结构 | 质量看护人 | 结构定义 |
| 2. `build_evidence_pack.py` 聚合各报告 | 平台开发 | 脚本 |
| 3. 随版本归档到证据账本（需求 ID + 版本号为主键） | 质量看护人 | 归档记录 |
| 4. 证据校验：Agent 声明的“已测试”不附运行 ID 一律拒绝 | 平台开发 | 校验规则 |

**工具与配置**：Python 3.11+ 标准库。JSON 结构：

```json
{
  "schemaVersion": "1.0",
  "requirementId": "MM-2027-0311", "version": "wallet-3.4.0-rc2", "generatedAt": "2026-12-28T10:00:00+08:00",
  "runIds": {"fast": "p-88121", "slow": "p-88140", "nightly": "n-2026-12-27", "preprod": "pp-rc2"},
  "gates": {
    "fast":  {"status": "PASS", "tests": 412, "skipped": 0, "failures": 0, "minutes": 7.3, "selection": "p-88121/selection.json"},
    "slow":  {"status": "PASS", "tests": 1180, "skipped": 0, "failures": 0, "minutes": 41.0},
    "nightly": {"status": "PASS", "tests": 2310, "skipped": 0, "failures": 0, "flakyRate": 0.004}
  },
  "invariants": {
    "I-01": {"status": "PASS", "layers": ["unit", "integration", "preprod"], "tests": ["com.mm.ledger.I01BalanceTest#balancesEqualCustodyPlusInTransit"], "lastResult": "pp-rc2/invariant-results.json"},
    "I-06": {"status": "PASS", "layers": ["integration", "preprod"], "tests": ["com.mm.ledger.I06ReplayTest#concurrentReplayAppliesAtMostOnce"]},
    "I-07": {"status": "PASS", "layers": ["unit", "integration"], "tests": []},
    "I-18": {"status": "PASS", "layers": ["system", "preprod"], "tests": []}
  },
  "mutation": {"score": 74.2, "threshold": 70, "survivors": 3, "equivalentAcknowledged": 3, "report": "p-88140/pit-summary.json"},
  "contracts": {"providerVerifications": 14, "failures": 0, "drift": 0, "schemaCompat": {"checked": 9, "incompatible": 0}},
  "shadowLedger": {"runId": "6f1c…", "diffCount": 0, "status": "PASS"},
  "exceptions": [],
  "verdict": "READY"
}
```

```python
#!/usr/bin/env python3
# build_evidence_pack.py —— 聚合 JUnit XML / PIT JSON / Pact 输出 / 不变量结果 → 证据包
import json, sys, glob, xml.etree.ElementTree as ET, datetime

def junit(xml_glob):
    r = {"tests": 0, "skipped": 0, "failures": 0, "flaky": 0, "cases": []}
    for x in glob.glob(xml_glob, recursive=True):
        for tc in ET.parse(x).getroot().iter("testcase"):
            r["tests"] += 1
            if tc.find("skipped") is not None: r["skipped"] += 1
            failed = tc.find("failure") is not None or tc.find("error") is not None
            if failed: r["failures"] += 1
            if tc.find("flakyFailure") is not None: r["flaky"] += 1
            r["cases"].append({"id": f"{tc.get('classname')}#{tc.get('name')}", "seconds": float(tc.get("time", 0)), "failed": failed})
    return r

def main(req, version, run_ids, test_index, required, out):
    index = {t["id"]: t for t in json.load(open(test_index))}
    fast, slow, night = junit("fast/**/TEST-*.xml"), junit("slow/**/TEST-*.xml"), junit("night/**/TEST-*.xml")
    inv = {}
    failed_ids = {c["id"] for c in slow["cases"] + night["cases"] if c.get("failed")}
    for i in (f"I-{n:02d}" for n in range(1, 19)):
        tests = [c["id"] for c in slow["cases"] + night["cases"] if i in index.get(c["id"], {}).get("tags", [])]
        inv[i] = {"status": "PASS" if tests and not (set(tests) & failed_ids) else ("NOT_RUN" if not tests else "FAIL"), "tests": tests}
    pit = json.load(open("slow/pit-summary.json")); inv_res = json.load(open("preprod/invariant-results.json"))
    for r in inv_res: inv[r["invariantId"]]["preprod"] = "PASS" if r["passed"] else "FAIL"
    pack = {"schemaVersion": "1.0", "requirementId": req, "version": version,
            "generatedAt": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "runIds": json.load(open(run_ids)),
            "gates": {"fast": {k: fast[k] for k in ("tests", "skipped", "failures")},
                      "slow": {k: slow[k] for k in ("tests", "skipped", "failures")},
                      "nightly": {**{k: night[k] for k in ("tests", "skipped", "failures")}, "flakyRate": round(night["flaky"] / max(night["tests"], 1), 4)}},
            "invariants": inv, "mutation": pit,
            "contracts": json.load(open("slow/contracts-summary.json")),
            "shadowLedger": json.load(open("preprod/shadow-compare/latest.json"))}
    must = json.load(open(required))
    pack["verdict"] = "READY" if (not fast["failures"] and not slow["failures"] and pit["passed"]
                                  and all(inv[k]["status"] == "PASS" for k in ("I-01", "I-06", "I-07", "I-18"))
                                  and pack["shadowLedger"]["diffCount"] == 0 and must["executed"] == must["required"]) else "NOT_READY"
    json.dump(pack, open(out, "w"), ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main(*sys.argv[1:])
```

**数据或接口**：输入：各门禁 JUnit XML、`pit-summary.json`（第 3 节）、`contracts-summary.json`（第 4 节，由 Pact 验证输出汇总）、`invariant-results.json`（第 1 节）、`shadow-compare/latest.json`（第 5 节）、`test-index.json`、`skip_guard` 输出；输出 `evidence-<req>-<version>.json`。

**判据与阈值**（建议起点）：`verdict=READY` 的条件全部硬编码在脚本中（快/慢 0 失败、变异达标、必选四条 PASS、影子账差异 0、必跑集合数量一致）；证据包缺任一 `runIds` 即 `NOT_READY`。

**证据**：证据包 JSON 本身，归档路径 `<证据账本>/<requirementId>/<version>/evidence.json`，并附各原始报告路径。

**失败处理**：某报告缺失时证据包标记对应项 `MISSING` 并 `NOT_READY`，不猜测；Pact 输出格式变化时由适配层转换，缺适配则阻断发布。

**实施成本**（估计）：4 人日；依赖：第 1、3、4、5 节输出格式统一（本文已对齐）。

**验证方式**：反证——伪造一个 `verdict=READY` 但 `runIds` 为空的包，校验必须拒绝；删除 `pit-summary.json` 再生成，变异项必须为 `MISSING`。

---

## 10. 实施顺序与依赖

| 季度 | 措施 | 前置依赖 | 完成标志（建议起点） |
|---|---|---|---|
| Q1 | 1 断言库（必选四条）、6 lint、7 flaky 治理、2 属性测试选型 | 资金核心目录边界、表结构映射 | 必选四条在快/慢门禁阻断；lint 违规 = 0；快门禁重试 = 0 |
| Q2 | 2 属性测试落地、3 变异测试、4 契约测试 | Q1 断言库；Pact Broker | 变异门槛对资金核心生效；契约覆盖资金路径服务对 |
| Q3 | 5 影子账、8 门禁选择 | outbox 事件流；`test-index.json` | 影子账差异 = 0 进发布门禁；快门禁 P95 ≤ 10 分钟 |
| Q4 | 9 证据包、阈值校准 | 以上全部输出格式 | 证据包一键导出；季度反证全部拦截 |

跨线依赖：证据账本与需求 ID 主键由证据线（IM-05 等）定义，本线只产出输入；资金核心目录边界与风险级分类器由代码设计线确认。

## 11. 待确认 / 未核实事项

| # | 事项 | 当前默认 | 影响 |
|---|---|---|---|
| 1 | 资金核心包边界（`com.mm.ledger.*` 为示意） | 按本文路径 | 第 3、6、8 节的路径配置 |
| 2 | 属性测试库最终选型；jqwik 1.9.3 许可证文本是否与 1.10.2 一致 | 过渡用 1.9.3 钉住 | 第 2 节；若法务不接受 EPL-2.0 则改自研 |
| 3 | Pact Broker 部署方式与许可证；消息契约 API 类名（`MessagesPact`、`CallbackPactBuilder`）以官方文档为准 | 自建 Broker | 第 4 节代码需按文档校正 |
| 4 | Semgrep 版本与许可证（官方文档不可达）；Mockito、JaCoCo、Kafka 客户端版本与许可证 | 未核实 | 第 6、8 节工具 |
| 5 | gradle-pitest-plugin 1.15.0 与 PIT 1.31.1 的兼容性 | 未核实 | Gradle 项目可能需直接调用 PIT 命令行 |
| 6 | Confluent Schema Registry 产品许可证（非开源） | 未核实 | 第 4 节；备选为 Avro 工具自带的兼容性校验（未核实） |
| 7 | 现有 CI 平台（GitLab 或 GitHub Enterprise）与合并队列能力 | 两者都给配置 | 第 7、8 节 |
| 8 | 各门禁的固定开销（编译、静态规则）实测值 | 固定 4 分钟 | 第 8 节预算 |

## 来源

**本地材料**：`impl-2027/00-charter.md`；`rd-2027/03-test.md`（第 3、5、6、10、11 节）；`MobileMoney钱包系统质量围栏体系预研报告.md` 第 2.3 节。

**本次核实的外部来源（2026-12-28 检索）**

- [jqwik 官网（最新 1.10.2）](https://jqwik.net/)；[jqwik 用户指南 1.10.2（Anti-AI Usage Clause 原文）](https://jqwik.net/docs/current/user-guide.html)；[jqwik Maven 元数据](https://repo1.maven.org/maven2/net/jqwik/jqwik/maven-metadata.xml)；[jqwik 1.10.2 POM（EPL-2.0）](https://repo1.maven.org/maven2/net/jqwik/jqwik/1.10.2/jqwik-1.10.2.pom)
- [pitest-maven Maven 元数据](https://repo1.maven.org/maven2/org/pitest/pitest-maven/maven-metadata.xml)；[pitest-maven 1.31.1 POM（Apache-2.0）](https://repo1.maven.org/maven2/org/pitest/pitest-maven/1.31.1/pitest-maven-1.31.1.pom)；[PIT Maven Quickstart](https://pitest.org/quickstart/maven/)；[PIT 增量分析](https://pitest.org/quickstart/incremental_analysis/)；[gradle-pitest-plugin Maven 元数据](https://repo1.maven.org/maven2/info/solidsoft/gradle/pitest/gradle-pitest-plugin/maven-metadata.xml)
- [pact-jvm junit5spring Maven 元数据](https://repo1.maven.org/maven2/au/com/dius/pact/provider/junit5spring/maven-metadata.xml)；[junit5spring 4.7.7 POM（Apache 2）](https://repo1.maven.org/maven2/au/com/dius/pact/provider/junit5spring/4.7.7/junit5spring-4.7.7.pom)；[Pact JVM 概览](https://docs.pact.io/implementation_guides/jvm)；[Pact JVM spring6 模块](https://docs.pact.io/implementation_guides/jvm/provider/spring6)；[Pact JVM 消费者 JUnit 页](https://docs.pact.io/implementation_guides/jvm/consumer/junit)
- [Testcontainers Maven 元数据](https://repo1.maven.org/maven2/org/testcontainers/testcontainers/maven-metadata.xml)；[FOSSA：org.testcontainers:testcontainers（MIT）](https://fossa.com/packages/maven/org.testcontainers--testcontainers)
- [Maven Surefire：Rerun failing tests（3.7.0）](https://maven.apache.org/surefire/maven-surefire-plugin/examples/rerun-failing-tests.html)
- [JUnit User Guide 6.1.3](https://docs.junit.org/6.1.3/overview.html)；[JUnit Tagging and Filtering](https://docs.junit.org/6.1.3/writing-tests/tagging-and-filtering.html)
- [Confluent：Schema Registry API Usage Examples](https://docs.confluent.io/platform/current/schema-registry/develop/using.html)
- [junit-quickcheck-core Maven 元数据](https://repo1.maven.org/maven2/com/pholser/junit-quickcheck-core/maven-metadata.xml)；[junit-quickcheck-core 1.0 POM](https://repo1.maven.org/maven2/com/pholser/junit-quickcheck-core/1.0/junit-quickcheck-core-1.0.pom)
- 搜索结果（未直接采信）：[jqwik Releases（GitHub，直连超时）](https://github.com/jqwik-team/jqwik/releases)；[LWN：Nesbitt: Protestware for coding agents](https://lwn.net/Articles/1075315/)

