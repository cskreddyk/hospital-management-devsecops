# Recover a release

First record the namespace, image digest, migration status and failed events. Stop promotion. Keep the last known good image available. Use only the recovery method for the controller that owns the workload.

- Helm — inspect helm history hms -n hms-dev, then run bash scripts/rollback.sh hms-dev 1 with the healthy revision number. A failed helm upgrade --atomic uses the previous release automatically. Check helm status hms -n hms-dev.
- Direct Kubernetes — run kubectl -n hms-dev rollout history deployment/patients, then kubectl -n hms-dev rollout undo deployment/patients --to-revision=1 and kubectl -n hms-dev rollout status deployment/patients. Resume a paused rollout first. A progress deadline reports failure. It does not initiate an undo.
- Argo Rollouts — run kubectl argo rollouts abort desk-canary -n hms-dev and restore the known-good image in the desired spec. For a previous revision use kubectl argo rollouts undo desk-canary -n hms-dev. Inspect weights and stable endpoints. Substitute desk-bluegreen for blue-green.
- Argo CD — revert the release commit in a branch, review, merge and observe sync. An imperative undo alone can be overwritten by self-healing.

Run scripts/smoke.py using the corresponding environment key and loopback port-forward. Confirm that a new notification arrives. Check dashboard events before opening traffic.

## Backups

For a local practice restore use Bash. This creates a separate scratch database. Use an unused name. Keep dumps private.

~~~bash
umask 077
docker compose exec -T postgres pg_dump -U hms -Fc hms > demo.dump
docker compose exec -T postgres createdb -U hms restore_demo
docker compose exec -T postgres pg_restore -U hms --exit-on-error -d restore_demo < demo.dump
docker compose exec -T postgres psql -U hms -d restore_demo -c 'select domain,count(*) from entries group by domain;'
~~~

On EKS apply kubectl -n hms-dev apply -f backup/postgres.yaml. Trigger kubectl -n hms-dev create job --from=cronjob/pgdump dump-check and check its logs and exit status. The daily archive is on a separate retained EBS claim with approximately seven days of history. Schedule off-cluster encrypted copies independently. Mount the backup claim in a temporary recovery pod in its AZ and use pg_restore into a clean database. Never restore over the source. Compare counts and sample records before switching clients.

For the optional cluster backup, configure Velero with a dedicated private encrypted backup bucket, restricted AWS identity and an EBS volume snapshot location. Confirm velero backup-location get reports Available. Apply kubectl -n velero apply -f backup/velero.yaml. Run velero backup create hms-check --from-schedule hospital-nightly --wait. Inspect velero backup describe hms-check --details before testing velero restore create --from-backup hms-check --namespace-mappings hms-dev:hms-recovery. Isolate the recovery namespace to prevent duplicate events. A snapshot alone cannot guarantee database consistency. Use an independent backup encryption key that survives cluster destruction.
