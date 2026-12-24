#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
a=${1:?usage: scripts/replay.sh baseline|v3|2_baseline|2_v3|3_baseline|3_v3|4_baseline|4_v3}
test -f "results/$a/circuit.spi"; test -f rootfs/opt/ngspice/bin/ngspice
case "$a" in baseline|v3) dst="arms/$a/circuit.spi";; *) dst="repeats/arms/$a/circuit.spi";; esac
# Preserve any working candidate rather than overwriting it without an explicit request.
if [ -f "$dst" ]; then cp "$dst" "$dst.before-replay.$(date -u +%Y%m%dT%H%M%SZ)"; fi
cp "results/$a/circuit.spi" "$dst"
sha256sum "$dst"
set +e
./supplemental/area/verify-with-area "$a"; rc=$?
set -e
# A nonzero status is a valid failed benchmark score, not necessarily execution failure.
exit "$rc"
