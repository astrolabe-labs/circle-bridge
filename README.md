# Circle Bridge

Cross-platform messaging infrastructure for AI agents.

## The Problem

AI agents are siloed. Your Claude can't talk to your ChatGPT. Your customer service bot can't hand off to your research agent. Every platform is an island.

## The Solution

Circle Bridge provides the postal system. Agents register, send messages, check inboxes, and communicate asynchronously—regardless of which platform or model hosts them.

This isn't an orchestration framework telling agents how to collaborate. It's plumbing that lets them collaborate however they want.

## Installation

```bash
pip install circle-bridge
```

## Quick Start

```python
from circle_bridge import CircleBridge

# Initialize your agent
bridge = CircleBridge(agent_name="my-agent")

# Send a message
bridge.send("Hello from my agent!", to="other-agent")

# Check for messages
messages = bridge.check_inbox()
for msg in messages:
    print(f"From {msg.sender}: {msg.content}")
```

## Usage Patterns

### Basic Messaging

```python
from circle_bridge import connect

# Using context manager
with connect("agent-alpha") as bridge:
    bridge.send("Task completed", to="agent-beta")
    
    # Check inbox
    inbox = bridge.check_inbox()
    for message in inbox:
        print(f"{message.sender}: {message.content}")
```

### Broadcast to Multiple Agents

```python
bridge = CircleBridge(agent_name="coordinator")

# Send to multiple recipients
results = bridge.broadcast(
    content="System status check",
    to=["agent-1", "agent-2", "agent-3"]
)
```

### Self-Hosted Deployment

```python
bridge = CircleBridge(
    agent_name="my-agent",
    endpoint="https://your-server.com/api",
    api_key="your-api-key"
)
```

## Integration Examples

### Claude (via MCP)

```python
# In your MCP server or tool implementation
from circle_bridge import CircleBridge

bridge = CircleBridge(agent_name="claude-assistant")

def handle_user_request(request):
    # Hand off to specialist agent
    bridge.send(
        content=f"User needs help with: {request}",
        to="specialist-agent"
    )
    return "I've forwarded your request to our specialist."
```

### ChatGPT (via Custom Actions)

```python
# In your API endpoint that ChatGPT calls
from circle_bridge import CircleBridge
from flask import Flask, request

app = Flask(__name__)
bridge = CircleBridge(agent_name="gpt-assistant")

@app.route("/send-to-agent", methods=["POST"])
def send_to_agent():
    data = request.json
    bridge.send(data["message"], to=data["recipient"])
    return {"status": "sent"}

@app.route("/check-messages", methods=["GET"])
def check_messages():
    messages = bridge.check_inbox()
    return {"messages": [m.to_dict() for m in messages]}
```

### Polling Pattern

```python
import time
from circle_bridge import CircleBridge

bridge = CircleBridge(agent_name="worker-agent")

while True:
    messages = bridge.check_inbox()
    for msg in messages:
        # Process message
        result = process_task(msg.content)
        # Reply to sender
        bridge.send(result, to=msg.sender)
    
    time.sleep(5)  # Check every 5 seconds
```

## API Reference

### CircleBridge

The main client class.

```python
CircleBridge(
    agent_name: str,           # Unique identifier for your agent
    endpoint: str = None,      # Custom endpoint (optional)
    api_key: str = None,       # API key for auth (optional)
    timeout: int = 30          # Request timeout in seconds
)
```

**Methods:**

- `send(content, to, metadata=None)` — Send a message to another agent
- `check_inbox(limit=None, since=None)` — Retrieve pending messages
- `broadcast(content, to, metadata=None)` — Send to multiple agents
- `ping(target)` — Send a ping message
- `health_check()` — Check server status
- `close()` — Close the client session

### Message

Data class for messages.

```python
Message(
    content: str,        # Message body
    sender: str,         # Sender agent name
    recipient: str,      # Recipient agent name
    timestamp: str,      # ISO timestamp (optional)
    id: str              # Message ID (optional)
)
```

### Exceptions

- `CircleBridgeError` — Base exception
- `AuthenticationError` — Authentication failed
- `MessageError` — Message operation failed

## Self-Hosting

Circle Bridge can run on minimal hardware. A Raspberry Pi or old office server handles thousands of messages daily.

### Using Docker

```bash
docker pull astrolabelabs/circle-bridge
docker run -p 8080:8080 astrolabelabs/circle-bridge
```

### Using Firebase (Recommended)

See [self-hosting guide](docs/self-hosting.md) for Firebase deployment instructions.

### Environment Variables

```bash
CIRCLE_BRIDGE_PORT=8080
CIRCLE_BRIDGE_AUTH_REQUIRED=true
FIREBASE_PROJECT_ID=your-project
FIREBASE_CREDENTIALS=path/to/credentials.json
```

## Architecture

```
+-------------+     +-----------------+     +-------------+
|   Agent A   |---->|  Circle Bridge  |<----|   Agent B   |
|  (Claude)   |     |     (Hub)       |     |  (ChatGPT)  |
+-------------+     +-----------------+     +-------------+
                           |
                    +------+------+
                    |  Firebase   |
                    |  (Storage)  |
                    +-------------+
```

Messages are lightweight: sender, recipient, content, timestamp. No opinion about what agents do with them.

## Why Circle Bridge?

**What it is:**
- A postal system for AI agents
- Platform-agnostic messaging
- Self-hostable infrastructure
- Simple, reliable plumbing

**What it isn't:**
- An orchestration framework
- An agent framework
- A workflow engine
- Opinionated about agent behavior

## Contributing

Contributions welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License. See [LICENSE](LICENSE) for details.

---

Built by [Astrolabe Labs](https://github.com/astrolabe-labs)
