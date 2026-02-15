#!/usr/bin/env python3
"""MCP Code Execution Pattern - Wrapper for agentic operations.

This module provides a pattern for wrapping MCP (Model Context Protocol)
operations in executable, auditable code blocks. Instead of agents making
opaque tool calls, they generate and execute code — making every action
transparent and reproducible.
"""

import subprocess
import sys
import json
import traceback
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable


@dataclass
class ExecutionResult:
    """Result of an MCP code execution."""
    success: bool
    output: Any
    error: str | None = None
    duration_ms: float = 0
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    code: str = ""


class MCPCodeExecutor:
    """Execute MCP operations as auditable code blocks."""

    def __init__(self, log_dir: str | None = None):
        self.log_dir = Path(log_dir) if log_dir else None
        if self.log_dir:
            self.log_dir.mkdir(parents=True, exist_ok=True)

    def execute_python(self, code: str, context: dict | None = None) -> ExecutionResult:
        """Execute a Python code string and capture results."""
        start = datetime.utcnow()
        local_vars = dict(context or {})

        try:
            exec(code, {"__builtins__": __builtins__}, local_vars)
            output = local_vars.get("result", local_vars.get("output", "OK"))
            result = ExecutionResult(
                success=True,
                output=output,
                code=code,
            )
        except Exception as e:
            result = ExecutionResult(
                success=False,
                output=None,
                error=f"{type(e).__name__}: {e}\n{traceback.format_exc()}",
                code=code,
            )

        elapsed = (datetime.utcnow() - start).total_seconds() * 1000
        result.duration_ms = elapsed

        if self.log_dir:
            self._log(result)

        return result

    def execute_shell(self, command: str, timeout: int = 120) -> ExecutionResult:
        """Execute a shell command and capture results."""
        start = datetime.utcnow()

        try:
            proc = subprocess.run(
                command, shell=True, capture_output=True, text=True,
                timeout=timeout
            )
            result = ExecutionResult(
                success=proc.returncode == 0,
                output=proc.stdout.strip(),
                error=proc.stderr.strip() if proc.returncode != 0 else None,
                code=command,
            )
        except subprocess.TimeoutExpired:
            result = ExecutionResult(
                success=False, output=None,
                error=f"Command timed out after {timeout}s",
                code=command,
            )
        except Exception as e:
            result = ExecutionResult(
                success=False, output=None,
                error=str(e), code=command,
            )

        elapsed = (datetime.utcnow() - start).total_seconds() * 1000
        result.duration_ms = elapsed

        if self.log_dir:
            self._log(result)

        return result

    def execute_function(self, fn: Callable, *args: Any, **kwargs: Any) -> ExecutionResult:
        """Execute a function and capture results."""
        start = datetime.utcnow()

        try:
            output = fn(*args, **kwargs)
            result = ExecutionResult(
                success=True, output=output,
                code=f"{fn.__name__}({args}, {kwargs})",
            )
        except Exception as e:
            result = ExecutionResult(
                success=False, output=None,
                error=f"{type(e).__name__}: {e}",
                code=f"{fn.__name__}({args}, {kwargs})",
            )

        elapsed = (datetime.utcnow() - start).total_seconds() * 1000
        result.duration_ms = elapsed

        if self.log_dir:
            self._log(result)

        return result

    def _log(self, result: ExecutionResult) -> None:
        """Log execution result to file."""
        if not self.log_dir:
            return
        log_file = self.log_dir / f"execution_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}.json"
        log_file.write_text(json.dumps({
            "success": result.success,
            "output": str(result.output),
            "error": result.error,
            "duration_ms": result.duration_ms,
            "timestamp": result.timestamp,
            "code": result.code,
        }, indent=2), encoding="utf-8")


# Convenience functions
def run_code(code: str, **context: Any) -> ExecutionResult:
    """Quick execute Python code."""
    return MCPCodeExecutor().execute_python(code, context)


def run_shell(command: str) -> ExecutionResult:
    """Quick execute shell command."""
    return MCPCodeExecutor().execute_shell(command)


if __name__ == "__main__":
    # Example usage
    executor = MCPCodeExecutor(log_dir=".mcp_logs")

    # Execute Python code
    result = executor.execute_python("""
result = [i**2 for i in range(10)]
""")
    print(f"Python: {result.output} (took {result.duration_ms:.1f}ms)")

    # Execute shell command
    result = executor.execute_shell("echo 'Hello from MCP Code Execution'")
    print(f"Shell: {result.output} (took {result.duration_ms:.1f}ms)")
