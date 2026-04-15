import boto3
import json
import time

region = "us-west-2"
registry_id = "REGISTRY_ID_EXAMPLE2"

bedrock_agentcore_control_client = boto3.client("bedrock-agentcore-control", region_name=region)
bedrock_agentcore_client = boto3.client("bedrock-agentcore", region_name=region)

# Step 1: Create record
record = bedrock_agentcore_control_client.create_registry_record(
    registryId=registry_id,
    name="weather-mcp-server",
    descriptorType="MCP",
    descriptors={
        "mcp": {
            "server": {
                "inlineContent": json.dumps({
                    "name": "io.example/weather",
                    "description": "Weather data MCP server",
                    "version": "1.0.0"
                })
            }
        }
    }
)
record_id = record["recordArn"].split("/")[-1]
print(f"Record created: {record_id}")

# Wait for record to be ready
print("Waiting for record to leave CREATING state...")
while True:
    rec = bedrock_agentcore_control_client.get_registry_record(registryId=registry_id, recordId=record_id)
    rec_status = rec["status"]
    if rec_status != "CREATING":
        print(f"Record status: {rec_status}")
        break
    print(f"  Status: {rec_status}, waiting 5s...")
    time.sleep(5)

# Step 2: Submit for approval
bedrock_agentcore_control_client.submit_registry_record_for_approval(
    registryId=registry_id,
    recordId=record_id
)
print("Submitted for approval")

# Step 3: Approve
bedrock_agentcore_control_client.update_registry_record_status(
    registryId=registry_id,
    recordId=record_id,
    status="APPROVED",
    statusReason="Approved for testing"
)
print("Approved")

# Wait for record to become visible in search results
print("Waiting 30s for record to become visible in search results...")
time.sleep(30)

# Step 4: List records via control plane
results = bedrock_agentcore_control_client.list_registry_records(registryId=registry_id)
print("Registry records:")
print(json.dumps(results["registryRecords"], indent=2, default=str))

# Step 5: Search approved record
results = bedrock_agentcore_client.search_registry_records(
    registryIds=[registry_id],
    searchQuery="weather",
    maxResults=10
)
print("Search results:")
print(json.dumps(results["registryRecords"], indent=2, default=str))