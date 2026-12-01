#!/bin/sh
set -eu
here=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
images=${1:?Path to build images.json}
rendered=${2:?Directory for rendered manifests}
rabbit=docker.io/library/rabbitmq@sha256:606d8c0d6b3c18d1da9afc53bc7cdb2a8d5486df91b5a9830e9e07626c9ae281
kube=$here/kube.sh

python3 "$here/render.py" "$images" "$rabbit" "$rendered"
"$kube" apply -k "$rendered/namespace"
python3 "$here/bootstrap.py" secrets
"$kube" apply --dry-run=server -k "$rendered/platform"
"$kube" apply -k "$rendered/platform"
for name in postgres rabbitmq; do
  "$kube" rollout status "statefulset/$name" --timeout=420s
done
"$kube" apply --dry-run=server -k "$rendered/migration"
"$kube" apply -k "$rendered/migration"
"$kube" wait --for=condition=complete job/database-migrations --timeout=420s
python3 "$here/bootstrap.py" db-roles
"$kube" apply --dry-run=server -k "$rendered/apps"
"$kube" apply -k "$rendered/apps"
"$kube" wait --for=condition=available deployments --all --timeout=420s
"$kube" get pods,svc,pvc,job -o wide
