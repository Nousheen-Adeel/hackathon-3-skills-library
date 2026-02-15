#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${1:-${KAFKA_NAMESPACE:-default}}"
REPLICAS="${KAFKA_REPLICAS:-1}"
STORAGE="${KAFKA_STORAGE:-8Gi}"

echo "==> Deploying Kafka to namespace: $NAMESPACE"

# Add Bitnami repo if not present
helm repo list 2>/dev/null | grep -q bitnami || helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

# Create namespace if needed
kubectl get namespace "$NAMESPACE" >/dev/null 2>&1 || kubectl create namespace "$NAMESPACE"

# Deploy Kafka with KRaft (no ZooKeeper)
helm upgrade --install kafka bitnami/kafka \
  --namespace "$NAMESPACE" \
  --set controller.replicaCount="$REPLICAS" \
  --set broker.replicaCount=0 \
  --set controller.persistence.size="$STORAGE" \
  --set kraft.enabled=true \
  --set listeners.client.protocol=PLAINTEXT \
  --set listeners.interbroker.protocol=PLAINTEXT \
  --set listeners.controller.protocol=PLAINTEXT \
  ${KAFKA_VALUES_FILE:+--values "$KAFKA_VALUES_FILE"} \
  --wait --timeout 300s

echo "==> Kafka deployed successfully"
echo "Bootstrap server: kafka.$NAMESPACE.svc.cluster.local:9092"
