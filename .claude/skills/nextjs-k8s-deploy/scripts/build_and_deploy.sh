#!/usr/bin/env bash
set -euo pipefail

APP_DIR="${1:-.}"
NAMESPACE="${2:-default}"
APP_NAME="${3:-nextjs-app}"
IMAGE_TAG="${APP_NAME}:latest"

echo "==> Building Next.js app from: $APP_DIR"

# Use minikube's Docker daemon
eval $(minikube docker-env 2>/dev/null) || true

# Build Docker image
docker build -t "$IMAGE_TAG" "$APP_DIR"

echo "==> Deploying $APP_NAME to namespace: $NAMESPACE"

# Create namespace if needed
kubectl get namespace "$NAMESPACE" >/dev/null 2>&1 || kubectl create namespace "$NAMESPACE"

# Apply K8s manifests (expects k8s/ directory or generates from templates)
if [ -d "$APP_DIR/k8s" ]; then
  kubectl apply -f "$APP_DIR/k8s/" -n "$NAMESPACE"
else
  SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
  # Generate manifests from templates
  sed "s/\${APP_NAME}/$APP_NAME/g; s/\${IMAGE_TAG}/$IMAGE_TAG/g" \
    "$SCRIPT_DIR/templates/deployment.yaml" | kubectl apply -n "$NAMESPACE" -f -
  sed "s/\${APP_NAME}/$APP_NAME/g" \
    "$SCRIPT_DIR/templates/service.yaml" | kubectl apply -n "$NAMESPACE" -f -
fi

echo "==> Waiting for rollout..."
kubectl rollout status deployment/"$APP_NAME" -n "$NAMESPACE" --timeout=120s

echo "==> $APP_NAME deployed successfully"
echo "Access via: minikube service $APP_NAME -n $NAMESPACE --url"
