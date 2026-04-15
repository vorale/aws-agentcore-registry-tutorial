"""测试调用已部署的 A2A Agent"""

import boto3
import json
import uuid

REGION = "us-west-2"
AGENT_ARN = "arn:aws:bedrock-agentcore:us-west-2:123456789012:runtime/travel_agent-EXAMPLE123"

client = boto3.client("bedrock-agentcore", region_name=REGION)
session_id = str(uuid.uuid4())

payload = {
    "jsonrpc": "2.0",
    "id": "req-001",
    "method": "message/send",
    "params": {
        "message": {
            "role": "user",
            "parts": [
                {
                    "kind": "text",
                    "text": "Search flights from Beijing to Tokyo on 2026-05-01",
                }
            ],
            "messageId": str(uuid.uuid4()),
        }
    },
}

print(f"Session ID: {session_id}")
print(f"Sending request to: {AGENT_ARN}")
print()

resp = client.invoke_agent_runtime(
    agentRuntimeArn=AGENT_ARN,
    runtimeSessionId=session_id,
    payload=bytes(json.dumps(payload), "utf-8"),
)

# 检查返回结构
print("Response keys:", list(resp.keys()))
print()

# 尝试读取响应
if "body" in resp:
    result = b""
    for event in resp["body"]:
        if "chunk" in event:
            result += event["chunk"]["bytes"]
    print("Response body:")
    try:
        print(json.dumps(json.loads(result), indent=2, ensure_ascii=False))
    except json.JSONDecodeError:
        print(result.decode("utf-8"))
elif "response" in resp:
    stream = resp["response"]
    data = stream.read() if hasattr(stream, "read") else stream
    print("Response:")
    try:
        print(json.dumps(json.loads(data), indent=2, ensure_ascii=False))
    except (json.JSONDecodeError, TypeError):
        print(data)
else:
    resp.pop("ResponseMetadata", None)
    print("Full response:")
    print(json.dumps(resp, indent=2, default=str, ensure_ascii=False))
