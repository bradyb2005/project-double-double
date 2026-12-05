#!/usr/bin/env bash
# Builds the M3 release images, saves them as backend-m3.tar and frontend-m3.tar,
# and bundles them with docker-compose.yml and a README into double-double-m3.zip.
# Run from a clean checkout of the release tag:  ./build-release.sh [output-dir]
# With --sync-docs it only refreshes the copies in docs/milestone3 (no Docker needed).
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DOCS="$ROOT/docs/milestone3"

sync_docs() {
  mkdir -p "$DOCS/backend" "$DOCS/frontend" "$DOCS/data"
  cp "$ROOT/backend/Dockerfile"  "$DOCS/backend/Dockerfile"
  cp "$ROOT/frontend/Dockerfile" "$DOCS/frontend/Dockerfile"
  cp "$ROOT/frontend/nginx.conf" "$DOCS/frontend/nginx.conf"
  cp "$ROOT/backend/data/"*.json "$DOCS/data/"
  # Same compose file, with build contexts pointing back at the source folders.
  sed -e 's#build: \./backend#build: ../../backend#' \
      -e 's#build: \./frontend#build: ../../frontend#' \
      "$ROOT/docker-compose.yml" > "$DOCS/docker-compose.yml"
  echo "Synced docs/milestone3"
}

if [[ "${1:-}" == "--sync-docs" ]]; then
  sync_docs
  exit 0
fi

OUT="${1:-$ROOT/release}"
mkdir -p "$OUT"
cd "$ROOT"

if [[ -n "$(git status --porcelain)" ]]; then
  echo "Working tree has uncommitted changes; build from a clean checkout of the release tag." >&2
  exit 1
fi

echo "Building images for linux/amd64 from $(git rev-parse --short HEAD)"
# Plain single-platform images (no attestation manifests) load on any Docker setup.
BUILDX_NO_DEFAULT_ATTESTATIONS=1 docker compose build --pull

BUNDLE="$OUT/double-double-m3"
rm -rf "$BUNDLE" "$OUT/double-double-m3.zip"
mkdir -p "$BUNDLE"
docker save --platform linux/amd64 -o "$BUNDLE/backend-m3.tar"  double-double-backend:m3
docker save --platform linux/amd64 -o "$BUNDLE/frontend-m3.tar" double-double-frontend:m3
cp docker-compose.yml "$BUNDLE/docker-compose.yml"
cat > "$BUNDLE/README.txt" <<'TXT'
Project Double Double - Milestone 3 release

Requires Docker with Docker Compose v2 (Docker Desktop includes both).
From inside this folder, run:

  docker load -i backend-m3.tar
  docker load -i frontend-m3.tar
  docker compose up

Then open:
  Web app:   http://localhost:8080
  API docs:  http://localhost:8000/docs

Demo accounts (password for all: SecurePassword123!)
  Customer:          customer.test@example.com
  Restaurant owner:  restaurant.test@example.com
  Driver:            driver.test@example.com
  Admin:             admin.test@example.com

Stop with Ctrl+C. "docker compose down -v" resets the demo data.
Demo scenarios and full notes: docs/milestone3/README.md in the repository.
TXT

# One download for the Teaching Team: the folder above, zipped.
(cd "$OUT" && zip -r -q double-double-m3.zip double-double-m3)
# The tars also go on the release on their own, for the links in the Canvas PDF.
cp "$BUNDLE/backend-m3.tar" "$BUNDLE/frontend-m3.tar" "$OUT/"

ls -lh "$OUT"
echo "Upload double-double-m3.zip, backend-m3.tar and frontend-m3.tar to the GitHub release."
