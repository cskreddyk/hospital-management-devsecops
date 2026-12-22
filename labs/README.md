# Independent exercises

Use an expendable cluster. Inspect kubectl config current-context first. Run kubectl create namespace hms-labs. Apply one file at a time. For namespaced resources use kubectl -n hms-labs apply -f labs/FILE.yaml and delete that same file when finished.

1. scheduling.yaml combines a Pod, init container, sidecar, shared emptyDir, toleration, preferred affinity and topology spread. Read kubectl -n hms-labs logs schedule-demo -c main and describe the Pod. A toleration permits placement without forcing it.
2. daemonset.yaml schedules a sample reporting container per eligible node. Compare desired and ready counts with kubectl -n hms-labs get ds. Contrast with a Deployment's ReplicaSet, visible with kubectl -n hms-dev get rs.
3. Apply crd.yaml at cluster scope. Wait for Established, apply ward.yaml in hms-labs and run kubectl -n hms-labs get wards. The API validates a positive bed count. A CRD alone has no reconciliation loop. Compare with the Argo Rollouts operator, where changing a Rollout changes ReplicaSets. Delete the Ward first. Remove the CRD only if this cluster is disposable.
4. Install VPA separately and apply vpa.yaml in hms-dev. Inspect kubectl -n hms-dev describe vpa patients after it collects history. Recommendations are advisory. Install KEDA separately and apply keda.yaml in hms-dev to see scheduled worker scaling. Do not attach multiple HPAs to one target.
5. ingress.yaml and gateway.yaml are alternative routing exercises. Use compatible controllers in an isolated environment. Replace the dummy hostname and use a test certificate for Ingress. The HTTP Gateway is for a private exercise only. Configure a narrowly scoped gateway-to-web ingress policy matching actual gateway pod labels. Some controllers provision billable load balancers. Inspect the routes without applying if unsure.
6. For a rollout failure drill, use a disposable direct dev overlay. Change patients to a nonexistent tag in a private test repository, observe rollout status and events, then use the direct rollback in docs/ROLLBACK.md. Verify the old pods continued to serve.
7. On a separate self-managed practice cluster, inspect control plane static pods, create an etcd snapshot using your distribution's documented procedure, and rehearse restoration on an isolated clone. EKS manages its control plane. Review API removals and add-on compatibility before an upgrade, upgrade one supported minor at a time and check workloads after replacing nodes.

Remove the lab namespace once finished. Namespaces do not remove cluster-scoped CRDs or infrastructure.
