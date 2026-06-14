# 全球AI Token智能调度平台开发框架设计

版本：V0.1  
依据：《全球AI Token智能调度平台系统开发 PRD》  
日期：2026-06-01

## 1. 设计目标

本开发框架面向“海南境内合规枢纽 + 新加坡海外服务节点 + 东数西算算力底座”的双区域跨境 AI Token 调度平台，目标是支撑研发团队进行架构设计、模块拆分、接口规划、部署组网和后续迭代。

核心目标：

- 建立可扩展的双区域服务架构，区分境内数据域、境外数据域和跨境传输域。
- 建立统一 AI Token 调用网关，兼容国产模型、海外模型和不同算力池。
- 建立合规优先的调度框架，所有跨境请求先过合规、风控和专线检查。
- 建立标准化计量、账单、结算和审计能力，确保业务可运营、可追溯。
- 建立研发、测试、部署、监控、安全的一体化工程体系。

## 2. 总体开发框架

平台建议采用“前后端分离 + 领域微服务 + 双区域部署 + 统一模型适配层”的开发框架。

| 层级 | 职责 | 建议技术 |
| --- | --- | --- |
| 客户接入层 | 企业门户、开发者控制台、开放 API、运营后台 | Vue 3、TypeScript、Vite、Element Plus、ECharts |
| 网关层 | API 鉴权、限流、路由、签名、流式响应、灰度发布 | APISIX/Kong/Nginx、OAuth2/JWT、OpenAPI |
| 业务服务层 | 租户、KYC、合规、风控、模型、调度、计量、账单、结算 | Spring Boot 3/Spring Cloud 或 FastAPI 微服务 |
| AI 适配层 | 国产模型、海外模型、Tokenizer、Prompt 安全、结果脱敏 | Python FastAPI、异步任务、模型 SDK Adapter |
| 数据服务层 | 交易数据、配置数据、日志数据、文件材料、审计存证 | SQL Server/PostgreSQL、Redis、Kafka、MinIO、Elasticsearch/ClickHouse |
| 集成服务层 | 银行 FT 账户、支付账户、KYC/AML、可信存证、短信/邮件 | REST/gRPC、Webhook、SFTP、消息队列 |
| 运维安全层 | CI/CD、容器编排、监控告警、日志追踪、密钥管理 | Docker、Kubernetes、Prometheus、Grafana、Loki/ELK、Vault/KMS |

## 3. 服务边界设计

### 3.1 核心服务

| 服务 | 主要职责 | 部署区域 |
| --- | --- | --- |
| API Gateway | 统一入口、鉴权、签名校验、限流、路由、Trace ID 生成 | 海南、新加坡 |
| Tenant Service | 租户、用户、角色、权限、API Key、额度 | 海南、新加坡 |
| KYC Service | 境内认证、海外 KYC、资料审核、客户风险等级 | 海南、新加坡 |
| Model Service | 模型注册、模型版本、端点管理、模型标签、上下架 | 海南、新加坡 |
| Dispatch Service | 场景识别、调度策略、模型选择、算力节点选择 | 海南、新加坡 |
| Compliance Service | 数据分级、出境终审、入境二次校验、审核工单 | 海南为主，新加坡协同 |
| Risk Service | 交易风控、AML 规则、黑白名单、风险事件处置 | 海南、新加坡 |
| Token Metering Service | Token 估算、实际用量采集、用量明细、幂等校验 | 海南、新加坡 |
| Billing Service | 价格表、账单、套餐、调整单、账期 | 海南为主，新加坡协同 |
| Settlement Service | FT 账户、新加坡账户、清算批次、汇率、银行流水 | 海南为主，新加坡协同 |
| Audit Evidence Service | 审计日志、链上/可信存证、监管报表 | 海南、新加坡 |
| Ops Console Service | 运营后台聚合、报表、配置、告警看板 | 海南为主 |

### 3.2 AI 适配服务

AI 适配层建议独立于核心交易服务，采用 Adapter 模式屏蔽不同模型供应商差异。

| 组件 | 职责 |
| --- | --- |
| Domestic Model Adapter | 对接国产模型，统一输入输出、流式返回、错误码和 Token 统计 |
| Overseas Model Adapter | 对接海外模型，执行属地调用、结果预审和异常转换 |
| Tokenizer Adapter | 统一不同模型的 Token 计量口径，支持调用前估算和调用后复核 |
| Prompt Safety Adapter | 输入内容安全检测、敏感词识别、Prompt 注入检测 |
| Result Sanitizer | 输出脱敏、摘要化、敏感信息过滤和可回流结果生成 |
| Compute Adapter | 对接东数西算、海南本地算力和新加坡本地算力资源池 |

## 4. 模块协作链路

### 4.1 调用链路

1. 客户通过 API Gateway 发起模型调用。
2. Gateway 完成鉴权、签名、限流、Trace ID 生成。
3. Tenant Service 校验租户状态、业务权限、额度和 API Key 策略。
4. Dispatch Service 根据客户区域、模型区域、数据等级和业务目标识别场景。
5. Compliance Service 和 Risk Service 执行合规、风控和专线可用性检查。
6. Dispatch Service 选择模型端点和算力节点。
7. AI Adapter 执行模型调用、Token 统计、内容安全和结果脱敏。
8. Token Metering Service 写入用量明细。
9. Billing Service 异步生成账单或更新账期用量。
10. Audit Evidence Service 记录关键审计事件和存证摘要。

### 4.2 结算链路

1. Billing Service 根据用量明细、价目表和汇率生成账单。
2. 财务人员确认账单后生成 Settlement Order。
3. 出海业务走“新加坡收款账户 -> 跨境划转 -> 海南 FT 账户结汇”。
4. 入境业务走“国内客户人民币付款 -> 海南 FT 账户购汇 -> 新加坡分账账户”。
5. 结算状态、银行流水、手续费和汇率写入 Settlement Service。
6. Audit Evidence Service 保存账单、结算和流水的审计证据。

## 5. 技术选型建议

| 类型 | 推荐方案 | 说明 |
| --- | --- | --- |
| 前端 | Vue 3 + TypeScript + Element Plus | 适合企业管理后台、表格、表单、权限控制和看板 |
| 后端主框架 | Spring Boot 3/Spring Cloud 或 FastAPI | 若偏企业交易与结算，用 Spring；若团队 Python 为主，可用 FastAPI |
| 模型适配 | Python FastAPI + SDK Adapter | 便于接入不同 LLM SDK、Tokenizer 和内容安全组件 |
| API 网关 | Apache APISIX 或 Kong | 支持限流、鉴权、插件、灰度、观测 |
| 数据库 | SQL Server/PostgreSQL | 核心业务交易库，考虑现有 MSSQL 环境可优先 SQL Server |
| 缓存 | Redis Cluster | 额度、限流、会话、短期状态 |
| 消息队列 | Kafka/RabbitMQ | 用量、账单、审计、告警、异步补偿 |
| 搜索与日志 | Elasticsearch/OpenSearch 或 ClickHouse | 调用日志、审计查询、运营分析 |
| 对象存储 | MinIO/S3 | KYC 材料、合同、账单附件、审计文件 |
| 容器编排 | Kubernetes | 海南和新加坡分别部署集群 |
| 监控 | Prometheus + Grafana | 服务指标、专线指标、模型指标 |
| 链路追踪 | OpenTelemetry + Jaeger/Tempo | 跨服务 Trace ID 和性能定位 |
| 密钥管理 | Vault/KMS | API Key、银行账户、证照材料、加密密钥 |

## 6. 数据域与安全边界

| 数据域 | 数据类型 | 存储位置 | 传输规则 |
| --- | --- | --- | --- |
| 境内数据域 | 国内客户资料、国产模型配置、境内调用、FT 结算台账 | 海南/境内机房 | 默认不出境，出境需海南合规终审 |
| 境外数据域 | 海外客户资料、海外 KYC、海外模型调用、新加坡收款账户 | 新加坡机房 | 默认不入境，入境需属地预审与海南二次校验 |
| 跨境传输域 | 脱敏请求、Token 化结果、审核摘要、结算指令 | 加密专线 | 只允许走专线，专线异常时 fail-close |
| 审计存证域 | 哈希、摘要、时间戳、操作日志、证据索引 | 双区域分级保存 | 可同步摘要，不同步敏感原文 |

安全基线：

- 跨境请求不得走公网。
- 敏感字段加密存储，密钥由 KMS/Vault 管理。
- 高权限后台强制 MFA。
- 所有管理操作、合规审核、结算动作必须写入审计日志。
- 合规策略优先级高于成本、延迟和调度策略。

## 7. 开发工程规范

### 7.1 代码仓库建议

```text
ai-token-platform/
  frontend-admin/          # 运营后台、合规后台、财务后台
  frontend-console/        # 企业客户和开发者控制台
  gateway-config/          # API 网关路由、插件、限流策略
  services/
    tenant-service/
    kyc-service/
    model-service/
    dispatch-service/
    compliance-service/
    risk-service/
    metering-service/
    billing-service/
    settlement-service/
    audit-evidence-service/
  ai-adapters/
    domestic-model-adapter/
    overseas-model-adapter/
    tokenizer-adapter/
    safety-adapter/
  infra/
    k8s/
    helm/
    observability/
    database/
  docs/
    prd/
    architecture/
    api/
```

### 7.2 接口规范

- 外部 API 使用 REST + OpenAPI 3.0 描述。
- 模型流式输出支持 SSE，后续可扩展 WebSocket。
- 内部服务同步调用使用 REST/gRPC，异步事件使用 Kafka/RabbitMQ。
- 所有请求必须携带 Trace ID、Tenant ID、Region、Scenario。
- 所有写接口必须支持幂等键，避免账单、结算、用量重复写入。
- 错误码按网关、鉴权、合规、风控、调度、模型、计量、结算分类。

### 7.3 环境规划

| 环境 | 用途 | 特点 |
| --- | --- | --- |
| Dev | 日常开发和联调 | 可使用模拟专线、模拟银行和模型 Mock |
| Test | 测试验证 | 接入测试数据库、测试 KYC/AML、测试模型端点 |
| Staging | 准生产演练 | 与生产拓扑一致，使用脱敏数据 |
| Prod-CN | 海南生产环境 | 承载境内客户、合规终审、FT 结算 |
| Prod-SG | 新加坡生产环境 | 承载海外客户、属地风控、海外模型调用 |

## 8. 系统结构图

```mermaid
flowchart TB
    subgraph Client["用户与运营入口"]
        CNUser["国内企业客户 / 开发者"]
        SGUser["海外企业客户 / 开发者"]
        Admin["运营 / 合规 / 风控 / 财务后台"]
    end

    subgraph Access["接入层"]
        CNGateway["海南 API Gateway<br/>鉴权 / 限流 / 签名 / Trace"]
        SGGateway["新加坡 API Gateway<br/>鉴权 / 限流 / 签名 / Trace"]
        AdminWeb["管理后台 Web"]
    end

    subgraph Core["核心业务服务层"]
        Tenant["租户与权限服务"]
        KYC["KYC / 客户认证服务"]
        Model["模型管理服务"]
        Dispatch["Token 智能调度服务"]
        Compliance["合规审核服务"]
        Risk["风控与 AML 服务"]
        Metering["Token 计量服务"]
        Billing["账单计费服务"]
        Settlement["跨境结算服务"]
        Audit["审计与存证服务"]
    end

    subgraph AI["AI 模型与算力适配层"]
        Tokenizer["Tokenizer 适配器"]
        Safety["内容安全 / Prompt 安全"]
        DomesticAdapter["国产模型适配器"]
        OverseasAdapter["海外模型适配器"]
        ComputeAdapter["算力资源适配器"]
    end

    subgraph Data["数据与中间件层"]
        DB["业务数据库<br/>SQL Server / PostgreSQL"]
        Redis["Redis 缓存 / 限流 / 额度"]
        MQ["Kafka / RabbitMQ<br/>异步事件"]
        Search["ES / ClickHouse<br/>日志与分析"]
        ObjectStore["MinIO / S3<br/>材料与附件"]
        KMS["KMS / Vault<br/>密钥管理"]
    end

    subgraph External["外部集成"]
        FTBank["海南 FT 账户 / 银行接口"]
        PaySG["新加坡收款 / 分账账户"]
        KycAml["第三方 KYC / AML"]
        Evidence["可信存证 / 联盟链"]
        ModelProvider["模型供应商 / 算力池"]
    end

    CNUser --> CNGateway
    SGUser --> SGGateway
    Admin --> AdminWeb
    AdminWeb --> CNGateway
    AdminWeb --> SGGateway

    CNGateway --> Tenant
    SGGateway --> Tenant
    Tenant --> KYC
    CNGateway --> Dispatch
    SGGateway --> Dispatch
    Dispatch --> Compliance
    Dispatch --> Risk
    Dispatch --> Model
    Dispatch --> Tokenizer
    Dispatch --> Safety
    Dispatch --> DomesticAdapter
    Dispatch --> OverseasAdapter
    Dispatch --> ComputeAdapter

    DomesticAdapter --> ModelProvider
    OverseasAdapter --> ModelProvider
    ComputeAdapter --> ModelProvider

    Dispatch --> Metering
    Metering --> Billing
    Billing --> Settlement
    Compliance --> Audit
    Risk --> Audit
    Settlement --> Audit

    Tenant --> DB
    KYC --> DB
    Model --> DB
    Dispatch --> Redis
    Metering --> MQ
    Billing --> MQ
    Audit --> Search
    KYC --> ObjectStore
    Settlement --> KMS

    Settlement --> FTBank
    Settlement --> PaySG
    KYC --> KycAml
    Risk --> KycAml
    Audit --> Evidence
```

## 9. 系统组网图

```mermaid
flowchart LR
    subgraph InternetCN["境内访问区"]
        CNClient["国内客户 / 开发者"]
        CNAdmin["国内运营人员"]
    end

    subgraph WestCompute["西部算力网络"]
        WestPool["东数西算算力池<br/>训练 / 推理 / 批处理"]
    end

    subgraph Hainan["海南生产区 Prod-CN"]
        CNWAF["WAF / DDoS / CDN"]
        CNLb["负载均衡 SLB"]
        CNDMZ["DMZ 接入子网<br/>API Gateway / Bastion"]
        CNK8S["业务 K8s 集群<br/>调度 / 合规 / 计量 / 账单"]
        CNData["数据子网<br/>DB / Redis / MQ / ObjectStore"]
        CNObs["运维监控子网<br/>Prometheus / Logs / Trace"]
        CNFirewall["跨境防火墙<br/>DLP / 合规网关"]
        FT["银行专线<br/>海南 FT 账户"]
    end

    subgraph CrossBorder["跨境传输域"]
        PrivateLine["海南 ↔ 新加坡<br/>专属国际加密专线<br/>IPSec / 国密 / 专线 SLA"]
    end

    subgraph Singapore["新加坡生产区 Prod-SG"]
        SGFirewall["跨境防火墙<br/>DLP / 属地风控网关"]
        SGWAF["WAF / DDoS / CDN"]
        SGLb["负载均衡 SLB"]
        SGDMZ["DMZ 接入子网<br/>API Gateway / Bastion"]
        SGK8S["业务 K8s 集群<br/>海外接入 / 风控 / 模型适配"]
        SGData["数据子网<br/>DB / Redis / MQ / ObjectStore"]
        SGObs["运维监控子网<br/>Prometheus / Logs / Trace"]
        PayAccount["银行 / 支付专线<br/>新加坡收款与分账账户"]
    end

    subgraph InternetSG["境外访问区"]
        SGClient["海外客户 / 开发者"]
        ThirdParty["KYC / AML / 模型供应商"]
    end

    CNClient --> CNWAF --> CNLb --> CNDMZ --> CNK8S
    CNAdmin --> CNWAF
    CNK8S <--> CNData
    CNK8S --> CNObs
    CNK8S <--> WestPool
    CNK8S <--> FT

    CNK8S --> CNFirewall
    CNFirewall <--> PrivateLine
    PrivateLine <--> SGFirewall
    SGFirewall --> SGK8S

    SGClient --> SGWAF --> SGLb --> SGDMZ --> SGK8S
    SGK8S <--> SGData
    SGK8S --> SGObs
    SGK8S <--> PayAccount
    SGK8S <--> ThirdParty

    CNFirewall -. "专线异常：跨境请求 fail-close，不切公网" .- SGFirewall
```

## 10. 研发迭代建议

| 迭代 | 建设重点 | 交付内容 |
| --- | --- | --- |
| V0.1 架构验证 | 跑通最小调用链路 | Gateway、租户、模型管理、调度、计量、调用日志 |
| V0.2 合规链路 | 跑通出海审核 | 数据分级、合规规则、审核工单、专线状态阻断 |
| V0.3 计费账单 | 跑通商业闭环 | Token 价格表、账单、套餐、用量对账 |
| V0.4 跨境结算 | 跑通资金台账 | FT 账户台账、新加坡收款账户、结算批次、汇率 |
| V0.5 风控审计 | 强化监管追溯 | AML 规则、风险事件、审计日志、可信存证 |
| V1.0 商用发布 | 双区域生产上线 | 海南 Prod-CN、新加坡 Prod-SG、监控告警、SLA |

## 11. 关键落地建议

- 先把 Token 调用链路和计量链路做稳定，再接复杂结算。
- 跨境链路要在代码层做硬约束：无专线状态、无合规通过、无 Trace ID 时直接阻断。
- 模型适配层独立部署，避免模型 SDK 变化影响账单、结算和合规核心服务。
- 审计日志、用量明细、账单和结算单必须使用幂等设计。
- 境内和境外数据库不直接互通，只同步必要摘要、状态和合规允许的数据。
- 管理后台权限要从第一版开始做细，合规、财务、风控、运营不能混用超级权限。

