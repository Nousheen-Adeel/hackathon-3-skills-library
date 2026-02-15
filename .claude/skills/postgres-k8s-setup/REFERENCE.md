# PostgreSQL K8s Setup Reference

## Configuration

### Default Settings
- **Architecture:** Standalone (single instance for dev)
- **Persistence:** 8Gi PVC
- **Port:** 5432
- **Database:** `appdb`
- **User:** `appuser`
- **Password:** Auto-generated, stored in K8s secret `postgresql`

### Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `PG_NAMESPACE` | `default` | K8s namespace |
| `PG_DATABASE` | `appdb` | Database name |
| `PG_USER` | `appuser` | Database user |
| `PG_PASSWORD` | (auto) | Password (auto-generated if empty) |
| `PG_STORAGE` | `8Gi` | Storage size |

### Connecting from Services
```
Host: postgresql.default.svc.cluster.local
Port: 5432
Database: appdb
```

### Getting the Password
```bash
kubectl get secret postgresql -o jsonpath="{.data.password}" | base64 -d
```
