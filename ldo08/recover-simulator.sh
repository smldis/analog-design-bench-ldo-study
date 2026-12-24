#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
BENCH=https://github.com/Arcadia-1/analog-design-bench.git
COMMIT=d47cd153b915efa5ec6b524000bc15647c9b825f
if [ ! -d benchmark/.git ]; then
 mkdir -p benchmark; git -C benchmark init -q
 git -C benchmark fetch --depth 1 "$BENCH" "$COMMIT"
 git -C benchmark checkout --detach FETCH_HEAD
fi
test "$(git -C benchmark rev-parse HEAD)" = "$COMMIT"
if [ ! -f v3.md ]; then curl -fL 'https://analog-design-bench.tokenzhang.com/skills/design-analog-circuits/v3.md' -o v3.md; fi
echo 'ef6758c25d4691f0e2e11cb48949088e87d3c1e626bd318749cc1d361596cb7c  v3.md' | sha256sum -c -
if [ ! -x rootfs/opt/ngspice/bin/ngspice ]; then
 mkdir -p blobs rootfs
 python3 -u code/fetch_image.py
 python3 - <<'PY'
from pathlib import Path
import hashlib,json,subprocess
root=Path("rootfs"); raw=Path("image_manifest.json").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="1a0a484b70f002c8ac0136d373d8063cdc28ee01f1b2fb0178cee79e44e74d1d"
for layer in json.loads(raw)["layers"]:
 p=Path("blobs")/layer["digest"].split(":")[1]
 assert hashlib.file_digest(p.open("rb"),"sha256").hexdigest()==layer["digest"].split(":")[1]
 subprocess.run(["tar","-xf",str(p),"--no-same-owner","--no-same-permissions","--exclude=dev/*","-C",str(root)],check=True)
PY
fi
mkdir -p rootfs/{app,logs,tests,proc,dev,tmp,root}
test -x rootfs/opt/ngspice/bin/ngspice
