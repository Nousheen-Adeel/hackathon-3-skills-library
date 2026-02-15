#!/usr/bin/env python3
"""Run SQL migrations against PostgreSQL on Kubernetes."""

import subprocess
import sys
from pathlib import Path


def run_migrations(migrations_dir: str, namespace: str = "default") -> bool:
    """Execute SQL migration files in order."""
    mdir = Path(migrations_dir)
    if not mdir.is_dir():
        print(f"FAIL: Migrations directory not found: {migrations_dir}")
        return False

    sql_files = sorted(mdir.glob("*.sql"))
    if not sql_files:
        print("No migration files found")
        return True

    # Get pod name
    result = subprocess.run(
        ["kubectl", "get", "pods", "-n", namespace,
         "-l", "app.kubernetes.io/name=postgresql",
         "-o", "jsonpath={.items[0].metadata.name}"],
        capture_output=True, text=True
    )
    pod_name = result.stdout.strip()
    if not pod_name:
        print("FAIL: No PostgreSQL pod found")
        return False

    print(f"Running {len(sql_files)} migrations on {pod_name}")

    for sql_file in sql_files:
        print(f"  Applying: {sql_file.name}")
        sql = sql_file.read_text(encoding="utf-8")
        result = subprocess.run(
            ["kubectl", "exec", "-n", namespace, pod_name, "--",
             "psql", "-U", "appuser", "-d", "appdb", "-c", sql],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            print(f"FAIL: {sql_file.name}: {result.stderr}")
            return False

    print(f"OK: {len(sql_files)} migrations applied")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: migrate.py <migrations_dir> [namespace]")
        sys.exit(1)
    ns = sys.argv[2] if len(sys.argv) > 2 else "default"
    success = run_migrations(sys.argv[1], ns)
    sys.exit(0 if success else 1)
