#!/usr/bin/env bash
# CI for this repo. Every test suite runs in Docker.
#
# Any folder with a Dockerfile.test is a suite. This script finds them
# all, builds each image, and runs it. A new project joins CI by adding
# its own Dockerfile.test and tests, with no change to this script.
#
# Cleanup: containers run with --rm, and every image built here is
# deleted when the script exits, pass or fail. Nothing is left behind
# to eat disk or usage, locally or on a runner.
#
# Run it anywhere Docker runs: bash scripts/ci.sh
# GitHub Actions only calls this script. The CI definition lives here
# and in the Dockerfiles, not in the workflow file.
set -euo pipefail

cd "$(dirname "$0")/.."

tags=()
cleanup() {
  for tag in "${tags[@]:-}"; do
    [ -n "$tag" ] || continue
    if [ "${CI_DRY_RUN:-}" = "1" ]; then
      echo "docker rmi -f ${tag}"
    else
      docker rmi -f "$tag" >/dev/null 2>&1 || true
    fi
  done
}
trap cleanup EXIT

found=0
while IFS= read -r dockerfile; do
  found=1
  context="$(dirname "$dockerfile")"
  name="$(echo "${context#./}" | tr '/_' '--')"
  tag="python-uno-ci-${name}"
  tags+=("$tag")
  echo "== ${context} =="
  if [ "${CI_DRY_RUN:-}" = "1" ]; then
    echo "docker build -f ${dockerfile} -t ${tag} ${context}"
    echo "docker run --rm ${tag}"
  else
    docker build -f "$dockerfile" -t "$tag" "$context"
    docker run --rm "$tag"
  fi
done <<EOF
$(find . -name Dockerfile.test -not -path './.git/*' | sort)
EOF

if [ "$found" = "0" ]; then
  echo "No Dockerfile.test found. Nothing ran." >&2
  exit 1
fi
