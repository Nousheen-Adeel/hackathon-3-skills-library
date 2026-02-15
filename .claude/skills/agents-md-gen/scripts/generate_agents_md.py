#!/usr/bin/env python3
"""Generate AGENTS.md by scanning repository structure."""

import os
import json
from pathlib import Path
from datetime import datetime


def scan_directory(root: Path, max_depth: int = 3, prefix: str = "") -> list[str]:
    """Scan directory tree up to max_depth and return tree lines."""
    lines = []
    if not root.is_dir():
        return lines

    items = sorted(root.iterdir(), key=lambda x: (not x.is_dir(), x.name))
    # Filter out hidden dirs, node_modules, __pycache__, .git
    items = [
        i for i in items
        if i.name not in {'.git', 'node_modules', '__pycache__', '.next', 'dist', 'build', '.venv', 'venv'}
    ]

    for idx, item in enumerate(items):
        is_last = idx == len(items) - 1
        connector = "└── " if is_last else "├── "
        lines.append(f"{prefix}{connector}{item.name}{'/' if item.is_dir() else ''}")

        if item.is_dir() and max_depth > 1:
            ext = "    " if is_last else "│   "
            lines.extend(scan_directory(item, max_depth - 1, prefix + ext))

    return lines


def detect_tech_stack(root: Path) -> list[str]:
    """Detect technologies used in the repo."""
    stack = []
    checks = {
        "package.json": "Node.js",
        "requirements.txt": "Python",
        "pyproject.toml": "Python",
        "Dockerfile": "Docker",
        "docker-compose.yml": "Docker Compose",
        "docker-compose.yaml": "Docker Compose",
        "go.mod": "Go",
        "Cargo.toml": "Rust",
    }
    for filename, tech in checks.items():
        if list(root.rglob(filename)):
            stack.append(tech)

    # Check for specific frameworks
    for pj in root.rglob("package.json"):
        try:
            data = json.loads(pj.read_text(encoding="utf-8"))
            deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
            if "next" in deps:
                stack.append("Next.js")
            if "react" in deps:
                stack.append("React")
            if "@docusaurus/core" in deps:
                stack.append("Docusaurus")
        except (json.JSONDecodeError, UnicodeDecodeError):
            pass

    for req in root.rglob("requirements.txt"):
        try:
            text = req.read_text(encoding="utf-8")
            if "fastapi" in text.lower():
                stack.append("FastAPI")
            if "dapr" in text.lower():
                stack.append("Dapr")
        except UnicodeDecodeError:
            pass

    # K8s
    if list(root.rglob("*.yaml")) or list(root.rglob("*.yml")):
        for f in [*root.rglob("*.yaml"), *root.rglob("*.yml")]:
            try:
                text = f.read_text(encoding="utf-8")
                if "apiVersion:" in text and "kind:" in text:
                    stack.append("Kubernetes")
                    break
            except UnicodeDecodeError:
                pass

    return sorted(set(stack))


def detect_conventions(root: Path) -> list[str]:
    """Detect coding conventions."""
    conventions = []
    if (root / ".eslintrc.js").exists() or (root / ".eslintrc.json").exists():
        conventions.append("ESLint for JavaScript/TypeScript linting")
    if (root / ".prettierrc").exists() or (root / ".prettierrc.json").exists():
        conventions.append("Prettier for code formatting")
    if (root / "pyproject.toml").exists():
        try:
            text = (root / "pyproject.toml").read_text(encoding="utf-8")
            if "ruff" in text:
                conventions.append("Ruff for Python linting")
            if "black" in text:
                conventions.append("Black for Python formatting")
        except UnicodeDecodeError:
            pass
    if (root / ".github" / "workflows").is_dir():
        conventions.append("GitHub Actions for CI/CD")
    return conventions


def generate_agents_md(root: Path) -> str:
    """Generate the AGENTS.md content."""
    tree_lines = scan_directory(root)
    tech_stack = detect_tech_stack(root)
    conventions = detect_conventions(root)

    content = f"""# AGENTS.md

> Auto-generated on {datetime.now().strftime('%Y-%m-%d %H:%M')} by agents-md-gen skill.

## Repository Overview

This document provides AI agents with context about this repository's structure, conventions, and architecture.

## Directory Structure

```
{root.name}/
"""
    for line in tree_lines:
        content += f"{line}\n"

    content += """```

## Tech Stack

"""
    if tech_stack:
        for tech in tech_stack:
            content += f"- {tech}\n"
    else:
        content += "- No specific technologies detected\n"

    content += """
## Conventions

"""
    if conventions:
        for conv in conventions:
            content += f"- {conv}\n"
    else:
        content += "- Follow existing code patterns in the repository\n"

    content += """
## Key Files

- `README.md` — Project overview and setup instructions
- `AGENTS.md` — This file, context for AI agents
"""

    # Detect other key files
    key_files = {
        "docker-compose.yml": "Docker Compose service definitions",
        "docker-compose.yaml": "Docker Compose service definitions",
        "Makefile": "Build and task automation",
        ".env.example": "Environment variable template",
    }
    for fname, desc in key_files.items():
        if (root / fname).exists():
            content += f"- `{fname}` — {desc}\n"

    content += """
## Agent Instructions

1. Read this file first to understand the repository structure.
2. Check SKILL.md files in `.claude/skills/` for available automation.
3. Follow existing patterns when adding new code.
4. Run tests before committing changes.
5. Keep AGENTS.md updated when making structural changes.
"""
    return content


if __name__ == "__main__":
    repo_root = Path.cwd()
    content = generate_agents_md(repo_root)
    output = repo_root / "AGENTS.md"
    output.write_text(content, encoding="utf-8")
    print(f"Generated {output}")
