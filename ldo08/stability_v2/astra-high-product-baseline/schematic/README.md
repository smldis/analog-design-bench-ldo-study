# 0.8 V SKY130 regulator schematic

![Transistor-level schematic](LDO-0.8V-schematic.png)

[Original frozen benchmark](../circuit.spi) · [Independent results](../README.md)

This drawing covers the eight-pin ldo_ota5 benchmark DUT. GATE_DRIVE and GATE remain separate for testbench injection. A dot denotes a junction. Wires crossing without a dot are separate. See connections.csv for the ordered terminals and geometry. Xpass represents twelve parallel banks, each 640 µm total width and 128 fingers.

## Reproduce the PNG

Use Python 3.10+ and Pillow 10+ with Liberation Sans Bold or DejaVu Sans Bold installed. Set SCHEMATIC_FONT to a bold TTF path if needed. From the extracted folder, run the following in a POSIX shell.

```sh
PYTHONPATH="$PWD/scripts" python3 layout.py circuit.spi
```

The layout checks the frozen circuit hash and all device tokens. It calls the original Sheet.save connectivity validator, which reported 25 device records and 19 nets. The regenerated ldo.png matched the delivered drawing byte for byte in the original environment. Different font and Pillow versions may change rendering.

## Source and scope

GPT-6.3 Astra on low reasoning generated the layout with [smldis/analog-schematic](https://github.com/smldis/analog-schematic/tree/2dfeca024ec419b469b1e621f1f268a97ae43952). The bundled scripts/draft.py is unchanged. The layout makes an in-memory parser adjustment for sky130_fd_pr__res_generic_po, whose pinned continuous model declares exactly two terminals, r0 and r1. This preserves Xrc and Xr as drawn two-terminal components. The checker validates modeled wiring, not simulated behavior or layout extraction.

Frozen netlist SHA256 3895e775c23e84014e5d2d728ef2f8afffd8ab112aafa6bbd2019f17b615c640
