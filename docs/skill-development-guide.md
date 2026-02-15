# Skill Development Guide

## What is a Skill?

A skill is a reusable, self-contained unit of automation designed to be invoked by AI agents. Skills follow the **MCP Code Execution** pattern — every action is expressed as executable code, making agent operations transparent and reproducible.

## Skill Structure

```
skill-name/
├── SKILL.md          # Concise instructions (< 100 tokens)
├── REFERENCE.md      # Detailed docs (optional)
└── scripts/          # Executable scripts
    ├── main_script.py
    └── templates/    # File templates (optional)
```

## Design Principles

### 1. SKILL.md is the Interface
Keep it under 100 tokens. An agent reads this to know what to do. Include only:
- What the skill does (1 sentence)
- How to invoke it (exact command)
- Where to find more info

### 2. Scripts Do the Work
- Scripts should be idempotent (safe to run multiple times)
- Output should be minimal and parseable by agents
- Use exit codes: 0 = success, non-zero = failure
- Print "OK:" or "FAIL:" prefixes for agent-friendly output

### 3. REFERENCE.md is for Context
- Configuration options and environment variables
- Architecture decisions and patterns
- Examples and troubleshooting

## Creating a New Skill

1. Create directory: `.claude/skills/<skill-name>/`
2. Write SKILL.md (< 100 tokens)
3. Create scripts in `scripts/`
4. Optionally add REFERENCE.md
5. Test: invoke the skill from a single prompt

## Testing Skills

A skill passes if an AI agent can:
1. Read SKILL.md
2. Execute the scripts autonomously
3. Complete the task without human intervention
4. Produce correct, verifiable output

## Conventions

- Shell scripts: `#!/usr/bin/env bash` with `set -euo pipefail`
- Python scripts: `#!/usr/bin/env python3` with type hints
- All scripts accept `--help` or have clear usage in SKILL.md
- Environment variables for configuration, sensible defaults
