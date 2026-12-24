#!/bin/bash
set -euo pipefail
# Usage: run.sh ROOT CIRCUIT OUTPUT [--smoke]
HERE=$(cd "$(dirname "$0")/.." && pwd)
ROOT=$(realpath "${1:?root containing benchmark/ and rootfs/}")
CIRCUIT=$(realpath "${2:?candidate netlist}")
mkdir -p "${3:?output directory}"; OUT=$(realpath "$3"); shift 3
TASK="$ROOT/benchmark/tasks/sky130-ldo-ota5-robust-pvt-mc/tests"
test -f "$CIRCUIT"; test -f "$TASK/verify.py"
# Candidate and upstream sources are read-only; outputs are separate from v1.
STAGE=$(mktemp -d "$OUT/.stage-XXXXXX"); trap 'rm -rf "$STAGE"' EXIT
mkdir -p "$STAGE/app/variant" "$STAGE/app/upstream"; cp "$CIRCUIT" "$STAGE/app/circuit.spi"
unshare -Urn bwrap --die-with-parent --unshare-pid --ro-bind "$ROOT/rootfs" / --proc /proc --dev /dev --tmpfs /tmp --tmpfs /root --ro-bind "$STAGE/app" /app --ro-bind "$HERE" /app/variant --ro-bind "$TASK" /app/upstream --bind "$OUT" /logs --clearenv --setenv PATH /opt/ngspice/bin:/usr/bin:/bin --setenv HOME /root --setenv OMP_NUM_THREADS 1 --chdir /app /bin/bash -c 'printf "%s\n" "set num_threads=1" > /root/.spiceinit; exec /usr/bin/python3 /app/variant/stability_v2/verify.py "$@"' _ --upstream /app/upstream --design /app/circuit.spi --output /logs "$@"
