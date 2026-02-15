#!/usr/bin/env bash
set -euo pipefail

NAMESPACE="${1:-${PG_NAMESPACE:-default}}"
DATABASE="${PG_DATABASE:-appdb}"
USER="${PG_USER:-appuser}"
PASSWORD="${PG_PASSWORD:-}"
STORAGE="${PG_STORAGE:-8Gi}"

echo "==> Deploying PostgreSQL to namespace: $NAMESPACE"

# Add Bitnami repo if not present
helm repo list 2>/dev/null | grep -q bitnami || helm repo add bitnami https://charts.bitnami.com/bitnami
helm repo update

# Create namespace if needed
kubectl get namespace "$NAMESPACE" >/dev/null 2>&1 || kubectl create namespace "$NAMESPACE"

# Build Helm args
HELM_ARGS=(
  --namespace "$NAMESPACE"
  --set architecture=standalone
  --set auth.database="$DATABASE"
  --set auth.username="$USER"
  --set primary.persistence.size="$STORAGE"
)

if [ -n "$PASSWORD" ]; then
  HELM_ARGS+=(--set auth.password="$PASSWORD")
fi

helm upgrade --install postgresql bitnami/postgresql \
  "${HELM_ARGS[@]}" \
  --wait --timeout 300s

echo "==> PostgreSQL deployed successfully"
echo "Connection: postgresql.$NAMESPACE.svc.cluster.local:5432/$DATABASE"
