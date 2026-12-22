#!/usr/bin/env bash
set -euo pipefail
ns=${1:?namespace}
rev=${2:?revision}
[[ $ns =~ ^hms-(dev|qa|prod)$ && $rev =~ ^[0-9]+$ ]]
helm rollback hms "$rev" -n "$ns" --wait --wait-for-jobs --timeout 12m
