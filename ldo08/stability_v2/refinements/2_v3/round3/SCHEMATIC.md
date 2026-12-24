# Schematic of the passing V3 feedback-assisted LDO

![Transistor-level schematic](ldo08-v2-v3-round3-schematic.svg)

- Frozen netlist: [circuit.spi](circuit.spi), SHA256 `eda5679e886e4b4969c5cd060174cc696d03209a9a9a60fffb5979281fd3429f`.
- Sol Medium used [smldis/analog-schematic, commit 2dfeca0](https://github.com/smldis/analog-schematic/tree/2dfeca024ec419b469b1e621f1f268a97ae43952) and the approved amplifier-datasheet visual reference.
- Unchanged toolkit connectivity validation passed for 63 instances, 28 nets and eight ports including bulk connections. The 12 identical PMOS pass fingers are grouped into one symbol. Both PNG and SVG were visually inspected.
- The local copy of `draft.py` has a narrow parser exception for the physical two-terminal SKY130 `res_generic_po` model; the original skill repository is unchanged. The layout and vector recorder use the same validated geometry.
- Connectivity validation does not assert device sizing or performance. The source netlist independently passed 10/10 gates in feedback-assisted round 3, not the blind run.

## Reproduce

From this candidate directory, with Pillow and Liberation Sans or a compatible font installed:

```sh
PYTHONDONTWRITEBYTECODE=1 python layout.py
```

Recreates the PNG and SVG from the exact published candidate. Source and validation tools are included.
