#!/bin/sh
# Update the lab: pulls the new base image and reinstalls packages (CalculiX, Gmsh, Python...).
# Sculta does NOT move by itself: to upgrade, pass a reviewed commit or tag:  ./update.sh <commit-or-tag>
set -eu
DIR=$(cd "$(dirname "$0")" && pwd)
REF=${1:-}
ARGS=""; [ -n "$REF" ] && ARGS="--build-arg SCULTA_REF=$REF"
podman build --pull=always --no-cache $ARGS -t 3dlab:latest -f "$DIR/Containerfile" "$DIR"
podman image prune -f >/dev/null
echo "--- versions:"
"$DIR/lab" sh -c 'sculta --version; ccx -v 2>&1 | head -2; gmsh --version; python3 -c "import numpy,scipy,trimesh,cv2;print(\"numpy\",numpy.__version__,\"scipy\",scipy.__version__,\"trimesh\",trimesh.__version__,\"opencv\",cv2.__version__)"'
