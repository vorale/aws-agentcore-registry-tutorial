"""
AWS AgentCore Registry Demo
============================
演示 Registry 的完整生命周期：
  1. 创建 Registry
  2. 注册 MCP Server Record
  3. 注册 A2A Agent Record
  4. 审批流程（Submit → Approve）
  5. 搜索已注册的 Record
  6. 清理资源

使用方式:
  .venv/bin/python3 demo.py
"""

import json
import time
import boto3

REGION = "us-west-2"
REGISTRY_NAME = "demo-registry"

control = boto3.client("bedrock-agentcore-control", region_name=REGION)
runtime = boto3.client("bedrock-agentcore", region_name=REGION)


def wait_for_status(func, check_key, target_not, **kwargs):
    """轮询等待资源离开某个状态"""
    while True:
        resp = func(**kwargs)
        status = resp[check_key]
        if status != target_not:
            return resp, status
        print(f"  当前状态: {status}，等待 5 秒...")
        time.sleep(5)


def step_separator(title):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def main():
    registry_id = None
    mcp_record_id = None
    a2a_record_id = None

    try:
        # ============================================================
        # Step 1: 创建 Registry
        # ============================================================
        step_separator("Step 1: 创建 Registry")

        resp = control.create_registry(
            name=REGISTRY_NAME,
            description="AgentCore Registry Demo - 演示 MCP 和 A2A 记录的注册与发现",
        )
        registry_arn = resp["registryArn"]
        registry_id = registry_arn.split("/")[-1]
        print(f"Registry 已创建: {registry_id}")
        print(f"ARN: {registry_arn}")

        # 等待 Registry 就绪
        print("等待 Registry 就绪...")
        resp, status = wait_for_status(
            control.get_registry,
            check_key="status",
            target_not="CREATING",
            registryId=registry_id,
        )
        print(f"Registry 状态: {status}")

        # ============================================================
        # Step 2: 注册 MCP Server Record
        # ============================================================
        step_separator("Step 2: 注册 MCP Server Record")

        mcp_descriptor = {
            "name": "io.example/weather-mcp",
            "description": "天气数据 MCP Server，提供实时天气查询和预报功能",
            "version": "1.0.0",
        }

        resp = control.create_registry_record(
            registryId=registry_id,
            name="weather-mcp-server",
            descriptorType="MCP",
            descriptors={
                "mcp": {
                    "server": {
                        "inlineContent": json.dumps(mcp_descriptor)
                    }
                }
            },
        )
        mcp_record_id = resp["recordArn"].split("/")[-1]
        print(f"MCP Record 已创建: {mcp_record_id}")

        # 等待 Record 就绪
        print("等待 Record 就绪...")
        _, status = wait_for_status(
            control.get_registry_record,
            check_key="status",
            target_not="CREATING",
            registryId=registry_id,
            recordId=mcp_record_id,
        )
        print(f"MCP Record 状态: {status}")

        # ============================================================
        # Step 3: 注册 A2A Agent Record
        # ============================================================
        step_separator("Step 3: 注册 A2A Agent Record")

        a2a_agent_card = {
            "name": "Travel Planning Agent",
            "description": "旅行规划 Agent，可以搜索航班、酒店并生成行程方案",
            "url": "https://api.example.com/a2a/travel",
            "version": "1.0.0",
            "protocolVersion": "0.3",
            "capabilities": {
                "streaming": True,
                "pushNotifications": False,
            },
            "defaultInputModes": ["text/plain"],
            "defaultOutputModes": ["text/plain", "application/json"],
            "skills": [
                {
                    "id": "flight-search",
                    "name": "航班搜索",
                    "description": "根据出发地、目的地和日期搜索可用航班",
                    "tags": ["travel", "flight", "booking"],
                },
                {
                    "id": "hotel-search",
                    "name": "酒店搜索",
                    "description": "根据目的地和入住日期搜索酒店",
                    "tags": ["travel", "hotel", "accommodation"],
                },
                {
                    "id": "itinerary-planner",
                    "name": "行程规划",
                    "description": "综合航班和酒店信息，生成完整旅行行程",
                    "tags": ["travel", "planning", "itinerary"],
                },
            ],
        }

        resp = control.create_registry_record(
            registryId=registry_id,
            name="travel-planning-agent",
            descriptorType="A2A",
            descriptors={
                "a2a": {
                    "agentCard": {
                        "inlineContent": json.dumps(a2a_agent_card)
                    }
                }
            },
        )
        a2a_record_id = resp["recordArn"].split("/")[-1]
        print(f"A2A Record 已创建: {a2a_record_id}")

        # 等待 Record 就绪
        print("等待 Record 就绪...")
        _, status = wait_for_status(
            control.get_registry_record,
            check_key="status",
            target_not="CREATING",
            registryId=registry_id,
            recordId=a2a_record_id,
        )
        print(f"A2A Record 状态: {status}")

        # ============================================================
        # Step 4: 审批流程
        # ============================================================
        step_separator("Step 4: 审批流程（Submit → Approve）")

        for name, record_id in [
            ("MCP", mcp_record_id),
            ("A2A", a2a_record_id),
        ]:
            print(f"\n--- {name} Record 审批 ---")

            # 提交审批
            control.submit_registry_record_for_approval(
                registryId=registry_id,
                recordId=record_id,
            )
            print(f"  已提交审批")

            # 批准
            control.update_registry_record_status(
                registryId=registry_id,
                recordId=record_id,
                status="APPROVED",
                statusReason=f"Demo approved - {name} record",
            )
            print(f"  已批准 ✓")

        # ============================================================
        # Step 5: 列出和搜索 Records
        # ============================================================
        step_separator("Step 5: 列出和搜索 Records")

        # 列出所有 Records
        print("--- 列出所有 Registry Records ---")
        resp = control.list_registry_records(registryId=registry_id)
        for rec in resp.get("registryRecords", []):
            print(f"  [{rec.get('descriptorType', 'N/A')}] "
                  f"{rec.get('name', 'N/A')} - "
                  f"状态: {rec.get('status', 'N/A')}")

        # 等待索引生效（实测约需 60-90 秒）
        print("\n等待 90 秒让搜索索引生效...")
        time.sleep(90)

        # 语义搜索
        print("\n--- 搜索: 'travel' ---")
        resp = runtime.search_registry_records(
            registryIds=[registry_id],
            searchQuery="travel",
            maxResults=10,
        )
        results = resp.get("registryRecords", [])
        if results:
            for rec in results:
                print(f"  找到: [{rec.get('descriptorType', 'N/A')}] "
                      f"{rec.get('name', 'N/A')}")
                print(f"         {rec.get('description', '')[:80]}")
        else:
            print("  未找到结果（索引可能还在生效中）")

        print("\n--- 搜索: 'weather' ---")
        resp = runtime.search_registry_records(
            registryIds=[registry_id],
            searchQuery="weather",
            maxResults=10,
        )
        results = resp.get("registryRecords", [])
        if results:
            for rec in results:
                print(f"  找到: [{rec.get('descriptorType', 'N/A')}] "
                      f"{rec.get('name', 'N/A')}")
        else:
            print("  未找到结果（索引可能还在生效中）")

        step_separator("Demo 完成 ✓")
        print("所有步骤执行成功！")
        print(f"Registry ID: {registry_id}")
        print(f"MCP Record ID: {mcp_record_id}")
        print(f"A2A Record ID: {a2a_record_id}")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        raise

    finally:
        # ============================================================
        # Step 6: 清理资源
        # ============================================================
        step_separator("Step 6: 清理资源")

        # 自动跳过清理，保留资源供控制台查看
        cleanup = "n"
        if cleanup == "y":
            for name, record_id in [
                ("MCP", mcp_record_id),
                ("A2A", a2a_record_id),
            ]:
                if record_id:
                    try:
                        control.delete_registry_record(
                            registryId=registry_id,
                            recordId=record_id,
                        )
                        print(f"  已删除 {name} Record: {record_id}")
                    except Exception as e:
                        print(f"  删除 {name} Record 失败: {e}")

            if registry_id:
                # 等待 records 删除完成
                time.sleep(5)
                try:
                    control.delete_registry(registryId=registry_id)
                    print(f"  已删除 Registry: {registry_id}")
                except Exception as e:
                    print(f"  删除 Registry 失败: {e}")

            print("\n清理完成 ✓")
        else:
            print("跳过清理。手动清理命令：")
            if mcp_record_id:
                print(f"  aws bedrock-agentcore-control delete-registry-record "
                      f"--registry-id {registry_id} "
                      f"--record-id {mcp_record_id}")
            if a2a_record_id:
                print(f"  aws bedrock-agentcore-control delete-registry-record "
                      f"--registry-id {registry_id} "
                      f"--record-id {a2a_record_id}")
            if registry_id:
                print(f"  aws bedrock-agentcore-control delete-registry "
                      f"--registry-id {registry_id}")


if __name__ == "__main__":
    main()
