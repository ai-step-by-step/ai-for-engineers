# The two questions of MCP: "what can you do?" and "do this".
# A small imitation: a real server is another program, and it uses the official SDK.
import json

PLACE = "test"                       # change it to "production", and run it again

def server(message):
    """The part that knows the system."""
    if message["method"] == "tools/list":
        result = {"tools": [{"name": "count_payments", "description": "Payments of the last ten minutes.",
                             "inputSchema": {"type": "object", "properties": {}}}],
                  "ttlMs": 0, "cacheScope": "private"}
    else:
        data = {"environment": PLACE, "payments": 100, "failed": 0 if PLACE == "test" else 68}
        result = {"content": [{"type": "text", "text": json.dumps(data)}], "isError": False}
    return {"jsonrpc": "2.0", "id": message["id"], "result": {"resultType": "complete", **result}}

def ask(number, method, **params):
    """The program of the agent. Each message says its version."""
    params["_meta"] = {"io.modelcontextprotocol/protocolVersion": "2026-07-28",
                       "io.modelcontextprotocol/clientCapabilities": {}}
    message = {"jsonrpc": "2.0", "id": number, "method": method, "params": params}
    print("agent :", method, params.get("name", ""))
    answer = server(message)["result"]
    print("server:", json.dumps(answer.get("tools") or answer["content"]))
    return answer

tools = ask(1, "tools/list")["tools"]                       # the model receives this list
name = tools[0]["name"]                                     # here, the model would choose
data = json.loads(ask(2, "tools/call", name=name, arguments={})["content"][0]["text"])

if data["environment"] != "production":                     # your code looks at the place first
    print("STOP: these numbers are of", data["environment"], "and not of the real shop.")
else:
    print("For the model:", data)
