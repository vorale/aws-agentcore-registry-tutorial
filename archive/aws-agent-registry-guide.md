# AWS AgentCore Registry 操作指南（控制台）

本文档基于实际控制台截图，演示如何通过 AWS Console 创建 Registry、注册记录（Record），支持 MCP 和 A2A 协议。

---

## 步骤 1：创建 Registry

进入 Amazon Bedrock AgentCore 控制台，在左侧导航栏点击 **Registry (Preview)**，然后点击创建。

填写以下信息：

- **Name**：Registry 名称（如 `registry_o11cg`），需以字母或数字开头，支持 a-z、A-Z、0-9、下划线、连字符、点和斜杠，最长 64 字符
- **Description**：可选描述
- **Search API Authorization**：选择搜索 API 的认证方式
  - **Use IAM permissions**：使用 AWS IAM 凭证（默认）
  - **Use JSON Web Tokens (JWT)**：使用企业身份提供商的 OAuth token

![步骤1 - 创建 Registry](Screenshot%202026-04-13%20at%2009.55.24.png)

---

## 步骤 2：查看 Registry 详情

创建完成后进入 Registry 详情页，可以看到：

- **Name**：`registry_o11cg`
- **Status**：Creating → 就绪后变为 Active
- **Auto-approval**：Enabled（自动审批已开启）
- **Registry ARN**：`arn:aws:bedrock-agentcore:us-west-2:987654321098:registry/REGISTRY_ID_EXAMPLE2`
- **Registry records (0)**：当前无记录，点击 **Create record** 开始注册

页面提供两个 Tab：**Manage records**（管理记录）和 **Search records**（搜索记录）。

![步骤2 - Registry 详情页](Screenshot%202026-04-13%20at%2009.53.36.png)

---

## 步骤 3：创建 Record — 选择类型与填写定义

点击 **Create record** 后，首先选择 Record 类型：

| 类型 | 说明 |
|------|------|
| **MCP** | AI 工具和 agent 通信协议，处理上下文管理和结构化消息 |
| **Agent** | agent 间安全交互协议（A2A），支持分布式工作流和信息交换 |
| **Agent Skills** | 注册 agent 技能，附带 markdown 文档和可选结构化定义 |
| **Custom** | 自定义协议实现，定义自己的接口规范和集成要求 |

截图中选择了 **MCP** 类型，需要填写 MCP Server Definition：

左侧编辑器填写你的 MCP server 定义（JSON 格式）：
```json
{
    "name": "io.example/my-server",
    "description": "Brief description of server functionality",
    "version": "1.0.0"
}
```

右侧展示 **Official MCP server schema**（可选择 schema 版本如 `2025-12-11`）作为参考。

> 如果选择 **Agent** 类型，则会展示 A2A Agent Card 的编辑器和对应的官方 schema。

![步骤3 - 创建 Record（MCP 类型）](Screenshot%202026-04-13%20at%2009.56.46.png)

---

## 步骤 4：创建 Record — A2A Agent Card

当选择 **Agent** 类型时，界面切换为 A2A Agent Card 编辑器：

左侧编辑器填写你的 Agent Card（JSON 格式）：
```json
{
    "name": "My Agent",
    "description": "Brief description of what this agent does",
    "url": "https://api.example.com/a2a",
    "version": "1.0.0",
    "protocolVersion": "0.3",
    "capabilities": {},
    "defaultInputModes": ["text/plain"],
    "defaultOutputModes": ["text/plain"],
    "skills": [
        {
            "id": "default-skill",
            "name": "Default Skill",
            "description": "Description of what this skill does",
            "tags": ["general"]
        }
    ]
}
```

右侧展示 **Official agent card**（可选择协议版本如 `0.3`），包含完整的 A2A AgentCard JSON Schema 定义，列出所有支持的字段和错误类型。

![步骤4 - 创建 Record（A2A Agent 类型）](Screenshot%202026-04-13%20at%2009.53.01.png)

---

## 后续操作

Record 创建后，根据 Registry 的审批设置：

- **Auto-approval 开启**：Record 自动变为 Approved 状态，可被搜索发现
- **Auto-approval 关闭**：需要管理员手动审批（Submit → Approve）

审批通过后，其他团队可通过以下方式发现和使用：

- AgentCore Console 的 **Search records** Tab
- AWS SDK / API（如 `test.py` 中的 `search_registry_records`）
- MCP Server 接口（Kiro、Claude Code 等 MCP 客户端可直接查询）

---

> 截图来源：AWS Console - Amazon Bedrock AgentCore Registry (Preview)，US West (Oregon) 区域，2026年4月13日。
