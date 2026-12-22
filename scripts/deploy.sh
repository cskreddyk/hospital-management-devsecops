#!/usr/bin/env bash
set -euo pipefail
ns=${1:?namespace}
image=${2:?image digest}
[[ $ns =~ ^hms-(dev|qa|prod)$ && $image =~ ^[a-zA-Z0-9./_-]+@sha256:[0-9a-f]{64}$ ]] || exit 2
kubectl -n "$ns" get secret hms >/dev/null
helm upgrade --install hms helm/hms -n "$ns" --set-string image="$image" --atomic --wait-for-jobs --timeout 12m
