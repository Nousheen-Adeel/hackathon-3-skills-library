#!/usr/bin/env python3
"""Verify PostgreSQL deployment on Kubernetes."""

import subprocess
import sys
import json


def run(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()


def verify_postgres(namespace: str = "default") -> bool:
    """Check PostgreSQL pods are running and connectable."""
    print(f"Checking PostgreSQL in namespace: {namespace}")

    output = run([
        "kubectl", "get", "pods", "-n", namespace,
        "-l", "app.kubernetes.io/name=postgresql",
        "-o", "json"
    ])

    if not output:
        print("FAIL: No PostgreSQL pods found")
        return False

    pods = json.loads(output)
    items = pods.get("items", [])

    if not items:
        print("FAIL: No PostgreSQL pods found")
        return False

    all_ready = True
    for pod in items:
        name = pod["metadata"]["name"]
        phase = pod["status"].get("phase", "Unknown")
        ready = all(
            cs.get("ready", False)
            for cs in pod["status"].get("containerStatuses", [])
        )
        status = "Ready" if ready and phase == "Running" else phase
        print(f"  {name}: {status}")
        if not ready or phase != "Running":
            all_ready = False

    # Test connectivity
    if all_ready:
        print("Testing connectivity...")
        result = subprocess.run(
            ["kubectl", "exec", "-n", namespace, items[0]["metadata"]["name"],
             "--", "pg_isready", "-U", "appuser"],
            capture_output=True, text=True
        )
        if result.returncode == 0:
            print("OK: PostgreSQL is running and accepting connections")
        else:
            print("WARN: PostgreSQL pod running but not accepting connections")
            all_ready = False

    return all_ready


if __name__ == "__main__":
    ns = sys.argv[1] if len(sys.argv) > 1 else "default"
    success = verify_postgres(ns)
    sys.exit(0 if success else 1)
