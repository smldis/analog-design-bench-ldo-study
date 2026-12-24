# Schematic of the passing 0.8 V LDO

![Transistor-level schematic](ldo08-stability-v2-schematic.svg)

- Frozen netlist: [circuit.spi](circuit.spi), SHA256 `95e4617642580e618c2585dcd083107fd419163eb5f034fdb3b721cfa772d516`.
- Sol 6.2 Medium produced this drawing using [smldis/analog-schematic at commit 2dfeca0](https://github.com/smldis/analog-schematic/tree/2dfeca024ec419b469b1e621f1f268a97ae43952).
- The original toolkit validated all 20 netlist instances, 15 nets, eight ports and bulk/substrate connections. The SVG is the same checked geometry recorded as vector primitives; both PNG and SVG renders were visually inspected.
- Connectivity validation does not assert component sizing or performance. The source netlist independently passed 10/10 electrical gates with 77/77 monotonic dual-injection loop cases. A subsequent engineering review found that the compensation island's common-mode bias depends on off-device leakage; see the [supplemental bias robustness diagnostic](../../DISCUSSION.md#post-signoff-review-compensation-island-common-mode-bias). The frozen verifier result is unchanged.

## Reproduce

From the repository root, clone or check out the pinned skill and install its documented Pillow dependency. Then put its `scripts` directory on PYTHONPATH and run the preserved layout script, from this candidate directory.

```sh
git clone https://github.com/smldis/analog-schematic.git analog-schematic
git -C analog-schematic checkout 2dfeca024ec419b469b1e621f1f268a97ae43952
PYTHONPATH="$PWD/analog-schematic/scripts" python3 ldo08/stability_v2/results/2_baseline/layout.py
```

The layout calls the toolkit's unchanged connectivity checker before saving PNG or SVG.
