#!/bin/bash
set -eu
ROOT=$(realpath "${1:?root containing rootfs}"); RUN=$(realpath "${2:?study directory}"); ARM=${3:?arm}; shift 3
case "$ARM" in 1_baseline|2_baseline) cpus=0-3;; 1_v3|2_v3) cpus=4-7;; *) echo bad-arm >&2;exit 2;; esac
log=$(mktemp "$RUN/runtime/$ARM/logs/$(date -u +%Y%m%dT%H%M%S)-XXXXXX")
{ printf 'timestamp=%s\n' "$(date -u +%FT%TZ)"; printf 'command:'; printf ' %q' "$@"; printf '\n'; } > "$log"
set +e
set -o pipefail
taskset -c "$cpus" unshare -Urn bwrap --die-with-parent --unshare-pid --ro-bind "$ROOT/rootfs" / --proc /proc --dev /dev --bind "$RUN/runtime/$ARM/tmp" /tmp --bind "$RUN/runtime/$ARM/home" /root --bind "$RUN/arms/$ARM" /app --clearenv --setenv PATH /opt/ngspice/bin:/usr/bin:/bin --setenv HOME /root --setenv OMP_NUM_THREADS 1 --chdir /app "$@" 2>&1 | tee -a "$log"
code=${PIPESTATUS[0]}; printf '\nexit=%s\n' "$code" >> "$log"; exit "$code"
