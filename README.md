# Skills Library

Reusable agentic skills for cloud-native development. Each skill is a self-contained unit that can be invoked by AI agents (Claude, Goose) to autonomously deploy infrastructure, scaffold services, and generate documentation.

## Skills

| Skill | Purpose |
|-------|---------|
| `agents-md-gen` | Generate AGENTS.md for any repository |
| `kafka-k8s-setup` | Deploy Apache Kafka on Kubernetes |
| `postgres-k8s-setup` | Deploy PostgreSQL on Kubernetes |
| `fastapi-dapr-agent` | Scaffold FastAPI + Dapr AI agent microservices |
| `mcp-code-execution` | MCP Code Execution pattern wrapper |
| `nextjs-k8s-deploy` | Build and deploy Next.js apps to K8s |
| `docusaurus-deploy` | Deploy Docusaurus documentation sites |

## Usage

Skills live in `.claude/skills/` and are automatically discovered by Claude Code. Each skill contains:

- **SKILL.md**: Concise instructions (< 100 tokens) for the agent
- **REFERENCE.md**: Detailed configuration and patterns (optional)
- **scripts/**: Executable scripts that do the actual work

## Philosophy

Skills are the product. Apps are just proof that skills work.
