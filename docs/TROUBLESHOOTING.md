# Troubleshooting by symptom

| Symptom | First check | Next action |
|---|---|---|
| Cannot connect to Docker | docker info | Start the Linux engine and check WSL integration. |
| .env already exists | Inspect the filename locally | Reuse it. Regenerating keys can disconnect existing data volumes. |
| Port 8080 busy | docker compose ps | Stop the other demo or edit only the host port and smoke URL. |
| init exits 0 | docker compose logs init | Expected. Check the other services. |
| Database startup failure | docker compose logs postgres init | Verify original volume credentials and disk space. |
| Staff key rejected | Check the correct environment | Use only the value. Restart containers after changing injected settings. |
| Booking saved but no alert | docker compose logs worker rabbitmq appointments | Check broker health. Missed events are not replayed automatically. |
| Doctor list stale | Refresh after 15 seconds | Check Redis readiness. |
| Jenkins unavailable | cloud-init status and journalctl -u jenkins | Confirm package key, outbound network, SSM and local tunnel. |
| Unauthorized EKS request | aws sts get-caller-identity and kubectl config current-context | Check access entry and trusted CIDR. |
| PVC pending | kubectl describe pvc in the namespace | Check CSI identity, node AZ and StorageClass. WaitForFirstConsumer needs a scheduled pod. |
| Pod pending | kubectl describe pod | Check quota, requests, available nodes and volume topology. |
| ImagePullBackOff | Pod events | Check digest, ECR region and node pull role. |
| CrashLoopBackOff | kubectl logs POD --previous | Check ROLE, Secret references, broker and schema initialization. |
| OOMKilled | kubectl top pods | Check peak memory and requests before adjusting limits. |
| HPA unknown | kubectl top nodes | Confirm Metrics Server and CPU requests. |
| Failed rollout | helm history and kubectl get events | Check probes, init job and PDB. Follow ROLLBACK.md. |
| Argo analysis failure | Inspect AnalysisRun status | Verify DNS namespace, mesh policy and preview endpoints. |
| Destroy blocked | Review the named AWS dependency | Check ECR images, versioned buckets and load balancer interfaces. |

For Kubernetes commands add -n hms-dev or the applicable namespace. Keep credentials and logs private.
