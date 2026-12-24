# Schematic of the passing baseline #1 feedback-assisted LDO

![Transistor-level schematic](ldo08-v2-baseline-round7-schematic.svg)

[High-resolution PNG](ldo08-v2-baseline-round7-schematic.png)

- Frozen netlist: [circuit.spi](circuit.spi), SHA256 `312830e50ffbb0eacef9fbff14c3fb07ce053d014c7dca6e90f22b0de5ab1f2a`.
- Sol Medium used [smldis/analog-schematic, commit 2dfeca0](https://github.com/smldis/analog-schematic/tree/2dfeca024ec419b469b1e621f1f268a97ae43952) and the approved amplifier-datasheet visual reference.
- Original, unchanged skill connectivity validation passed for 63 instances, 21 nets, eight ports and bulk/substrate connections. The 34 identical PMOS pass devices are grouped into one symbol; 30 device symbols are shown. Both PNG (4500 × 2340) and SVG were visually inspected.
- The DUT's GATE and GATE_DRIVE ports are deliberately separate for testbench loop injection. The physical compensation has a DC path through Rm1/Rm2 and a separately biased shunt. Connectivity validation is not a physical-layout or reliability check.
- The frozen circuit independently passed 10/10 gates in feedback-assisted round 7, not the blind run.

## Reproduce

From this candidate directory, with Pillow and Liberation Sans or a compatible font installed:

```sh
PYTHONDONTWRITEBYTECODE=1 python layout.py
```

The unmodified drafting primitive, layout and vector recorder are included. They recreate the PNG and SVG from the exact published candidate.