# From an empty AWS sandbox

The laptop route in README is sufficient to test the UI. The following optional tasks create charged resources only after you run apply. Use Bash or Ubuntu WSL for these examples and run from the project root. Use an isolated AWS account and a temporary AWS IAM Identity Center session with authorized infrastructure permissions. Never paste secrets into Git or a chat.

## Workstation

Install AWS CLI v2, Session Manager plugin, Terraform 1.10 or newer, kubectl matching the intended Kubernetes minor, Helm 3, Git, Docker, Python 3.12, Syft and Cosign. Use official distribution packages and verify signatures. Check aws --version, terraform version, helm version, kubectl version --client and docker info. Use a sandbox profile you configure locally.

~~~bash
aws configure sso --profile hms-lab
export AWS_PROFILE=hms-lab AWS_REGION=ap-northeast-1
aws sso login
aws sts get-caller-identity
terraform -chdir=terraform/bootstrap init
terraform -chdir=terraform/bootstrap validate
terraform -chdir=terraform/bootstrap plan -out=bootstrap.plan
~~~

Review the account, network ranges, costs and state protection. Bootstrap state stays local. Keep an encrypted copy outside Git. If you choose to provision it, run the next commands.

~~~bash
terraform -chdir=terraform/bootstrap apply bootstrap.plan
ID=$(terraform -chdir=terraform/bootstrap output -raw instance_id)
BUCKET=$(terraform -chdir=terraform/bootstrap output -raw bucket)
aws ssm start-session --target "$ID" --document-name AWS-StartPortForwardingSession --parameters '{"portNumber":["8080"],"localPortNumber":["18080"]}'
~~~

Leave the tunnel open. Wait for cloud-init. In the EC2 console use Connect → Session Manager, then run sudo cloud-init status --wait and sudo systemctl status jenkins. Follow Jenkins' first-run unlock instructions locally at http://127.0.0.1:18080. Create an administrator and turn off anonymous access. No SSH key or public Jenkins port is needed. The server uses a public IPv4 for outbound updates with no ingress rules. It has only the SSM managed role. Do not give the controller a build role. Keep its built-in executors at zero.

## EKS

Choose an available standard-support Kubernetes minor in the Tokyo EKS console. Confirm the two configured AZs and instance sizes are available to your account. Use your workstation's trusted public IPv4 with /32. The endpoint supports private routing and restricts public access to that address. A separate build agent outside that network needs private connectivity or the same trusted egress. The controller VPC has no peering to EKS.

~~~bash
read -rp 'Trusted IPv4/32: ' TF_VAR_admin_cidr
read -rp 'Supported Kubernetes minor (major.minor): ' TF_VAR_kubernetes_version
export TF_VAR_admin_cidr TF_VAR_kubernetes_version
terraform -chdir=terraform/eks init -backend-config="bucket=$BUCKET"
terraform -chdir=terraform/eks validate
terraform -chdir=terraform/eks plan -out=eks.plan
~~~

Review before continuing. This plan includes a NAT gateway and two private worker nodes. The caller gets cluster administration through the module. Use a stable sandbox provisioning role. Keep access separate from CI.

~~~bash
terraform -chdir=terraform/eks apply eks.plan
aws eks update-kubeconfig --name hms --region ap-northeast-1
kubectl config current-context
kubectl get nodes
kubectl get pods -n kube-system
kubectl apply -f k8s/storage.yaml
export REPO=$(terraform -chdir=terraform/eks output -raw repository)
~~~

Wait for Ready nodes and EBS CSI and Pod Identity pods. Install the compatible Metrics Server add-on from the EKS console and check kubectl top nodes. Confirm the CNI network policy agent is active. If Terraform reports unsupported versions, compare provider/module requirements with the chosen EKS release before changing any pins.

## First private deployment

Generate a fresh .env for each environment in a separate secure working directory. The following uses a single dev file created with python3 scripts/init.py. Keep the file with its environment, never reuse it in QA or production. The project expects a Secret named hms with the four generated keys. An external secret manager can populate that same Secret.

~~~bash
kubectl apply -f k8s/dev/namespace.yaml
kubectl -n hms-dev create secret generic hms --from-env-file=.env
helm lint helm/hms
helm template hms helm/hms -n hms-dev | kubectl apply --dry-run=server -n hms-dev -f -
~~~

Build a reviewed commit. For signing use a disposable lab signing identity kept outside Git. Generate the pair outside this directory using cosign generate-key-pair, store the private key securely and copy only cosign.pub to security/cosign.pub. Review Cosign transparency log behavior before signing. The publishing script expects an authenticated AWS session, repository URL, Git checkout and Cosign key. It uses Docker's native amd64 build or emulation.

~~~bash
export COSIGN_KEY="$HOME/hms-signing/cosign.key"
bash scripts/publish.sh
bash scripts/deploy.sh hms-dev "$(cat reports/image)"
kubectl -n hms-dev get pods,svc,pvc,jobs,hpa
kubectl -n hms-dev port-forward svc/web 8080:8000
~~~

Stop the local Compose stack first to free port 8080. Sign in using the dev key, then run the same smoke test as the local guide. No public load balancer is required. Use the release guide for CI.

## References

- https://www.jenkins.io/doc/book/installing/linux/
- https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html
- https://registry.terraform.io/modules/terraform-aws-modules/eks/aws/20.37.2
- https://docs.aws.amazon.com/eks/latest/userguide/ebs-csi.html
- https://docs.aws.amazon.com/eks/latest/userguide/network-policies.html
