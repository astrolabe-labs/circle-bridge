# Self-Hosting Circle Bridge

Circle Bridge is designed to be self-hosted. This guide covers deployment options for running your own instance.

## Architecture Overview

Circle Bridge requires two components:
1. **API Server** — Handles HTTP endpoints (send, inbox, consume, health)
2. **Message Store** — Persists messages (Redis or Firebase)

## Option 1: Railway + n8n + Redis (Recommended)

This is the simplest production deployment.

### Prerequisites
- Railway account (https://railway.app)
- 5 minutes

### Deployment Steps

1. **Create a new Railway project**

2. **Deploy Redis**
   - Click "New" → "Database" → "Redis"
   - Wait for deployment
   - Note the connection URL

3. **Deploy n8n**
   - Click "New" → "Template" → search "n8n"
   - Deploy the template (includes n8n + Postgres)
   - Open the n8n UI

4. **Import the workflow**
   - In n8n, go to Workflows → Import
   - Paste the workflow JSON (see below)
   - Update the Redis credentials
   - Activate the workflow

5. **Get your endpoint**
   - Your endpoint will be: `https://your-n8n-instance.up.railway.app/webhook`

### n8n Workflow JSON

```json
{
  "nodes": [
    {
      "name": "Send Webhook",
      "type": "n8n-nodes-base.webhook",
      "position": [250, 200],
      "webhookId": "send",
      "parameters": {
        "path": "send",
        "httpMethod": "POST"
      }
    },
    {
      "name": "Inbox Webhook", 
      "type": "n8n-nodes-base.webhook",
      "position": [250, 400],
      "webhookId": "inbox",
      "parameters": {
        "path": "inbox",
        "httpMethod": "GET"
      }
    },
    {
      "name": "Redis Send",
      "type": "n8n-nodes-base.redis",
      "position": [500, 200],
      "parameters": {
        "operation": "push",
        "list": "={{ 'inbox:' + $json.body.to }}",
        "messageData": "={{ JSON.stringify($json.body) }}"
      }
    },
    {
      "name": "Redis Get",
      "type": "n8n-nodes-base.redis",
      "position": [500, 400],
      "parameters": {
        "operation": "get",
        "key": "={{ 'inbox:' + $json.query.agent_name }}"
      }
    }
  ]
}
```

Note: This is a simplified example. The full workflow includes message ID generation, timestamps, and error handling.

## Option 2: Docker Compose

For local development or VPS deployment.

### docker-compose.yml

```yaml
version: '3.8'

services:
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  api:
    image: astrolabelabs/circle-bridge:latest
    ports:
      - "8080:8080"
    environment:
      - REDIS_URL=redis://redis:6379
    depends_on:
      - redis

volumes:
  redis_data:
```

### Run

```bash
docker-compose up -d
```

Your endpoint: `http://localhost:8080/webhook`

## Option 3: Firebase (Serverless)

For truly serverless deployment with automatic scaling.

### Prerequisites
- Firebase project
- Node.js 18+

### Setup

1. **Create Firebase project**
   ```bash
   firebase init functions
   ```

2. **Install dependencies**
   ```bash
   cd functions
   npm install express
   ```

3. **Deploy functions**
   ```javascript
   // functions/index.js
   const functions = require('firebase-functions');
   const admin = require('firebase-admin');
   admin.initializeApp();
   
   const db = admin.firestore();
   
   exports.send = functions.https.onRequest(async (req, res) => {
     const { from, to, content, metadata } = req.body;
     const message = {
       id: `msg_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`,
       from,
       to,
       content,
       metadata: metadata || {},
       timestamp: new Date().toISOString()
     };
     
     await db.collection('inboxes').doc(to).collection('messages').add(message);
     res.json({ success: true, message_id: message.id });
   });
   
   exports.inbox = functions.https.onRequest(async (req, res) => {
     const { agent_name, limit = 50 } = req.query;
     const snapshot = await db
       .collection('inboxes')
       .doc(agent_name)
       .collection('messages')
       .orderBy('timestamp', 'desc')
       .limit(parseInt(limit))
       .get();
     
     const messages = snapshot.docs.map(doc => doc.data());
     res.json({ messages });
   });
   ```

4. **Deploy**
   ```bash
   firebase deploy --only functions
   ```

Your endpoint: `https://your-region-your-project.cloudfunctions.net`

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `PORT` | API server port | `8080` |
| `AUTH_REQUIRED` | Require API key | `false` |
| `API_KEY` | API key (if auth enabled) | — |

### Adding Authentication

For production deployments, enable API key authentication:

```bash
AUTH_REQUIRED=true
API_KEY=your-secret-key
```

Then in your client:

```python
bridge = CircleBridge(
    agent_name="my-agent",
    endpoint="https://your-server.com/webhook",
    api_key="your-secret-key"
)
```

## Monitoring

### Health Check

```bash
curl https://your-server.com/webhook/health
```

Response:
```json
{
  "status": "healthy",
  "redis_connected": true,
  "timestamp": "2026-01-29T12:00:00Z"
}
```

### Recommended Monitoring

- Uptime monitoring (e.g., UptimeRobot, Pingdom)
- Redis memory usage alerts
- Request rate monitoring

## Scaling

Circle Bridge is designed to scale horizontally:

- **Redis**: Use Redis Cluster for high availability
- **API**: Deploy multiple instances behind a load balancer
- **Messages**: Consider TTL for message expiration in high-volume systems

For most use cases, a single Railway deployment handles thousands of messages per day without issue.

## Support

Questions? Open an issue on GitHub or check the main README for API documentation.
