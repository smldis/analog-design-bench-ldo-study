# SKY130 ldo_ota5 schematic verification

The 3640 × 1980 PNG passed the [analog-schematic](https://github.com/smldis/analog-schematic) Sheet.save geometry check. The final render was visually reviewed at reduced scale for label clearance, wire crossings, gate orientation, junctions and margins. An initial missing connection between the two PMOS gate bars was fixed with an explicit vertex on net a. The final rendering separates Xdi from GATE and raises Xff and Xb labels above their plates.

## Reproduce

From this directory with Python 3.10+ and Pillow >=10 (13.0.0 used), run the following command. Supply the original frozen file as the argument if moved.

    PYTHONPATH="$PWD/scripts" python3 layout.py circuit.spi

Expected output is “verified ldo.png 25 19”. Font availability may change pixel hashes.

- Input SHA-256 3895e775c23e84014e5d2d728ef2f8afffd8ab112aafa6bbd2019f17b615c640
- Output SHA-256 baa0efadc102e143a477ef62be84aed6d982eb66a32da983084586b44b3147fa
- Local scripts/draft.py SHA-256 01afd5455038c676bbc1d0467e0b439cb1fc986744b161aff817bcab60e45f93

## Scope

All 25 instance records match the original ordered terminals, model names and parameter tokens. There are 18 MOS records, five capacitors and two resistors. Xpass represents m=12, each bank with nf=128. All eight ports are present once (vin, vout, vss, vref, ibias, fb, gate_drive, gate). The 19 nets include distinct gate_drive (Xr end 2, Xdi drain and gate, Xsink drain) and gate (Xpass gate). Dots mark connected crossings. Source ties are drawn locally and separate body ties are labeled VSS.

The local layout adapter changes only the in-memory parser's expected terminal count for sky130_fd_pr__res_generic_po. The pinned model has the declaration “.subckt sky130_fd_pr__res_generic_po r0 r1 mult=1” in /opt/sky130/continuous/models_resistors.spice line 261. Xrc and Xr have no third terminal. No substrate connection was synthesized. The original drawing and connectivity routines remain in use. The drawing subclass retains X prefixes and adjusts horizontal capacitor label clearance.

This checks schematic connectivity and source identity. It does not establish physical layout equivalence, validate dimensions electrically or certify performance. No simulation was run for this documentation step.
