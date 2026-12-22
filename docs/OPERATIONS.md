# Optional cluster add-ons

Use a dedicated lab and check capacity first. These commands use external Helm repositories. Inspect helm search repo --versions and chart values, then select compatible releases with --version as appropriate. Install only the components you need. Pods that collect node logs or runtime events may require privileged permissions. Keep them separate from hospital namespaces.

~~~bash
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo add fluent https://fluent.github.io/helm-charts
helm repo add kyverno https://kyverno.github.io/kyverno/
helm repo add falcosecurity https://falcosecurity.github.io/charts
helm repo add argo https://argoproj.github.io/argo-helm
helm repo update
helm upgrade --install metrics prometheus-community/kube-prometheus-stack -n monitoring --create-namespace -f monitoring/values.yaml
helm upgrade --install loki grafana/loki -n monitoring -f monitoring/loki.yaml
helm upgrade --install logs fluent/fluent-bit -n monitoring -f monitoring/fluent-bit.yaml
helm upgrade --install kyverno kyverno/kyverno -n kyverno --create-namespace
kubectl apply -f security/kyverno.yaml
helm upgrade --install falco falcosecurity/falco -n falco --create-namespace -f security/falco-values.yaml
helm upgrade --install argocd argo/argo-cd -n argocd --create-namespace
helm upgrade --install rollouts argo/argo-rollouts -n argo-rollouts --create-namespace
~~~

Wait for each controller and CRDs before submitting dependent resources. Check kubectl get pods -n monitoring and kubectl get prometheusrules -n monitoring. Use kubectl -n monitoring port-forward svc/metrics-grafana 3000:80, then visit localhost:3000 using chart-managed admin credentials. Review namespace CPU, deployment availability and pod restarts. The supplied alert fires after five minutes of unavailable replicas. Configure Alertmanager receivers separately.

Add Loki as a Grafana data source with URL http://loki-gateway.monitoring.svc.cluster.local and query {job="fluentbit"}. This small single-replica logging lab uses ephemeral storage and no Loki authentication. Keep it isolated. Review log scope and redact data before ingestion. Do not use in multi-tenant clusters. Falco requires a compatible kernel and driver. Verify daemon readiness and inspect operational logs. The Kyverno example enforces container non-root settings for tier=app only.
