#!/usr/bin/env bash
set -euo pipefail

DOCS_DIR="${1:-docs}"
NAMESPACE="${2:-default}"
APP_NAME="docs-site"

echo "==> Building Docusaurus site from: $DOCS_DIR"

cd "$DOCS_DIR"
npm ci
npm run build

echo "==> Building Docker image for docs"

# Create a minimal Dockerfile for static serving
cat > Dockerfile.docs <<'DOCKERFILE'
FROM nginx:alpine
COPY build/ /usr/share/nginx/html/
EXPOSE 80
DOCKERFILE

# Use minikube's Docker daemon
eval $(minikube docker-env 2>/dev/null) || true

docker build -t "$APP_NAME:latest" -f Dockerfile.docs .

echo "==> Deploying docs to Kubernetes"

kubectl create deployment "$APP_NAME" --image="$APP_NAME:latest" --dry-run=client -o yaml | \
  kubectl apply -n "$NAMESPACE" -f -

kubectl expose deployment "$APP_NAME" --port=80 --type=NodePort --dry-run=client -o yaml | \
  kubectl apply -n "$NAMESPACE" -f -

kubectl rollout status deployment/"$APP_NAME" -n "$NAMESPACE" --timeout=120s

echo "==> Documentation deployed"
echo "Access via: minikube service $APP_NAME -n $NAMESPACE --url"

# Cleanup
rm -f Dockerfile.docs
