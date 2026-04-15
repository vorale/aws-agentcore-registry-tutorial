# A2A 协议 Agent Discovery 报告

## 一、A2A Agent Discovery 机制概述

根据 [A2A 协议官方文档](https://a2a-protocol.org/latest/topics/agent-discovery/)，Agent 发现的核心是 Agent Card — 一个 JSON 格式的"数字名片"，包含：

- 身份信息（name, description, provider）
- 服务端点（url）
- 能力声明（streaming, pushNotifications 等）
- 认证方式（OAuth2, API Key, mTLS 等）
- 技能列表（AgentSkill：id, name, description, tags, inputModes, outputModes）

本项目中的 `agent-card.json` 是一个最小化的 Agent Card 示例，`official-card.json` 是完整的 A2A JSON Schema 定义。

## 二、三种发现策略

### 1. Well-Known URI

在 `https://{domain}/.well-known/agent-card.json` 托管 Agent Card，遵循 RFC 8615。适合公开 agent 或域内发现。

### 2. Curated Registries（目录式发现）

通过中心化注册中心管理 Agent Card，客户端按 skill、tag 等条件查询。适合企业环境和市场。

### 3. Direct Configuration

硬编码、配置文件、环境变量。适合紧耦合系统和开发环境。

## 三、AWS AgentCore Registry 的实现

本项目中的 `test.py` 展示了 AWS Agent Registry 的完整工作流，这正是 A2A 协议中"Curated Registry"策略的企业级实现。

根据 [AWS 官方博客](https://aws.amazon.com/blogs/machine-learning/the-future-of-managing-agents-at-scale-aws-agent-registry-now-in-preview/)（2026年4月预览发布），AWS Agent Registry 通过 Amazon Bedrock AgentCore 提供：

- 原生支持 MCP 和 A2A 协议的 descriptor 类型
- 结构化记录存储（agent、tool、MCP server、agent skill、自定义资源）
- 审批工作流（Draft → Pending Approval → Approved → Discoverable）
- 混合搜索（关键词 + 语义匹配，搜"payment processing"能找到"billing"相关的 agent）
- 跨平台索引（不限于 AWS，也可注册其他云或本地的 agent）
- 通过 Console、API、SDK 以及 MCP Server 方式访问（Kiro 和 Claude Code 可直接查询）

`test.py` 代码流程：

```
create_registry_record → submit_for_approval → update_status(APPROVED) → list/search
```

这就是 Registry 的完整生命周期管理。

## 四、企业使用价值

### 1. 解决 Agent Sprawl

当企业有数百上千个 agent 时，没有注册中心就无法知道哪些 agent 已存在、谁负责、是否合规。Registry 提供单一事实来源。

### 2. 避免重复建设

开发者先搜索 Registry，已有能力直接复用，没有的才新建并注册。Southwest Airlines 和 Zuora 都在用这个模式。

### 3. 治理与合规

IAM 权限控制谁能发布/消费，审批工作流确保只有经过审核的 agent 才对组织可见，版本管理追踪变更历史。

### 4. 跨框架互操作

A2A 协议本身不绑定框架（LangGraph、CrewAI、Semantic Kernel 都行），Registry 让不同团队用不同技术栈构建的 agent 能被统一发现和调用。

### 5. 安全性

支持 Authenticated Extended Agent Card，敏感信息只对认证用户可见；Registry 可按客户端身份返回不同级别的 Agent Card（Selective Disclosure）。

## 五、A2A 的应用场景：不只是 Agent-to-Agent

虽然名字叫"Agent2Agent"，但 A2A 协议的设计明确支持人的参与：

### 人在 A2A 中的角色

1. **官方架构图**：`User ↔ Client Agent ↔ A2A ↔ Remote Agent`，用户通过 Client Agent 作为入口与远程 Agent 交互。

2. **协议规范中明确提到 "human-in-the-loop" 场景**：
   - 设计原则："Natively support long-running tasks and human-in-the-loop interactions"
   - `TASK_STATE_AUTH_REQUIRED` 状态专门用于 agent 需要人类授权时暂停任务，等待人类批准后继续
   - 官方描述："communicate with A2A, to remote agents, local agents, and humans"

### 实际交互模式

| 模式 | 说明 |
|------|------|
| Agent ↔ Agent | 纯自动化的多 agent 协作（如一个 agent 委托另一个 agent 处理子任务） |
| Human → Client Agent → Remote Agent | 人通过客户端 agent 间接使用 A2A 与远程 agent 通信 |
| Human-in-the-loop | 任务执行过程中需要人类介入（审批、授权、提供额外信息） |

### 结论

A2A 的定位是：agent 之间以及 agent 生态系统中所有参与者（包括人）之间的通信协议。人不直接"说" A2A 协议（就像人不直接说 HTTP），而是通过客户端应用或 Client Agent 来使用它。协议是机器间的，但最终服务于人。

## 六、A2A 与 MCP 的关系

| 协议 | 解决的问题 | 通信方向 |
|------|-----------|---------|
| MCP (Model Context Protocol) | Agent 与工具/API 的连接 | Agent → Tool |
| A2A (Agent2Agent Protocol) | Agent 与 Agent 的通信 | Agent ↔ Agent |

两者互补，不冲突。一个 agent 可以用 MCP 连接工具，同时用 A2A 与其他 agent 协作。

---

> 信息来源：[A2A Protocol 官方文档](https://a2a-protocol.org/latest/)、[AWS Agent Registry 博客](https://aws.amazon.com/blogs/machine-learning/the-future-of-managing-agents-at-scale-aws-agent-registry-now-in-preview/)、本项目代码文件。内容经过整理和改写。
