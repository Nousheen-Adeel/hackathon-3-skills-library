# FastAPI + Dapr Agent Reference

## Architecture

Each agent service follows this pattern:
1. **FastAPI** handles HTTP endpoints and health checks
2. **Dapr** provides pub/sub messaging, state management, and service invocation
3. **Agent Loop** processes tasks using AI (OpenAI/Anthropic) with tool use

## Service Structure
```
service-name/
├── main.py          # FastAPI app + Dapr integration
├── agent.py         # AI agent logic
├── models.py        # Pydantic models
├── config.py        # Service configuration
├── requirements.txt
├── Dockerfile
└── dapr/
    └── components/  # Dapr component definitions
```

## Dapr Patterns

### Pub/Sub (Event-Driven)
Services communicate via Kafka topics through Dapr pub/sub:
```python
@app.post("/dapr/subscribe")
async def subscribe():
    return [{"pubsubname": "kafka-pubsub", "topic": "tasks", "route": "/handle-task"}]
```

### State Management
Agent state stored via Dapr state store (backed by PostgreSQL):
```python
async def save_state(key, value):
    async with httpx.AsyncClient() as client:
        await client.post(f"http://localhost:3500/v1.0/state/statestore",
                         json=[{"key": key, "value": value}])
```

### Service Invocation
Direct service-to-service calls via Dapr:
```python
async def invoke_service(app_id, method, data):
    async with httpx.AsyncClient() as client:
        return await client.post(
            f"http://localhost:3500/v1.0/invoke/{app_id}/method/{method}",
            json=data)
```

## Environment Variables
| Variable | Description |
|----------|-------------|
| `DAPR_HTTP_PORT` | Dapr sidecar port (default: 3500) |
| `SERVICE_PORT` | FastAPI port (default: 8000) |
| `AI_PROVIDER` | `openai` or `anthropic` |
| `AI_API_KEY` | API key for AI provider |
| `AI_MODEL` | Model to use |
