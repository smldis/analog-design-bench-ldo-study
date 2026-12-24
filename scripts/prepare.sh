#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
BENCH=https://github.com/Arcadia-1/analog-design-bench.git
COMMIT=d47cd153b915efa5ec6b524000bc15647c9b825f
TASK=sky130-ldo-ota5-robust-pvt-mc
IMAGE=ghcr.io/arcadia-1/analog-arena-sky130-tools@sha256:1a0a484b70f002c8ac0136d373d8063cdc28ee01f1b2fb0178cee79e44e74d1d
if [ ! -d benchmark/.git ]; then git clone "$BENCH" benchmark; fi
git -C benchmark checkout --detach "$COMMIT"
test "$(git -C benchmark rev-parse HEAD)" = "$COMMIT"
# Docker is only needed to obtain the pinned rootfs, not for the solver sandbox.
if [ ! -d rootfs/opt/ngspice ]; then
 docker pull --platform linux/amd64 "$IMAGE"
 cid=$(docker create --platform linux/amd64 "$IMAGE")
 trap 'docker rm "$cid" >/dev/null 2>&1 || true' EXIT
 mkdir -p rootfs
 docker export "$cid" | tar --no-same-owner --no-same-permissions -xf - -C rootfs
 docker rm "$cid" >/dev/null; trap - EXIT
fi
if [ ! -f v3.md ]; then curl -fL 'https://analog-design-bench.tokenzhang.com/skills/design-analog-circuits/v3.md' -o v3.md; fi
echo 'ef6758c25d4691f0e2e11cb48949088e87d3c1e626bd318749cc1d361596cb7c  v3.md' | sha256sum -c -
cp code/run-arm code/verify-arm .
mkdir -p repeats/{arms,runtime,verify} supplemental/area
cp code/run-repeat repeats/run-arm; cp code/verify-repeat repeats/verify-arm
cp code/area/{pcell_compare.py,netlist_geometry.py,verify-with-area} supplemental/area/
cp code/transient_metrics.py supplemental/
chmod +x run-arm verify-arm repeats/{run-arm,verify-arm} supplemental/area/verify-with-area
for a in baseline v3; do
 for pair in 1 2 3 4; do
  if [ "$pair" = 1 ]; then dest=arms/$a; runtime=arms_runtime/$a; else dest=repeats/arms/${pair}_$a; runtime=repeats/runtime/${pair}_$a; fi
  mkdir -p "$dest" "$runtime"/{home,tmp,logs}
  if [ ! -e "$dest/circuit.spi" ]; then cp -a "benchmark/tasks/$TASK/environment/starter/." "$dest/"; cp "benchmark/tasks/$TASK/instruction.md" "$dest/instruction.md"; fi
  if [ "$a" = v3 ]; then cp v3.md "$dest/SKILL.md"; fi
 done
done
python3 -m py_compile supplemental/area/{pcell_compare,netlist_geometry}.py
