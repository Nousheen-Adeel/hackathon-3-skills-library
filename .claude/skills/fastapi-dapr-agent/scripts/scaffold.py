#!/usr/bin/env python3
"""Scaffold a FastAPI + Dapr agent microservice."""

import argparse
from pathlib import Path


MAIN_PY = '''"""${SERVICE_NAME} - FastAPI + Dapr Agent Service."""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from models import TaskRequest, TaskResponse, HealthResponse
from agent import Agent
from config import settings

agent = Agent()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown lifecycle."""
    print(f"Starting {settings.SERVICE_NAME}...")
    yield
    print(f"Shutting down {settings.SERVICE_NAME}...")


app = FastAPI(
    title="${SERVICE_NAME}",
    version="0.1.0",
    lifespan=lifespan,
)


@app.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status="healthy", service=settings.SERVICE_NAME)


@app.post("/process", response_model=TaskResponse)
async def process_task(request: TaskRequest):
    """Process a task through the agent."""
    try:
        result = await agent.process(request)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Dapr subscription endpoint
@app.get("/dapr/subscribe")
async def subscribe():
    return [{
        "pubsubname": "kafka-pubsub",
        "topic": "${SERVICE_TOPIC}",
        "route": "/handle-event",
    }]


@app.post("/handle-event")
async def handle_event(event: dict):
    """Handle incoming Dapr pub/sub events."""
    data = event.get("data", {})
    request = TaskRequest(**data)
    result = await agent.process(request)
    return {"status": "ok", "result": result.dict()}
'''

AGENT_PY = '''"""AI Agent logic for ${SERVICE_NAME}."""

import httpx
from config import settings
from models import TaskRequest, TaskResponse


class Agent:
    """Agent that processes tasks using AI and Dapr services."""

    def __init__(self):
        self.dapr_url = f"http://localhost:{settings.DAPR_HTTP_PORT}"

    async def process(self, request: TaskRequest) -> TaskResponse:
        """Process a task request through the agent pipeline."""
        # 1. Load relevant state
        state = await self._get_state(request.session_id)

        # 2. Process with AI
        result = await self._think(request, state)

        # 3. Save updated state
        await self._save_state(request.session_id, {
            "last_input": request.input,
            "last_output": result,
        })

        return TaskResponse(
            session_id=request.session_id,
            output=result,
            agent=settings.SERVICE_NAME,
        )

    async def _think(self, request: TaskRequest, state: dict) -> str:
        """Core agent reasoning. Override in subclasses for specific behavior."""
        return f"Processed by {settings.SERVICE_NAME}: {request.input}"

    async def _get_state(self, key: str) -> dict:
        """Retrieve state from Dapr state store."""
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    f"{self.dapr_url}/v1.0/state/statestore/{key}"
                )
                if resp.status_code == 200 and resp.text:
                    return resp.json()
        except httpx.ConnectError:
            pass
        return {}

    async def _save_state(self, key: str, value: dict) -> None:
        """Save state to Dapr state store."""
        try:
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"{self.dapr_url}/v1.0/state/statestore",
                    json=[{"key": key, "value": value}]
                )
        except httpx.ConnectError:
            pass

    async def _publish(self, topic: str, data: dict) -> None:
        """Publish event to Dapr pub/sub."""
        try:
            async with httpx.AsyncClient() as client:
                await client.post(
                    f"{self.dapr_url}/v1.0/publish/kafka-pubsub/{topic}",
                    json=data
                )
        except httpx.ConnectError:
            pass

    async def _invoke_service(self, app_id: str, method: str, data: dict) -> dict:
        """Invoke another service via Dapr."""
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.post(
                    f"{self.dapr_url}/v1.0/invoke/{app_id}/method/{method}",
                    json=data
                )
                return resp.json()
        except httpx.ConnectError:
            return {"error": "Service unavailable"}
'''

MODELS_PY = '''"""Pydantic models for ${SERVICE_NAME}."""

from pydantic import BaseModel
from typing import Optional


class TaskRequest(BaseModel):
    session_id: str
    input: str
    context: Optional[dict] = None


class TaskResponse(BaseModel):
    session_id: str
    output: str
    agent: str
    metadata: Optional[dict] = None


class HealthResponse(BaseModel):
    status: str
    service: str
'''

CONFIG_PY = '''"""Configuration for ${SERVICE_NAME}."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "${SERVICE_NAME}"
    SERVICE_PORT: int = 8000
    DAPR_HTTP_PORT: int = 3500
    AI_PROVIDER: str = "anthropic"
    AI_API_KEY: str = ""
    AI_MODEL: str = "claude-sonnet-4-5-20250929"

    class Config:
        env_file = ".env"


settings = Settings()
'''

REQUIREMENTS_TXT = '''fastapi>=0.115.0
uvicorn>=0.32.0
httpx>=0.27.0
pydantic>=2.0
pydantic-settings>=2.0
'''

DOCKERFILE = '''FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
'''

DAPR_PUBSUB_YAML = '''apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: kafka-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
    - name: brokers
      value: "kafka.default.svc.cluster.local:9092"
    - name: consumerGroup
      value: "${SERVICE_NAME}-group"
    - name: authType
      value: "none"
'''

DAPR_STATE_YAML = '''apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: statestore
spec:
  type: state.postgresql
  version: v1
  metadata:
    - name: connectionString
      value: "host=postgresql.default.svc.cluster.local user=appuser password=SET_PASSWORD dbname=appdb sslmode=disable"
'''


def scaffold(service_name: str, output_dir: str = ".") -> None:
    """Generate the service directory with all files."""
    service_dir = Path(output_dir) / service_name
    dapr_dir = service_dir / "dapr" / "components"
    dapr_dir.mkdir(parents=True, exist_ok=True)

    # Service topic derived from name
    service_topic = service_name.replace("-", "_") + "_tasks"

    templates = {
        "main.py": MAIN_PY,
        "agent.py": AGENT_PY,
        "models.py": MODELS_PY,
        "config.py": CONFIG_PY,
        "requirements.txt": REQUIREMENTS_TXT,
        "Dockerfile": DOCKERFILE,
    }

    dapr_templates = {
        "dapr/components/pubsub.yaml": DAPR_PUBSUB_YAML,
        "dapr/components/statestore.yaml": DAPR_STATE_YAML,
    }

    for filename, template in {**templates, **dapr_templates}.items():
        content = template.replace("${SERVICE_NAME}", service_name)
        content = content.replace("${SERVICE_TOPIC}", service_topic)
        filepath = service_dir / filename
        filepath.write_text(content, encoding="utf-8")
        print(f"  Created: {filepath}")

    print(f"\nService '{service_name}' scaffolded at: {service_dir}")
    print(f"  Run: cd {service_dir} && uvicorn main:app --reload")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scaffold a FastAPI + Dapr agent")
    parser.add_argument("service_name", help="Name of the service")
    parser.add_argument("--output-dir", default=".", help="Output directory")
    args = parser.parse_args()
    scaffold(args.service_name, args.output_dir)
