# Kafka K8s Setup Reference

## Configuration

### Helm Values
The deploy script uses Bitnami's Kafka Helm chart. Override values by creating a `kafka-values.yaml` in the repo root.

### Default Settings
- **Replicas:** 1 (dev) — set `KAFKA_REPLICAS` env var to override
- **Persistence:** 8Gi PVC
- **Listeners:** PLAINTEXT on port 9092
- **Kraft Mode:** Enabled (no ZooKeeper)

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `KAFKA_NAMESPACE` | `default` | K8s namespace |
| `KAFKA_REPLICAS` | `1` | Broker replicas |
| `KAFKA_STORAGE` | `8Gi` | Storage per broker |

### Topics
Create topics post-deploy:
```bash
kubectl exec -it kafka-0 -- kafka-topics.sh --create --topic <name> --bootstrap-server localhost:9092
```

### Connecting from Services
Use `kafka.default.svc.cluster.local:9092` as the bootstrap server within the cluster.
