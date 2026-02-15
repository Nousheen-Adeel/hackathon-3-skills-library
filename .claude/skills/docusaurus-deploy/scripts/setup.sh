#!/usr/bin/env bash
set -euo pipefail

DOCS_DIR="${1:-docs}"
PROJECT_NAME="${2:-learnflow-docs}"

echo "==> Setting up Docusaurus in: $DOCS_DIR"

if [ -f "$DOCS_DIR/package.json" ]; then
  echo "Docusaurus already initialized in $DOCS_DIR"
  exit 0
fi

# Initialize Docusaurus
npx create-docusaurus@latest "$DOCS_DIR" classic --typescript

# Update docusaurus.config.ts with project info
cd "$DOCS_DIR"

echo "==> Docusaurus initialized at: $DOCS_DIR"
echo "  Dev: cd $DOCS_DIR && npm start"
echo "  Build: cd $DOCS_DIR && npm run build"
