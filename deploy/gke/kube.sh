#!/bin/sh
set -eu
project=seminar01-515622
kube_dir=$(mktemp -d)
trap 'rm -rf "$kube_dir"' EXIT
trap 'exit 143' TERM
trap 'exit 130' INT
export KUBECONFIG=$kube_dir/config
endpoint=$(gcloud container clusters describe smarttools-seminar --project="$project" --location=asia-southeast1-a \
  --format='value(controlPlaneEndpointsConfig.dnsEndpointConfig.endpoint)')
test -n "$endpoint"
kubectl config set-cluster smarttools --server="https://$endpoint" >/dev/null
gcloud auth print-access-token | python3 -c '
import os, pathlib, sys
token = sys.stdin.read().strip()
if not token:
    raise SystemExit("gcloud supplied no token")
path = pathlib.Path(os.environ["KUBECONFIG"])
os.chmod(path, 0o600)
raw = path.read_text()
users = "users:\n- name: current\n  user:\n    token: " + token + "\n"
path.write_text(raw.replace("users: null\n", "").replace("users: []\n", "") + users)
'
kubectl config set-context smarttools --cluster=smarttools --user=current --namespace=smarttools >/dev/null
kubectl config use-context smarttools >/dev/null
kubectl "$@"
