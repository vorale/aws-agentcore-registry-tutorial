# A2A 协议 + AWS AgentCore Registry 完整教程

> 从协议原理到产品实操，再到端到端 Demo 演示的一站式指南

---

## 目录

1. [背景知识：A2A 协议是什么](#一背景知识a2a-协议是什么)
2. [核心概念：Agent Card 与 Agent Discovery](#二核心概念agent-card-与-agent-discovery)
3. [产品介绍：AWS AgentCore Registry](#三产品介绍aws-agentcore-registry)
4. [控制台操作指南](#四控制台操作指南)
5. [端到端 Demo 演示与解读](#五端到端-demo-演示与解读)
6. [企业使用价值](#六企业使用价值)
7. [常见问题](#七常见问题)

---

## 一、背景知识：A2A 协议是什么

### 1.1 协议定位

Agent2Agent（A2A）是由 Google 发起、现已捐赠给 Linux Foundation 的开放协议，专门解决一个核心问题：**不同框架、不同厂商构建的 AI Agent 之间如何通信和协作**。

A2A 于 2025 年 4 月在 Google Cloud Next '25 发布，目前已有超过 150 家组织支持，包括 AWS、Microsoft、Salesforce、SAP 等。

### 1.2 A2A 与 MCP 的关系

| 协议 | 解决的问题 | 通信方向 | 类比 |
|------|-----------|---------|------|
| **MCP** (Model Context Protocol) | Agent 与工具/API 的连接 | Agent → Tool | USB 接口 |
| **A2A** (Agent2Agent Protocol) | Agent 与 Agent 的通信 | Agent ↔ Agent | HTTP 协议 |

两者互补：一个 Agent 用 MCP 连接自己的工具，用 A2A 与其他 Agent 协作。

### 1.3 A2A 不只是 Agent-to-Agent

虽然名字叫 "Agent2Agent"，但协议设计明确支持人的参与：

- **官方架构**：`User ↔ Client Agent ↔ A2A ↔ Remote Agent`
- **设计原则**："Natively support long-running tasks and human-in-the-loop interactions"
- **授权机制**：`TASK_STATE_AUTH_REQUIRED` 状态让 Agent 暂停等待人类审批

人不直接"说" A2A 协议（就像人不直接说 HTTP），而是通过客户端应用或 Client Agent 来使用它。

### 1.4 核心技术栈

- 传输层：HTTP / gRPC
- 消息格式：JSON-RPC 2.0
- 实时通信：Server-Sent Events (SSE)
- 异步通知：Push Notifications (Webhook)

---

## 二、核心概念：Agent Card 与 Agent Discovery

### 2.1 Agent Card — Agent 的"数字名片"

Agent Card 是一个 JSON 文档，描述了一个 Agent 的全部元信息：

```json
{
    "name": "Travel Planning Agent",
    "description": "旅行规划 Agent，提供航班搜索、酒店搜索和行程规划服务",
    "url": "https://bedrock-agentcore.us-west-2.amazonaws.com/runtimes/.../invocations/",
    "version": "1.0.0",
    "protocolVersion": "0.3",
    "capabilities": {
        "streaming": true,
        "pushNotifications": false
    },
    "defaultInputModes": ["text/plain"],
    "defaultOutputModes": ["text/plain"],
    "skills": [
        {
            "id": "flight-search",
            "name": "Flight Search",
            "description": "Search available flights between cities",
            "tags": ["travel", "flight", "booking"]
        },
        {
            "id": "hotel-search",
            "name": "Hotel Search",
            "description": "Search available hotels in a city",
            "tags": ["travel", "hotel", "accommodation"]
        }
    ]
}
```

关键字段说明：

| 字段 | 作用 |
|------|------|
| `name` / `description` | 身份标识，供人和 Agent 理解用途 |
| `url` | 服务端点，客户端通过此 URL 发送 A2A 请求 |
| `capabilities` | 能力声明（是否支持流式、推送通知等） |
| `skills` | 技能列表，每个技能有 id、描述和标签，用于精确匹配 |
| `securitySchemes` | 认证方式（OAuth2、API Key、mTLS 等） |

### 2.2 三种 Agent Discovery 策略

A2A 协议定义了三种发现 Agent Card 的方式：

#### 策略一：Well-Known URI

Agent 在 `https://{domain}/.well-known/agent-card.json` 托管 Agent Card。

- 适用场景：公开 Agent、域内发现
- 优点：简单、标准化、支持自动发现
- 遵循 RFC 8615

#### 策略二：Curated Registries（目录式发现）

通过中心化注册中心管理 Agent Card，客户端按条件查询。

- 适用场景：企业环境、Agent 市场
- 优点：集中治理、按能力搜索、访问控制
- **AWS AgentCore Registry 就是这种策略的企业级实现**

#### 策略三：Direct Configuration

硬编码、配置文件、环境变量。

- 适用场景：紧耦合系统、开发测试
- 缺点：不灵活，变更需要重新配置

---

## 三、产品介绍：AWS AgentCore Registry

### 3.1 是什么

AWS Agent Registry 是 Amazon Bedrock AgentCore 中的一个组件，于 2026 年 4 月进入 Preview。它是一个私有的、受治理的目录和发现层，用于在企业内部注册、发现和复用 Agent、工具、MCP Server 和 Agent 技能。

### 3.2 核心能力

| 能力 | 说明 |
|------|------|
| **多协议支持** | 原生支持 MCP 和 A2A 协议的 descriptor 类型，也支持自定义 schema |
| **结构化记录** | 每条记录包含发布者、协议、服务描述、调用方式等元数据 |
| **审批工作流** | Draft → Pending Approval → Approved → Discoverable |
| **混合搜索** | 关键词 + 语义匹配（搜 "payment processing" 能找到 "billing" 相关的 Agent） |
| **跨平台索引** | 不限于 AWS，也可注册其他云或本地的 Agent |
| **多种访问方式** | Console、API/SDK、MCP Server 接口（Kiro、Claude Code 可直接查询） |

### 3.3 Record 类型

| 类型 | 说明 |
|------|------|
| **MCP** | MCP Server 定义，处理上下文管理和结构化消息 |
| **Agent (A2A)** | A2A Agent Card，支持分布式工作流和 Agent 间交互 |
| **Agent Skills** | Agent 技能描述，附带 markdown 文档 |
| **Custom** | 自定义协议实现 |

### 3.4 架构位置

```
┌─────────────────────────────────────────────────────┐
│                  AWS AgentCore                       │
│                                                     │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │   Registry   │  │   Runtime    │  │ Observability│ │
│  │  (发现层)    │  │  (运行层)    │  │  (监控层)   │ │
│  │             │  │              │  │            │ │
│  │ • 注册      │  │ • 部署 Agent │  │ • 日志     │ │
│  │ • 搜索      │  │ • A2A/MCP/HTTP│ │ • 追踪     │ │
│  │ • 治理      │  │ • 自动扩缩   │  │ • 指标     │ │
│  └─────────────┘  └──────────────┘  └────────────┘ │
└─────────────────────────────────────────────────────┘
```

---

## 四、控制台操作指南

以下基于 AWS Console 实际截图，演示如何通过控制台创建 Registry 和注册 Record。

### 步骤 1：创建 Registry

进入 Amazon Bedrock AgentCore 控制台 → 左侧导航栏 **Registry (Preview)** → 创建。

填写信息：
- **Name**：如 `registry_o11cg`（字母/数字开头，最长 64 字符）
- **Description**：可选
- **Search API Authorization**：IAM permissions（默认）或 JSON Web Tokens (JWT)

![步骤1 - 创建 Registry](images/console-create-registry.png)

### 步骤 2：查看 Registry 详情

创建完成后可以看到 Registry 的状态、ARN、审批配置等信息。页面提供 **Manage records** 和 **Search records** 两个 Tab。

![步骤2 - Registry 详情页](images/console-registry-detail.png)

### 步骤 3：创建 MCP Record

点击 **Create record** → 选择 **MCP** 类型 → 填写 MCP Server Definition（JSON 格式）。右侧展示官方 schema 作为参考。

![步骤3 - 创建 MCP Record](images/console-create-mcp-record.png)

### 步骤 4：创建 A2A Agent Record

选择 **Agent** 类型 → 填写 A2A Agent Card（JSON 格式）。右侧展示 A2A 官方 Agent Card schema。

![步骤4 - 创建 A2A Agent Record](images/console-create-a2a-record.png)

---

## 五、端到端 Demo 演示与解读

这是本教程的核心部分。我们构建了一个**真实运行**的 A2A Agent，部署到 AgentCore Runtime，注册到 Registry，然后通过搜索发现并调用它，形成完整闭环。

### 5.1 整体架构

```
                    ┌──────────────────┐
                    │  AWS AgentCore   │
                    │    Registry      │
                    │                  │
                    │  ③ 注册 Agent Card│
                    │  ④ 搜索发现      │
                    └────────┬─────────┘
                             │
    ┌────────────┐    ②⑤ A2A 调用    ┌──────────────────┐
    │  客户端     │◄──────────────────►│  AgentCore       │
    │ (Python    │   JSON-RPC 2.0    │  Runtime         │
    │  脚本)     │                    │                  │
    └────────────┘                    │  Travel Agent    │
                                      │  ├─ 航班搜索     │
         ① 验证 Agent 可用            │  ├─ 酒店搜索     │
         ② 注册到 Registry            │  └─ 行程规划     │
         ③ 搜索发现                    │                  │
         ④ 获取 Agent Card            │  Claude Haiku    │
         ⑤ 调用 Agent                 └──────────────────┘
```

### 5.2 前置准备：部署真实 A2A Agent

我们使用 Strands Agents 框架编写了一个旅行规划 Agent（`e2e-demo/agent/main.py`），包含三个工具：

```python
@tool
def search_flights(origin: str, destination: str, date: str) -> str:
    """Search available flights between two cities on a given date."""
    # 模拟航班数据
    ...

@tool
def search_hotels(city: str, checkin: str, checkout: str) -> str:
    """Search available hotels in a city for given dates."""
    # 模拟酒店数据
    ...

@tool
def plan_itinerary(origin: str, destination: str, start_date: str, end_date: str) -> str:
    """Create a travel itinerary combining flights and hotels."""
    ...

agent = Agent(
    model="anthropic.claude-3-haiku-20240307-v1:0",
    system_prompt="You are a travel planning assistant...",
    tools=[search_flights, search_hotels, plan_itinerary],
)

if __name__ == "__main__":
    serve_a2a(StrandsA2AExecutor(agent))
```

通过 AgentCore CLI 部署到云端：

```bash
# 配置 Agent（A2A 协议，端口 9000）
agentcore configure \
  --name travel_agent \
  --entrypoint e2e-demo/agent/main.py \
  --protocol A2A \
  --region us-west-2 \
  --non-interactive

# 部署到 AgentCore Runtime（CodeBuild 构建 ARM64 容器）
agentcore launch
```

部署完成后获得 Agent ARN：
```
arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123
```

### 5.3 Demo Step 1：验证 Agent 已部署且可用

首先确认 Agent 真实运行，通过 A2A 协议（JSON-RPC 2.0）发送航班搜索请求。

**发送的 A2A 请求：**

```json
{
    "jsonrpc": "2.0",
    "id": "req-001",
    "method": "message/send",
    "params": {
        "message": {
            "role": "user",
            "parts": [{"kind": "text", "text": "Search flights from Beijing to Tokyo on 2026-05-01"}],
            "messageId": "a07dca54-..."
        }
    }
}
```

**运行日志：**

```
============================================================
  Step 1: 验证已部署的 A2A Agent
============================================================

Agent ARN: arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123
发送测试请求: 'Search flights from Beijing to Tokyo on 2026-05-01'

✅ Agent 响应:
The search results show two available flight options from Beijing to Tokyo on
the requested date of 2026-05-01. The first is an Air China flight (CA540)
departing at 08:30 and arriving at 12:45, with a price of $580 in economy class.
The second is a China Eastern flight (MU817) departing at 14:00 and arriving at
18:15, with a price of $520 in economy class.
```

**解读：** Agent 收到自然语言请求后，自动调用了 `search_flights` 工具（origin="Beijing", destination="Tokyo", date="2026-05-01"），获取模拟航班数据，然后由 Claude Haiku 生成了结构化的自然语言回复。整个过程通过 A2A 协议的 `message/send` 方法完成。

### 5.4 Demo Step 2：将 Agent 注册到 Registry

验证 Agent 可用后，构建 Agent Card 并注册到 Registry。关键点是 **Agent Card 中的 `url` 指向真实的 AgentCore Runtime endpoint**，而不是虚假地址。

**核心代码：**

```python
agent_card = {
    "name": "Travel Planning Agent",
    "description": "旅行规划 Agent - 提供航班搜索、酒店搜索和行程规划服务",
    "url": "https://bedrock-agentcore.us-west-2.amazonaws.com/runtimes/.../invocations/",
    "version": "1.0.0",
    "protocolVersion": "0.3",
    "capabilities": {"streaming": True, "pushNotifications": False},
    "skills": [
        {"id": "flight-search", "name": "Flight Search", "tags": ["travel", "flight"]},
        {"id": "hotel-search", "name": "Hotel Search", "tags": ["travel", "hotel"]},
        {"id": "itinerary-planner", "name": "Itinerary Planner", "tags": ["travel", "planning"]},
    ],
}

# 注册到 Registry
control.create_registry_record(
    registryId=REGISTRY_ID,
    name="travel-planning-agent-live",
    descriptorType="A2A",
    descriptors={"a2a": {"agentCard": {"inlineContent": json.dumps(agent_card)}}},
)

# 审批流程
control.submit_registry_record_for_approval(...)
control.update_registry_record_status(..., status="APPROVED")
```

**运行日志：**

```
============================================================
  Step 2: 将 Agent 注册到 Registry（带真实 endpoint）
============================================================

Registry ID: REGISTRY_ID_EXAMPLE
Agent Card URL: https://bedrock-agentcore.us-west-2.amazonaws.com/runtimes/arn:aws:bedrock-
agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123/invocations/
Skills: Flight Search, Hotel Search, Itinerary Planner

Record 已创建: RECORD_ID_EXAMPLE
等待 Record 就绪...
Record 状态: DRAFT
审批通过 ✅
```

**解读：** Record 创建后初始状态为 `DRAFT`，经过 `submit_for_approval` → `update_status(APPROVED)` 两步审批后变为可发现状态。在生产环境中，这个审批流程可以由平台管理员执行，确保只有经过审核的 Agent 才对组织可见。

### 5.5 Demo Step 3：通过 Registry 搜索发现 Agent

注册并审批通过后，等待搜索索引生效（实测约 60-90 秒），然后用不同的查询词进行语义搜索。

**运行日志：**

```
============================================================
  Step 3: 通过 Registry 搜索发现 Agent
============================================================

等待搜索索引生效（90秒）...

搜索: "travel planning"
  ✅ 找到: [A2A] travel-planning-agent
  ✅ 找到: [A2A] travel-planning-agent-live

搜索: "flight search"
  ✅ 找到: [A2A] travel-planning-agent-live
  ✅ 找到: [A2A] travel-planning-agent

搜索: "hotel booking"
  ✅ 找到: [A2A] travel-planning-agent-live
  ✅ 找到: [A2A] travel-planning-agent
```

**解读：** Registry 的搜索是混合搜索（关键词 + 语义匹配）。注意搜索 "hotel booking" 也能找到我们的 Agent，尽管 Agent Card 中用的标签是 "accommodation" 而不是 "booking"。这就是语义搜索的价值 — 它理解概念的相似性，而不仅仅是字面匹配。

搜索结果中出现了两条记录：
- `travel-planning-agent`：之前 demo.py 创建的纯元数据记录（url 指向 example.com）
- `travel-planning-agent-live`：本次创建的真实记录（url 指向 AgentCore Runtime）

### 5.6 Demo Step 4：从 Registry 获取 Agent Card → 调用 Agent（端到端闭环）

这是整个 Demo 的高潮 — 从 Registry 中获取 Agent Card，解析其中的信息，然后调用 Agent。

**运行日志：**

```
============================================================
  Step 4: 从 Registry 获取 Agent Card → 调用 Agent（端到端闭环）
============================================================

从 Registry 获取到 Agent Card:
  Name: Travel Planning Agent
  URL: https://bedrock-agentcore.us-west-2.amazonaws.com/runtimes/arn:aws:bedrock-
       agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123/invocations/
  Skills: ['flight-search', 'hotel-search', 'itinerary-planner']

使用发现的 Agent 执行酒店搜索...
请求: 'Search hotels in Tokyo from 2026-05-01 to 2026-05-03'

✅ Agent 响应:
Based on the search, here are the top hotel options in Tokyo for your requested dates:

- Tokyo Grand Hotel (4.5/5 rating) at $150 per night, located in the city center
- Tokyo Business Inn (4.0/5 rating) at $95 per night, located near the train station

The Tokyo Grand Hotel is a higher-end option in a central location, while the Tokyo
Business Inn is a more budget-friendly choice closer to transportation. Let me know
if you need any other details or have a preference on which hotel to book!
```

**解读：** 完整闭环实现了：

1. 从 Registry 获取 Record → 解析出 Agent Card JSON
2. 从 Agent Card 中读取 `name`、`url`、`skills` 等信息
3. 根据 Agent Card 的信息，向 Agent 发送 A2A 请求
4. Agent 调用 `search_hotels` 工具，返回酒店搜索结果

在真实的多 Agent 系统中，一个 Client Agent 会：
- 先搜索 Registry 找到能处理 "hotel booking" 的 Agent
- 解析 Agent Card 确认其支持的输入/输出格式和认证方式
- 通过 Agent Card 中的 `url` 建立 A2A 连接
- 发送 JSON-RPC 请求并处理响应

### 5.7 Demo 完成总结

```
============================================================
  Demo 完成 ✅
============================================================

端到端流程验证成功！

完整流程回顾:
  1. ✅ A2A Agent 已部署到 AgentCore Runtime（真实运行）
  2. ✅ Agent 通过 A2A 协议可调用（JSON-RPC）
  3. ✅ Agent Card 注册到 Registry（带真实 endpoint）
  4. ✅ 通过 Registry 语义搜索发现 Agent
  5. ✅ 根据发现结果调用 Agent 获得响应

Agent ARN: arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123
Registry ID: REGISTRY_ID_EXAMPLE
Record ID: RECORD_ID_EXAMPLE
```

---

## 六、企业使用价值

### 6.1 解决 Agent Sprawl（Agent 蔓延）

当企业有数百上千个 Agent 时，没有注册中心就无法知道哪些 Agent 已存在、谁负责、是否合规。Registry 提供单一事实来源。Southwest Airlines 正在用 AWS Agent Registry 建立企业级 Agent 目录和治理体系。

### 6.2 避免重复建设

开发者先搜索 Registry，已有能力直接复用，没有的才新建并注册。Zuora 的 50 个 Agent 分布在销售、财务、产品和开发团队，通过 Registry 实现跨团队发现和复用。

### 6.3 治理与合规

- IAM 权限控制谁能发布/消费
- 审批工作流确保只有经过审核的 Agent 才对组织可见
- 版本管理追踪变更历史
- 自定义元数据记录团队归属、合规状态、部署环境

### 6.4 跨框架互操作

A2A 协议不绑定框架（LangGraph、CrewAI、Strands、Semantic Kernel 都行），Registry 让不同团队用不同技术栈构建的 Agent 能被统一发现和调用。

### 6.5 安全性

- 支持 Authenticated Extended Agent Card，敏感信息只对认证用户可见
- Registry 可按客户端身份返回不同级别的 Agent Card（Selective Disclosure）
- 支持 IAM 和 JWT 两种认证方式

---

## 七、常见问题

### Q: Registry 只是存元数据，还是真的能运行 Agent？

Registry 是纯粹的元数据目录，只存储描述信息。Agent 的实际运行由 AgentCore Runtime 负责。本教程的 Demo 同时使用了两者：Runtime 运行 Agent，Registry 注册和发现 Agent。

### Q: 搜索索引需要多久生效？

实测约 60-90 秒。Record 审批通过后，需要等待索引构建完成才能被搜索到。

### Q: 可以注册非 AWS 上运行的 Agent 吗？

可以。Registry 只存储元数据，Agent Card 中的 `url` 可以指向任何可达的 endpoint，包括其他云平台或本地部署的 Agent。

### Q: A2A 和 MCP 可以同时使用吗？

可以，而且推荐这样做。一个 Agent 可以用 MCP 连接自己的工具和数据源，同时通过 A2A 与其他 Agent 协作。Registry 同时支持注册 MCP Server 和 A2A Agent。

### Q: Demo 中的 Agent 用完后如何清理？

```bash
# 清理 AgentCore Runtime 资源
agentcore destroy

# 清理 Registry 记录（通过 API）
aws bedrock-agentcore-control delete-registry-record \
  --registry-id REGISTRY_ID_EXAMPLE \
  --record-id RECORD_ID_EXAMPLE

# 清理 Registry
aws bedrock-agentcore-control delete-registry \
  --registry-id REGISTRY_ID_EXAMPLE
```

---

## 附录：项目文件结构

```
agentcore-registry-test/
├── README.md                            ← 本教程（中文）
├── README_EN.md                         ← 本教程（英文）
├── agent-card.json                      ← Agent Card 示例
├── .gitignore
├── images/
│   ├── console-create-registry.png      ← 控制台截图：创建 Registry
│   ├── console-registry-detail.png      ← 控制台截图：Registry 详情
│   ├── console-create-mcp-record.png    ← 控制台截图：创建 MCP Record
│   └── console-create-a2a-record.png    ← 控制台截图：创建 A2A Record
├── e2e-demo/
│   ├── agent/
│   │   ├── main.py                      ← A2A Agent 代码（3 个工具）
│   │   └── requirements.txt             ← Python 依赖
│   └── full_demo.py                     ← 端到端 Demo 脚本
└── archive/                             ← 归档文件（开发过程产物）
    ├── test.py                          ← 原始测试脚本
    ├── demo.py                          ← Registry 元数据 Demo
    ├── invoke_test.py                   ← Agent 调用调试脚本
    ├── official-card.json               ← A2A Agent Card 完整 JSON Schema
    ├── a2a-agent-discovery-report.md    ← A2A 协议分析报告（已整合入 README）
    └── aws-agent-registry-guide.md      ← 控制台操作指南（已整合入 README）
```

---

> **信息来源：** [A2A Protocol 官方文档](https://a2a-protocol.org/latest/)、[A2A 协议规范](https://a2a-protocol.org/latest/specification/)、[AWS Agent Registry 博客](https://aws.amazon.com/blogs/machine-learning/the-future-of-managing-agents-at-scale-aws-agent-registry-now-in-preview/)、[AgentCore Runtime A2A 文档](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-a2a.html)。内容经过整理和改写。
>
> **Demo 环境：** AWS Account 123456789012, US West (Oregon), 2026 年 4 月 15 日。
