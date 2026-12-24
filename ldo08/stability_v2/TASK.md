# LDO challenge: 0.8 V, 90 dB, monotonic loop gain and large-signal line transient

Independent noncommercial variation of the Arcadia-1 / Analog Design Bench SKY130 LDO task by Jing Wang. This protocol starts fresh independent designs.

Implement a PMOS-pass regulator in `circuit.spi`, with the same subcircuit pin order:

```spice
.subckt ldo_ota5 vin vout vss vref ibias fb gate_drive gate
...
.ends ldo_ota5
```

The external feedback divider is 300 kΩ top / 600 kΩ bottom, VREF is 0.533333333333 V, nominal output is 0.8 V, and external bias current is 50 µA. The bench connects `gate_drive` and `gate` using the injection voltage source; do not short them internally. Use physical SKY130 1.8 V MOS wrappers (standard, LVT or PMOS HVT) and physical continuous-library resistors or MIM capacitors. No behavioral/ideal components inside the DUT, high-voltage MOSFETs, or model edits. Local subcircuit hierarchy is allowed. No additional discrete width/length constraints or area gate are introduced.

## Requirements

| Requirement | Threshold / coverage |
|---|---|
| Output target | 0.8 V |
| Normal VIN | 1.08, 1.20, 1.32 V |
| DC regulation | Maximum absolute error 13.333... mV; load 1, 10, 30 mA; all 135 original Cartesian conditions using the adapted supply grid |
| Iq | 0–200 µA across that grid |
| Dropout at 30 mA | ≤166.666... mV; sweep VIN 0.76–1.20 V at all five process corners and all three temperatures; sustained 99% of target |
| Loop gain at 1 Hz | **≥90 dB** at every required loop condition (including held VIN = 1.8 V) |
| Phase margin and UGB | ≥60° and ≥50 kHz, exactly one downward unity crossing |
| Loop magnitude monotonicity | Non-increasing over the entire 1 Hz–100 MHz sweep, 100 points/decade. Maximum cumulative increase from any preceding sample ≤0.001 dB (numerical tolerance only). |
| Loop measurement | Middlebrook dual voltage/current injection with DC bias preserved. Both signed complex ratios are combined; no voltage-only approximation. |
| PSRR at 100 Hz / 1 kHz / 100 kHz / 1 MHz | ≥40 / 40 / 20 / 10 dB |
| Output noise | ≤100 µVrms, integrated 10 Hz–1 MHz at TT, 1.20 V, 27 °C, 10 mA |
| Startup | 80 Ω load; 20 µs input ramp begins at 1 µs; sustained 90% of target (0.72 V) by 30 µs from simulation start; ±2% settling within 10 µs after ramp end; overshoot ≤33.333... mV |
| Load transient | 1 → 25 → 1 mA, 200 ns edges; excursion ≤13.333... mV; settle within ±10 mV in ≤5 µs |
| Normal line transient | 1.32 → 1.08 → 1.32 V, 200 ns edges at 10 mA; same excursion and settling limits |
| Large-signal line transient | Initially regulated at 1.08, 1.20 or 1.32 V according to representative PVT corner. Raise VIN to **1.8 V** starting at 20 µs with a 200 ns rise; hold to 70 µs. **Peak positive deviation ≤10% of the 0.8 V target (VOUT ≤0.88 V) at all sampled times after input step starts**. Pre-step 15–20 µs and final 65–70 µs must both be in the normal DC regulation band. Test 1 and 30 mA. |
| Mismatch | Thirty deterministic process-plus-local-mismatch samples at TT nominal supply/temperature and 10 mA; ≥90% within 0.78–0.82 V. |

Process corners TT, FF, SS, FS, SF; temperatures −40, 27, 125 °C. Nominal external output network = 1 µF, 50 mΩ; extremes = 0.8/1.2 µF crossed with 20/100 mΩ. Dynamic PVT conditions: TT/27 °C/1.20 V, SS/125 °C/1.08 V, FF/−40 °C/1.32 V, SF/125 °C/1.08 V and FS/−40 °C/1.32 V. Output-network extremes are additionally tested at SS/125 °C/1.08 V. The loop matrix has 59 normal-supply conditions (nine nominal supply/load combinations, ten representative PVT/load points and 40 representative PVT/load/output-network extremes). Eighteen additional loop measurements at held VIN=1.8 V use the five representative PVT conditions at 1 and 30 mA plus four SS output-network extremes at both loads (77 total). All 77 must meet every loop requirement, including gain, phase, bandwidth and monotonic magnitude. PSRR and normal transient coverage remain inherited from the original benchmark. Large-signal line-transient coverage totals 18 tests (five representative PVT conditions × two loads with nominal network, plus four extreme networks × two loads at SS).

## Design and test

Use the original SKY130 model convention: MOS wrapper pins D G S B; `w` is total channel width in µm and `nf` is the finger count. Use `/opt/analog-arena/check_circuit.py` for standard syntax/legality and the variant's declared device classes. Ten grouped gates are scored. The loop gate uses the corrected dual-injection method and requires all 77 conditions; the tenth gate checks the large-signal line transient. Other gates are unchanged. No separate terminal-stress score is claimed; only the declared 1.8 V-class device restriction and maximum applied input voltage are enforced.

## Public simulation tooling

Use the supplied `/app/testbench/dual_loop.py` instead of a voltage-only loop bench. For a nominal run: `python3 /app/testbench/dual_loop.py`. For all 77 cases: `python3 /app/testbench/dual_loop.py --all --output /tmp/loop-results.jsonl`. A custom case accepts `--corner ss --temp 125 --vin 1.8 --load .03 --cap 8e-7 --esr .02`. Each result reports gain, PM, UGB, max cumulative rise, crossing count, and pass/fail. Exit 1 means an electrical failure or invalid measurement; inspect the JSON. The remaining public benches are unchanged and may be adapted to sweep the declared conditions. Do not equate any partial diagnostics with independent signoff.
