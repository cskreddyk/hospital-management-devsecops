#!/usr/bin/env bash
set -euo pipefail
: "${REPO:?ECR repository URL}" "${COSIGN_KEY:?private key path}"
tag="$REPO:$(git rev-parse --short=12 HEAD)-${BUILD_NUMBER:-$(date +%s)}"
export DOCKER_CONFIG=$(mktemp -d)
trap 'rm -rf "$DOCKER_CONFIG"' EXIT
aws ecr get-login-password --region ap-northeast-1 | docker login --username AWS --password-stdin "${REPO%%/*}"
docker build --platform linux/amd64 -t "$tag" .
mkdir -p reports
syft "$tag" -o spdx-json=reports/sbom.json
docker push "$tag"
digest=$(aws ecr describe-images --region ap-northeast-1 --repository-name hms --image-ids imageTag="${tag##*:}" --query 'imageDetails[0].imageDigest' --output text)
ref="$REPO@$digest"
cosign sign --yes --key "$COSIGN_KEY" "$ref"
cosign verify --key security/cosign.pub "$ref" >/dev/null
echo "$ref" >reports/image
