# Skill: Deploy Kafka on Kubernetes

Deploy Apache Kafka to a Kubernetes cluster using Helm.

## Usage
1. Run `bash .claude/skills/kafka-k8s-setup/scripts/deploy.sh [namespace]` to deploy Kafka. Default namespace: `default`.
2. Run `python .claude/skills/kafka-k8s-setup/scripts/verify.py` to verify deployment status.

See REFERENCE.md for configuration options.
