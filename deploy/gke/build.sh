#!/usr/bin/env bash
set -euo pipefail
out=${1:?Provide an output directory for build evidence}
mkdir -p "$out"
out=$(cd "$out" && pwd)
registry=asia-southeast1-docker.pkg.dev/seminar01-515622/smarttools-seminar
checkout=$(cd "$(dirname "$0")/../../projects/e-commerce" && pwd)
tag="$(git -C "$checkout" rev-parse --short HEAD)-$(date -u +%Y%m%d%H%M%S)"
export DOCKER_HOST
DOCKER_HOST=$(docker context inspect --format '{{.Endpoints.docker.Host}}')
export DOCKER_CONFIG
DOCKER_CONFIG=$(mktemp -d)
trap 'rm -rf "$DOCKER_CONFIG"' EXIT
ln -s "$HOME/.docker/cli-plugins" "$DOCKER_CONFIG/cli-plugins"
gcloud auth print-access-token | docker login -u oauth2accesstoken --password-stdin "${registry%%/*}" >/dev/null
cd "$checkout"
build() {
  local name=$1 context=$2
  shift 2
  local dockerfile="$context/Dockerfile"
  if [[ "$name" != postgres ]]; then
    dockerfile="$DOCKER_CONFIG/$name.Dockerfile"
    python3 - "$context/Dockerfile" "$dockerfile" <<'PY_DOCKER'
from pathlib import Path
import sys
source, target = map(Path, sys.argv[1:])
lines = source.read_text().replace("FROM golang:", "FROM --platform=$BUILDPLATFORM golang:", 1)
lines = lines.replace(" AS builder\n", " AS builder\nARG TARGETARCH\n", 1)
target.write_text(lines.replace("CGO_ENABLED=0 ", "CGO_ENABLED=0 GOARCH=$TARGETARCH "))
PY_DOCKER
  fi
  docker buildx build --file "$dockerfile" --platform linux/amd64 --tag "$registry/$name:$tag" --push \
    --metadata-file "$out/$name.json" "$@" "$context" >"$out/$name.log" 2>&1
  printf 'Built and pushed %s\n' "$name"
}
for group in 'user product order' 'payment inventory promotion' 'notification growth storefront'; do
  pids=()
  for name in $group; do
    build "$name" . --build-arg "SERVICE=$name" &
    pids+=("$!")
  done
  failed=0
  for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
  ((failed == 0)) || exit 1
done
build dashboard dashboard
build postgres database
python3 - "$out" "$registry" <<'PY'
import json, pathlib, sys
out, registry = pathlib.Path(sys.argv[1]), sys.argv[2]
images = {
    file.stem: f"{registry}/{file.stem}@{json.loads(file.read_text())['containerimage.digest']}"
    for file in out.glob("*.json") if file.name != "images.json"
}
(out / "images.json").write_text(json.dumps(images, indent=2) + "\n")
PY
