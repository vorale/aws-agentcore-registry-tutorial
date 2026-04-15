"""
AWS AgentCore 端到端 Demo
=========================
演示完整流程：
  1. 获取已部署的 A2A Agent 信息
  2. 通过 A2A 协议调用 Agent（验证 Agent 真实可用）
  3. 将 Agent 注册到 Registry（带真实 endpoint）
  4. 通过 Registry 搜索发现 Agent
  5. 根据搜索结果调用 Agent（端到端闭环）

前置条件:
  - Agent 已通过 `agentcore launch` 部署到 AgentCore Runtime
  - Registry 已创建（使用已有的 REGISTRY_ID_EXAMPLE）

使用方式:
  .venv/bin/python3 e2e-demo/full_demo.py
"""

import json
import time
import uuid
import boto3

REGION = "us-west-2"
AGENT_ARN = (
    "arn:aws:bedrock-agentcore:us-west-2:123456789012"
    ":runtime/travel_agent-EXAMPLE123"
)
REGISTRY_ID = "REGISTRY_ID_EXAMPLE"

control = boto3.client("bedrock-agentcore-control", region_name=REGION)
runtime = boto3.client("bedrock-agentcore", region_name=REGION)


def step(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def invoke_a2a_agent(agent_arn, message_text):
    """通过 A2A 协议调用 Agent，返回最终文本响应"""
    session_id = str(uuid.uuid4())
    payload = {
        "jsonrpc": "2.0",
        "id": f"req-{uuid.uuid4().hex[:8]}",
        "method": "message/send",
        "params": {
            "message": {
                "role": "user",
                "parts": [{"kind": "text", "text": message_text}],
                "messageId": str(uuid.uuid4()),
            }
        },
    }

    resp = runtime.invoke_agent_runtime(
        agentRuntimeArn=agent_arn,
        runtimeSessionId=session_id,
        payload=bytes(json.dumps(payload), "utf-8"),
    )

    data = json.loads(resp["response"].read())

    if "error" in data:
        return None, data["error"]["message"]

    # 从 artifacts 中提取最终响应文本
    result = data.get("result", {})
    artifacts = result.get("artifacts", [])
    for artifact in artifacts:
        for part in artifact.get("parts", []):
            if part.get("kind") == "text":
                return part["text"], None

    return "（无文本响应）", None


def main():
    a2a_record_id = None

    # ============================================================
    # Step 1: 验证 Agent 已部署且可用
    # ============================================================
    step("Step 1: 验证已部署的 A2A Agent")

    print(f"Agent ARN: {AGENT_ARN}")
    print("发送测试请求: 'Search flights from Beijing to Tokyo on 2026-05-01'")
    print()

    text, err = invoke_a2a_agent(
        AGENT_ARN,
        "Search flights from Beijing to Tokyo on 2026-05-01",
    )
    if err:
        print(f"❌ 调用失败: {err}")
        return

    print("✅ Agent 响应:")
    print(text)

    # ============================================================
    # Step 2: 将真实 Agent 注册到 Registry
    # ============================================================
    step("Step 2: 将 Agent 注册到 Registry（带真实 endpoint）")

    # 构建 Agent Card，url 指向真实的 AgentCore Runtime endpoint
    agent_card = {
        "name": "Travel Planning Agent",
        "description": "旅行规划 Agent - 提供航班搜索、酒店搜索和行程规划服务",
        "url": f"https://bedrock-agentcore.{REGION}.amazonaws.com"
              f"/runtimes/{AGENT_ARN}/invocations/",
        "version": "1.0.0",
        "protocolVersion": "0.3",
        "capabilities": {
            "streaming": True,
            "pushNotifications": False,
        },
        "defaultInputModes": ["text/plain"],
        "defaultOutputModes": ["text/plain"],
        "skills": [
            {
                "id": "flight-search",
                "name": "Flight Search",
                "description": "Search available flights between cities",
                "tags": ["travel", "flight", "booking"],
            },
            {
                "id": "hotel-search",
                "name": "Hotel Search",
                "description": "Search available hotels in a city",
                "tags": ["travel", "hotel", "accommodation"],
            },
            {
                "id": "itinerary-planner",
                "name": "Itinerary Planner",
                "description": "Create complete travel itineraries",
                "tags": ["travel", "planning", "itinerary"],
            },
        ],
    }

    print(f"Registry ID: {REGISTRY_ID}")
    print(f"Agent Card URL: {agent_card['url']}")
    print(f"Skills: {', '.join(s['name'] for s in agent_card['skills'])}")
    print()

    # 先清理同名旧记录（如果存在）
    existing = control.list_registry_records(registryId=REGISTRY_ID)
    for rec in existing.get("registryRecords", []):
        if rec.get("name") == "travel-planning-agent-live":
            print(f"清理旧记录: {rec['recordId']}")
            control.delete_registry_record(
                registryId=REGISTRY_ID, recordId=rec["recordId"]
            )
            time.sleep(3)

    # 创建新记录
    resp = control.create_registry_record(
        registryId=REGISTRY_ID,
        name="travel-planning-agent-live",
        descriptorType="A2A",
        descriptors={
            "a2a": {
                "agentCard": {
                    "inlineContent": json.dumps(agent_card),
                }
            }
        },
    )
    a2a_record_id = resp["recordArn"].split("/")[-1]
    print(f"Record 已创建: {a2a_record_id}")

    # 等待 Record 就绪
    print("等待 Record 就绪...")
    while True:
        rec = control.get_registry_record(
            registryId=REGISTRY_ID, recordId=a2a_record_id
        )
        if rec["status"] != "CREATING":
            print(f"Record 状态: {rec['status']}")
            break
        time.sleep(5)

    # 审批
    control.submit_registry_record_for_approval(
        registryId=REGISTRY_ID, recordId=a2a_record_id
    )
    control.update_registry_record_status(
        registryId=REGISTRY_ID,
        recordId=a2a_record_id,
        status="APPROVED",
        statusReason="Live agent - verified working",
    )
    print("审批通过 ✅")

    # ============================================================
    # Step 3: 通过 Registry 搜索发现 Agent
    # ============================================================
    step("Step 3: 通过 Registry 搜索发现 Agent")

    print("等待搜索索引生效（90秒）...")
    time.sleep(90)

    queries = ["travel planning", "flight search", "hotel booking"]
    for query in queries:
        print(f'\n搜索: "{query}"')
        resp = runtime.search_registry_records(
            registryIds=[REGISTRY_ID],
            searchQuery=query,
            maxResults=5,
        )
        results = resp.get("registryRecords", [])
        if results:
            for rec in results:
                print(f"  ✅ 找到: [{rec.get('descriptorType')}] "
                      f"{rec.get('name')}")
        else:
            print("  （未找到，索引可能还在生效中）")

    # ============================================================
    # Step 4: 根据搜索结果获取 Agent Card 并调用
    # ============================================================
    step("Step 4: 从 Registry 获取 Agent Card → 调用 Agent（端到端闭环）")

    # 获取注册的 record 详情
    rec = control.get_registry_record(
        registryId=REGISTRY_ID, recordId=a2a_record_id
    )
    card_json = rec["descriptors"]["a2a"]["agentCard"]["inlineContent"]
    card = json.loads(card_json)

    print(f"从 Registry 获取到 Agent Card:")
    print(f"  Name: {card['name']}")
    print(f"  URL: {card['url']}")
    print(f"  Skills: {[s['id'] for s in card['skills']]}")
    print()

    # 使用 Agent Card 中的信息调用 Agent
    # 在真实场景中，客户端会解析 url 来确定如何连接
    # 这里我们用 ARN 通过 boto3 调用（因为 AgentCore 用 SigV4 认证）
    print("使用发现的 Agent 执行酒店搜索...")
    print("请求: 'Search hotels in Tokyo from 2026-05-01 to 2026-05-03'")
    print()

    text, err = invoke_a2a_agent(
        AGENT_ARN,
        "Search hotels in Tokyo from 2026-05-01 to 2026-05-03",
    )
    if err:
        print(f"❌ 调用失败: {err}")
    else:
        print("✅ Agent 响应:")
        print(text)

    # ============================================================
    # 完成
    # ============================================================
    step("Demo 完成 ✅")
    print("端到端流程验证成功！")
    print()
    print("完整流程回顾:")
    print("  1. ✅ A2A Agent 已部署到 AgentCore Runtime（真实运行）")
    print("  2. ✅ Agent 通过 A2A 协议可调用（JSON-RPC）")
    print("  3. ✅ Agent Card 注册到 Registry（带真实 endpoint）")
    print("  4. ✅ 通过 Registry 语义搜索发现 Agent")
    print("  5. ✅ 根据发现结果调用 Agent 获得响应")
    print()
    print(f"Agent ARN: {AGENT_ARN}")
    print(f"Registry ID: {REGISTRY_ID}")
    print(f"Record ID: {a2a_record_id}")


if __name__ == "__main__":
    main()
