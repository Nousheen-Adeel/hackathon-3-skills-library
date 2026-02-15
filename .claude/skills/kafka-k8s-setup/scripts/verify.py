#!/usr/bin/env python3
"""Verify Kafka deployment on Kubernetes."""

import subprocess
import sys
import json


def run(cmd: list[str]) -> str:
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout.strip()


def verify_kafka(namespace: str = "default") -> bool:
    """Check Kafka pods are running."""
    print(f"Checking Kafka in namespace: {namespace}")

    # Get pods with kafka label
    output = run([
        "kubectl", "get", "pods", "-n", namespace,
        "-l", "app.kubernetes.io/name=kafka",
        "-o", "json"
    ])

    if not output:
        print("FAIL: No Kafka pods found")
        return False

    pods = json.loads(output)
    items = pods.get("items", [])

    if not items:
        print("FAIL: No Kafka pods found")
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

    if all_ready:
        print("OK: Kafka is running")
    else:
        print("WARN: Some Kafka pods not ready")

    return all_ready


if __name__ == "__main__":
    ns = sys.argv[1] if len(sys.argv) > 1 else "default"
    success = verify_kafka(ns)
    sys.exit(0 if success else 1)
