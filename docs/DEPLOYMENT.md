# Releases

## Jenkins and Helm

Initialize a private repository with git init -b main, review git status --ignored and git diff --cached before committing and push to your own private origin. Protect main with reviews. Install Pipeline, Git, Credentials Binding and SonarQube Scanner plugins. Set up an isolated Jenkins agent with label hms-build. For a short training session you can attach your laptop as a temporary inbound agent over the SSM tunnel with WebSocket enabled. In Manage Jenkins → Nodes create a permanent node with one executor, a dedicated workspace and the label above. Use the Jenkins-generated launch instructions with the local tunnel URL. Run it under a separate OS account. Allow trusted commits only. Docker access can grant host control.

Install the workstation tools on the agent plus sonar-scanner and a Python virtual environment containing api/requirements.txt and PyYAML. Put its bin directory on the agent PATH. Set REPO to the ECR URL and AWS_REGION to ap-northeast-1. Use temporary AWS identity, ECR pull/push access for the specific repository and EKS access limited to QA and prod namespaces. Have the admin create namespaces and matching secrets as in INSTALLATION, with distinct credentials. The Helm chart includes an observer Role and RoleBinding. If the deployer cannot manage those resources, have an administrator manage them separately and remove them from the chart before release. Never use an admin kubeconfig on a shared build agent.

Configure SonarQube server hms-sonar, project hms and an authenticated webhook to the Jenkins /sonarqube-webhook/ endpoint through private connectivity. A loopback tunnel alone will not expose this endpoint to a remote server. Create Jenkins credentials hms-signing-key (secret file), hms-signing-password (secret text) and hms-reviewed-evidence (secret file per security/README.md). Configure the hms-reviewers group. Create a Pipeline from SCM pointing at Jenkinsfile. Check the console for tests, quality gate, external approval, inventory, signature, QA rollout and promotion. Smoke-test QA through a port-forward before approving. Helm --atomic rolls back a failed upgrade and removes a failed first install. It does not reverse data changes.

## Kustomize and Argo CD alternative

Use a fresh dev namespace without a Helm release. Replace the hms:local image using the following in k8s/dev/kustomization.yaml. Replace both example fields, keeping the sha256 prefix. Create the namespace, Secret and StorageClass separately first.

~~~yaml
images:
- name: hms
  newName: ACCOUNT.dkr.ecr.ap-northeast-1.amazonaws.com/hms
  digest: sha256:REPLACE_WITH_64_HEX_DIGITS
~~~

Run kubectl kustomize k8s/dev and kubectl apply --dry-run=server -k k8s/dev. For direct management run kubectl apply -k k8s/dev. For GitOps, commit the overlay, install Argo CD, register the private repository using read-only access, change gitops/application.yaml repoURL and apply it in the argocd namespace. Restrict the project to this repo and destination before team use. When the image changes, give the immutable init Job a new versioned name or delete the completed Job before sync. Keep the old release available for rollback. Never let two controllers own the same Deployment.

## Strategies in an isolated dev exercise

1. RollingUpdate is the base strategy. Check kubectl -n hms-dev rollout status deployment/patients and kubectl -n hms-dev rollout history deployment/patients. In a directly managed lab set a second reviewed image with kubectl -n hms-dev set image deployment/patients patients=IMAGE_DIGEST. Pause and resume using kubectl rollout pause and kubectl rollout resume with the same namespace and deployment.
2. Recreate causes downtime. In a disposable direct deployment run the command below before changing the image. Reapply the base overlay afterward.
~~~bash
kubectl -n hms-dev patch deployment patients --type=merge -p '{"spec":{"strategy":{"type":"Recreate","rollingUpdate":null}}}'
~~~
3. For progressive delivery install Argo Rollouts and its kubectl plugin, Istio with sidecar injection, and the dev services first. Enable injection in a separate lab copy of hms-dev before deploying. Ensure the CNI supports mesh interception and allow required Istio control-plane egress on 15012 and 15017 plus DNS. Configure Istio CNI if Pod Security prevents init containers. Check proxy readiness before applying strict mTLS. Mesh the rollout controller or exempt its readiness path before strict mode. The default NetworkPolicies are for the non-mesh stack. Test these changes before enabling the mesh.
4. Replace hms:local in rollouts/blueGreen.yaml and canary.yaml with the initial immutable image. Apply in hms-dev. These are parallel web exercises. Route blue-green clients to desk-bluegreen-stable, preview to desk-bluegreen-preview and mesh canary clients to desk-canary. An ordinary web port-forward still goes to the original Deployment. Canary uses Istio weights, polls preview readiness three times and pauses at 50 percent. A failed analysis aborts promotion. The readiness check covers the gateway process only. Check a synthetic booking too.
~~~bash
kubectl -n hms-dev apply -f rollouts/access.yaml
kubectl -n hms-dev apply -f rollouts/blueGreen.yaml
kubectl -n hms-dev apply -f rollouts/canary.yaml
kubectl argo rollouts set image desk-canary web=NEW_IMAGE_DIGEST -n hms-dev
kubectl argo rollouts get rollout desk-canary -n hms-dev --watch
kubectl argo rollouts promote desk-canary -n hms-dev
~~~
Repeat with desk-bluegreen for preview and manual promotion. For A/B apply rollouts/ab.yaml, use the desk-bluegreen mesh hostname and send x-demo with value preview to select the preview. Remove that VirtualService before applying shadow.yaml. Shadow mirrors only synthetic GET /health. Do not mirror writes. Test with a mesh client bearing tier=app in the lab. The access.yaml policy permits preview gateways to reach the domain services.
