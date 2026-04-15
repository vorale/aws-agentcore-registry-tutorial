# A2A Protocol + AWS AgentCore Registry: A Complete Tutorial

> A one-stop guide covering protocol fundamentals, hands-on product walkthrough, and an end-to-end demo

---

## Table of Contents

1. [Background: What is the A2A Protocol](#1-background-what-is-the-a2a-protocol)
2. [Core Concepts: Agent Card & Agent Discovery](#2-core-concepts-agent-card--agent-discovery)
3. [Product Overview: AWS AgentCore Registry](#3-product-overview-aws-agentcore-registry)
4. [Console Walkthrough](#4-console-walkthrough)
5. [End-to-End Demo & Walkthrough](#5-end-to-end-demo--walkthrough)
6. [Enterprise Value](#6-enterprise-value)
7. [FAQ](#7-faq)

---

## 1. Background: What is the A2A Protocol

### 1.1 Protocol Positioning

Agent2Agent (A2A) is an open protocol initiated by Google and now donated to the Linux Foundation. It addresses one core problem: **how AI Agents built with different frameworks and by different vendors can communicate and collaborate**.

A2A was announced at Google Cloud Next '25 in April 2025 and is now supported by over 150 organizations, including AWS, Microsoft, Salesforce, and SAP.

### 1.2 A2A vs. MCP

| Protocol | Problem Solved | Communication Direction | Analogy |
|----------|---------------|------------------------|---------|
| **MCP** (Model Context Protocol) | Connecting Agents to tools/APIs | Agent → Tool | USB port |
| **A2A** (Agent2Agent Protocol) | Communication between Agents | Agent ↔ Agent | HTTP protocol |

The two are complementary: an Agent uses MCP to connect to its own tools, and A2A to collaborate with other Agents.

### 1.3 A2A is Not Just Agent-to-Agent

Despite the name "Agent2Agent", the protocol explicitly supports human participation:

- **Official architecture**: `User ↔ Client Agent ↔ A2A ↔ Remote Agent`
- **Design principle**: "Natively support long-running tasks and human-in-the-loop interactions"
- **Authorization mechanism**: The `TASK_STATE_AUTH_REQUIRED` state allows an Agent to pause and wait for human approval

Humans don't "speak" A2A directly (just as they don't speak HTTP directly) but interact through client applications or Client Agents.

### 1.4 Core Technology Stack

- Transport: HTTP / gRPC
- Message format: JSON-RPC 2.0
- Real-time communication: Server-Sent Events (SSE)
- Async notifications: Push Notifications (Webhook)

---

## 2. Core Concepts: Agent Card & Agent Discovery

### 2.1 Agent Card: An Agent's "Digital Business Card"

An Agent Card is a JSON document describing all metadata about an Agent:

```json
{
    "name": "Travel Planning Agent",
    "description": "Travel planning Agent providing flight search, hotel search, and itinerary planning",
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

Key fields:

| Field | Purpose |
|-------|---------|
| `name` / `description` | Identity, helping humans and Agents understand the Agent's purpose |
| `url` | Service endpoint where clients send A2A requests |
| `capabilities` | Capability declarations (streaming support, push notifications, etc.) |
| `skills` | List of skills, each with an id, description, and tags for precise matching |
| `securitySchemes` | Authentication methods (OAuth2, API Key, mTLS, etc.) |

### 2.2 Three Agent Discovery Strategies

The A2A protocol defines three ways to discover Agent Cards:

#### Strategy 1: Well-Known URI

Agents host their Agent Card at `https://{domain}/.well-known/agent-card.json`.

- Use case: Public Agents, intra-domain discovery
- Pros: Simple, standardized, supports automatic discovery
- Follows RFC 8615

#### Strategy 2: Curated Registries

A centralized registry manages Agent Cards; clients query by criteria.

- Use case: Enterprise environments, Agent marketplaces
- Pros: Centralized governance, capability-based search, access control
- **AWS AgentCore Registry is an enterprise-grade implementation of this strategy**

#### Strategy 3: Direct Configuration

Hardcoded values, configuration files, environment variables.

- Use case: Tightly coupled systems, development/testing
- Cons: Inflexible, changes require reconfiguration

---

## 3. Product Overview: AWS AgentCore Registry

### 3.1 What is it

AWS Agent Registry is a component of Amazon Bedrock AgentCore, entering Preview in April 2026. It is a private, governed catalog and discovery layer for registering, discovering, and reusing Agents, tools, MCP Servers, and Agent skills within an enterprise.

### 3.2 Core Capabilities

| Capability | Description |
|-----------|-------------|
| **Multi-protocol support** | Native support for MCP and A2A descriptor types, plus custom schemas |
| **Structured records** | Each record contains publisher, protocol, service description, invocation details, and other metadata |
| **Approval workflow** | Draft → Pending Approval → Approved → Discoverable |
| **Hybrid search** | Keyword + semantic matching (searching "payment processing" finds "billing"-related Agents) |
| **Cross-platform indexing** | Not limited to AWS; can register Agents from other clouds or on-premises |
| **Multiple access methods** | Console, API/SDK, MCP Server interface (Kiro and Claude Code can query directly) |

### 3.3 Record Types

| Type | Description |
|------|-------------|
| **MCP** | MCP Server definitions for context management and structured messaging |
| **Agent (A2A)** | A2A Agent Cards supporting distributed workflows and inter-Agent interaction |
| **Agent Skills** | Agent skill descriptions with markdown documentation |
| **Custom** | Custom protocol implementations |

### 3.4 Architecture

```
┌─────────────────────────────────────────────────────┐
│                  AWS AgentCore                       │
│                                                     │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │   Registry   │  │   Runtime    │  │Observability│ │
│  │  (Discovery) │  │  (Execution) │  │ (Monitoring)│ │
│  │             │  │              │  │            │ │
│  │ • Register  │  │ • Deploy     │  │ • Logs     │ │
│  │ • Search    │  │ • A2A/MCP/HTTP│ │ • Traces   │ │
│  │ • Govern    │  │ • Auto-scale │  │ • Metrics  │ │
│  └─────────────┘  └──────────────┘  └────────────┘ │
└─────────────────────────────────────────────────────┘
```

---

## 4. Console Walkthrough

The following walkthrough uses actual AWS Console screenshots to demonstrate creating a Registry and registering Records.

### Step 1: Create a Registry

Navigate to the Amazon Bedrock AgentCore console → **Registry (Preview)** in the left navigation → Create.

Fill in:
- **Name**: e.g. `registry_o11cg` (starts with letter/number, max 64 characters)
- **Description**: Optional
- **Search API Authorization**: IAM permissions (default) or JSON Web Tokens (JWT)

![Step 1 - Create Registry](images/console-create-registry.png)

### Step 2: View Registry Details

After creation, you can see the Registry's status, ARN, approval configuration, and more. The page provides **Manage records** and **Search records** tabs.

![Step 2 - Registry Details](images/console-registry-detail.png)

### Step 3: Create an MCP Record

Click **Create record** → Select **MCP** type → Fill in the MCP Server Definition (JSON format). The right panel shows the official schema for reference.

![Step 3 - Create MCP Record](images/console-create-mcp-record.png)

### Step 4: Create an A2A Agent Record

Select **Agent** type → Fill in the A2A Agent Card (JSON format). The right panel shows the official A2A Agent Card schema.

![Step 4 - Create A2A Agent Record](images/console-create-a2a-record.png)

---

## 5. End-to-End Demo & Walkthrough

This is the core section of the tutorial. We built a **real, running** A2A Agent, deployed it to AgentCore Runtime, registered it with the Registry, then discovered and invoked it through search, completing the full loop.

### 5.1 Architecture Overview

```
                    ┌──────────────────┐
                    │  AWS AgentCore   │
                    │    Registry      │
                    │                  │
                    │ ③ Register Card  │
                    │ ④ Search/Discover│
                    └────────┬─────────┘
                             │
    ┌────────────┐   ②⑤ A2A Invoke   ┌──────────────────┐
    │   Client   │◄──────────────────►│  AgentCore       │
    │  (Python   │   JSON-RPC 2.0    │  Runtime         │
    │   script)  │                    │                  │
    └────────────┘                    │  Travel Agent    │
                                      │  ├─ Flight Search│
      ① Verify Agent is live          │  ├─ Hotel Search │
      ② Register to Registry          │  └─ Itinerary   │
      ③ Search & Discover             │                  │
      ④ Retrieve Agent Card           │  Claude Haiku    │
      ⑤ Invoke Agent                  └──────────────────┘
```

### 5.2 Prerequisites: Deploy a Real A2A Agent

We wrote a travel planning Agent using the Strands Agents framework (`e2e-demo/agent/main.py`) with three tools:

```python
@tool
def search_flights(origin: str, destination: str, date: str) -> str:
    """Search available flights between two cities on a given date."""
    # Simulated flight data
    ...

@tool
def search_hotels(city: str, checkin: str, checkout: str) -> str:
    """Search available hotels in a city for given dates."""
    # Simulated hotel data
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

Deploy to the cloud via AgentCore CLI:

```bash
# Configure the Agent (A2A protocol, port 9000)
agentcore configure \
  --name travel_agent \
  --entrypoint e2e-demo/agent/main.py \
  --protocol A2A \
  --region us-west-2 \
  --non-interactive

# Deploy to AgentCore Runtime (CodeBuild builds an ARM64 container)
agentcore launch
```

After deployment, you receive an Agent ARN:
```
arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123
```

### 5.3 Demo Step 1: Verify the Agent is Deployed and Running

First, confirm the Agent is live by sending a flight search request via the A2A protocol (JSON-RPC 2.0).

**A2A request sent:**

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

**Execution log:**

```
============================================================
  Step 1: Verify the Deployed A2A Agent
============================================================

Agent ARN: arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123
Sending test request: 'Search flights from Beijing to Tokyo on 2026-05-01'

✅ Agent response:
The search results show two available flight options from Beijing to Tokyo on
the requested date of 2026-05-01. The first is an Air China flight (CA540)
departing at 08:30 and arriving at 12:45, with a price of $580 in economy class.
The second is a China Eastern flight (MU817) departing at 14:00 and arriving at
18:15, with a price of $520 in economy class.
```

**Analysis:** Upon receiving the natural language request, the Agent automatically invoked the `search_flights` tool (origin="Beijing", destination="Tokyo", date="2026-05-01"), retrieved simulated flight data, and Claude Haiku generated a structured natural language response. The entire process was completed via the A2A protocol's `message/send` method.

### 5.4 Demo Step 2: Register the Agent with the Registry

After verifying the Agent works, we build an Agent Card and register it with the Registry. The key point is that **the `url` in the Agent Card points to the real AgentCore Runtime endpoint**, not a placeholder address.

**Core code:**

```python
agent_card = {
    "name": "Travel Planning Agent",
    "description": "Travel planning Agent - provides flight search, hotel search, and itinerary planning",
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

# Register with the Registry
control.create_registry_record(
    registryId=REGISTRY_ID,
    name="travel-planning-agent-live",
    descriptorType="A2A",
    descriptors={"a2a": {"agentCard": {"inlineContent": json.dumps(agent_card)}}},
)

# Approval workflow
control.submit_registry_record_for_approval(...)
control.update_registry_record_status(..., status="APPROVED")
```

**Execution log:**

```
============================================================
  Step 2: Register Agent with Registry (with real endpoint)
============================================================

Registry ID: REGISTRY_ID_EXAMPLE
Agent Card URL: https://bedrock-agentcore.us-west-2.amazonaws.com/runtimes/arn:aws:bedrock-
agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123/invocations/
Skills: Flight Search, Hotel Search, Itinerary Planner

Record created: RECORD_ID_EXAMPLE
Waiting for Record to be ready...
Record status: DRAFT
Approved ✅
```

**Analysis:** After creation, the Record starts in `DRAFT` status. It becomes discoverable after a two-step approval process: `submit_for_approval` → `update_status(APPROVED)`. In production, this approval workflow can be managed by platform administrators to ensure only reviewed Agents are visible to the organization.

### 5.5 Demo Step 3: Discover the Agent via Registry Search

After registration and approval, we wait for the search index to take effect (~60-90 seconds in practice), then perform semantic searches with different query terms.

**Execution log:**

```
============================================================
  Step 3: Discover Agent via Registry Search
============================================================

Waiting for search index to take effect (90s)...

Search: "travel planning"
  ✅ Found: [A2A] travel-planning-agent
  ✅ Found: [A2A] travel-planning-agent-live

Search: "flight search"
  ✅ Found: [A2A] travel-planning-agent-live
  ✅ Found: [A2A] travel-planning-agent

Search: "hotel booking"
  ✅ Found: [A2A] travel-planning-agent-live
  ✅ Found: [A2A] travel-planning-agent
```

**Analysis:** The Registry uses hybrid search (keyword + semantic matching). Note that searching for "hotel booking" still finds our Agent, even though the Agent Card uses the tag "accommodation" rather than "booking". This is the value of semantic search: it understands conceptual similarity, not just literal matches.

Two records appear in the results:
- `travel-planning-agent`: A metadata-only record created earlier by demo.py (url points to example.com)
- `travel-planning-agent-live`: The real record created in this demo (url points to AgentCore Runtime)

### 5.6 Demo Step 4: Retrieve Agent Card from Registry → Invoke Agent (End-to-End Loop)

This is the highlight of the entire demo: retrieve the Agent Card from the Registry, parse its information, and invoke the Agent.

**Execution log:**

```
============================================================
  Step 4: Retrieve Agent Card from Registry → Invoke Agent (End-to-End Loop)
============================================================

Retrieved Agent Card from Registry:
  Name: Travel Planning Agent
  URL: https://bedrock-agentcore.us-west-2.amazonaws.com/runtimes/arn:aws:bedrock-
       agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123/invocations/
  Skills: ['flight-search', 'hotel-search', 'itinerary-planner']

Using discovered Agent to search hotels...
Request: 'Search hotels in Tokyo from 2026-05-01 to 2026-05-03'

✅ Agent response:
Based on the search, here are the top hotel options in Tokyo for your requested dates:

- Tokyo Grand Hotel (4.5/5 rating) at $150 per night, located in the city center
- Tokyo Business Inn (4.0/5 rating) at $95 per night, located near the train station

The Tokyo Grand Hotel is a higher-end option in a central location, while the Tokyo
Business Inn is a more budget-friendly choice closer to transportation. Let me know
if you need any other details or have a preference on which hotel to book!
```

**Analysis:** The complete loop is achieved:

1. Retrieve the Record from the Registry → Parse the Agent Card JSON
2. Read `name`, `url`, `skills`, and other information from the Agent Card
3. Send an A2A request to the Agent based on the Agent Card information
4. The Agent invokes the `search_hotels` tool and returns hotel search results

In a real multi-Agent system, a Client Agent would:
- Search the Registry to find an Agent capable of handling "hotel booking"
- Parse the Agent Card to confirm supported input/output formats and authentication methods
- Establish an A2A connection via the `url` in the Agent Card
- Send JSON-RPC requests and process responses

### 5.7 Demo Summary

```
============================================================
  Demo Complete ✅
============================================================

End-to-end flow verified successfully!

Flow recap:
  1. ✅ A2A Agent deployed to AgentCore Runtime (running live)
  2. ✅ Agent invocable via A2A protocol (JSON-RPC)
  3. ✅ Agent Card registered in Registry (with real endpoint)
  4. ✅ Agent discovered via Registry semantic search
  5. ✅ Agent invoked based on discovery results

Agent ARN: arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123
Registry ID: REGISTRY_ID_EXAMPLE
Record ID: RECORD_ID_EXAMPLE
```

---

## 6. Enterprise Value

### 6.1 Solving Agent Sprawl

When an enterprise has hundreds or thousands of Agents, there is no way to know which Agents already exist, who owns them, or whether they are compliant without a registry. The Registry provides a single source of truth. Southwest Airlines is using AWS Agent Registry to build an enterprise-grade Agent catalog and governance framework.

### 6.2 Avoiding Duplicate Work

Developers search the Registry first: reuse existing capabilities directly, and only build and register new ones when needed. Zuora's 50 Agents span sales, finance, product, and engineering teams, using the Registry for cross-team discovery and reuse.

### 6.3 Governance & Compliance

- IAM permissions control who can publish/consume
- Approval workflows ensure only reviewed Agents are visible to the organization
- Version management tracks change history
- Custom metadata records team ownership, compliance status, and deployment environment

### 6.4 Cross-Framework Interoperability

The A2A protocol is framework-agnostic (LangGraph, CrewAI, Strands, Semantic Kernel all work). The Registry enables Agents built by different teams with different tech stacks to be discovered and invoked uniformly.

### 6.5 Security

- Supports Authenticated Extended Agent Cards, where sensitive information is only visible to authenticated users
- The Registry can return different levels of Agent Card based on client identity (Selective Disclosure)
- Supports both IAM and JWT authentication methods

---

## 7. FAQ

### Q: Does the Registry just store metadata, or can it actually run Agents?

The Registry is purely a metadata catalog that only stores descriptive information. Actual Agent execution is handled by AgentCore Runtime. This tutorial's demo uses both: Runtime runs the Agent, and the Registry registers and discovers it.

### Q: How long does it take for the search index to take effect?

Approximately 60-90 seconds in practice. After a Record is approved, you need to wait for the index to be built before it becomes searchable.

### Q: Can I register Agents that don't run on AWS?

Yes. The Registry only stores metadata. The `url` in the Agent Card can point to any reachable endpoint, including Agents deployed on other cloud platforms or on-premises.

### Q: Can A2A and MCP be used together?

Yes, and it's recommended. An Agent can use MCP to connect to its own tools and data sources while collaborating with other Agents via A2A. The Registry supports registering both MCP Servers and A2A Agents.

### Q: How do I clean up the Agent after the demo?

```bash
# Clean up AgentCore Runtime resources
agentcore destroy

# Clean up Registry records (via API)
aws bedrock-agentcore-control delete-registry-record \
  --registry-id REGISTRY_ID_EXAMPLE \
  --record-id RECORD_ID_EXAMPLE

# Clean up the Registry
aws bedrock-agentcore-control delete-registry \
  --registry-id REGISTRY_ID_EXAMPLE
```

---

## Appendix: Project File Structure

```
agentcore-registry-test/
├── README.md                            ← Tutorial (Chinese)
├── README_EN.md                         ← Tutorial (English)
├── agent-card.json                      ← Agent Card example
├── .gitignore
├── images/
│   ├── console-create-registry.png      ← Console screenshot: Create Registry
│   ├── console-registry-detail.png      ← Console screenshot: Registry Details
│   ├── console-create-mcp-record.png    ← Console screenshot: Create MCP Record
│   └── console-create-a2a-record.png    ← Console screenshot: Create A2A Record
├── e2e-demo/
│   ├── agent/
│   │   ├── main.py                      ← A2A Agent code (3 tools)
│   │   └── requirements.txt             ← Python dependencies
│   └── full_demo.py                     ← End-to-end demo script
└── archive/                             ← Archived files (development artifacts)
    ├── test.py                          ← Original test script
    ├── demo.py                          ← Registry metadata demo
    ├── invoke_test.py                   ← Agent invocation debug script
    ├── official-card.json               ← Full A2A Agent Card JSON Schema
    ├── a2a-agent-discovery-report.md    ← A2A protocol analysis report (merged into README)
    └── aws-agent-registry-guide.md      ← Console walkthrough guide (merged into README)
```

---

> **Sources:** [A2A Protocol official documentation](https://a2a-protocol.org/latest/), [A2A Protocol specification](https://a2a-protocol.org/latest/specification/), [AWS Agent Registry blog](https://aws.amazon.com/blogs/machine-learning/the-future-of-managing-agents-at-scale-aws-agent-registry-now-in-preview/), [AgentCore Runtime A2A documentation](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-a2a.html). Content has been reorganized and rewritten.
>
> **Demo environment:** AWS Account 123456789012, US West (Oregon), April 15, 2026.
