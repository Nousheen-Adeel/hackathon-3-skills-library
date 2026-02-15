# Skill: Deploy PostgreSQL on Kubernetes

Deploy PostgreSQL to a Kubernetes cluster using Helm.

## Usage
1. Run `bash .claude/skills/postgres-k8s-setup/scripts/deploy.sh [namespace]` to deploy PostgreSQL.
2. Run `python .claude/skills/postgres-k8s-setup/scripts/verify.py` to check status.
3. Run `python .claude/skills/postgres-k8s-setup/scripts/migrate.py <migrations_dir>` to run SQL migrations.

See REFERENCE.md for configuration options.
