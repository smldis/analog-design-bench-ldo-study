# Results and engineering-process critique

All eight frozen circuits were evaluated using the original 161-simulation electrical verifier. No solver accessed the hidden verifier. Pilot did not include the same additional component guidance as the three repeats. Paired outcomes are descriptive, not statistically conclusive.

## Electrical signoff and selected area estimate

| Run | Gates | DC error mV | Iq max µA | Dropout mV | Gain dB | PM ° | UGB kHz | LF PSRR dB | Noise µVrms | PCell fit area µm² |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 5/9 | 25.73 | 177.88 | 175.41 | 45.38 | 59.45 | 54.86 | 39.68 | 72.93 | 10144 |
| v3 | 9/9 | 16.29 | 178.29 | 203.43 | 47.88 | 67.39 | 65.39 | 43.92 | 80.83 | 6042 |
| 2_baseline | 6/9 | 18.16 | 197.37 | 403.70 | 43.85 | 50.62 | 41.97 | 43.69 | 74.13 | 6754 |
| 2_v3 | 9/9 | 11.40 | 175.36 | 73.43 | 48.19 | 64.41 | 53.54 | 40.69 | 81.24 | 16231 |
| 3_baseline | 9/9 | 11.81 | 139.47 | 129.41 | 47.67 | 85.89 | 56.58 | 43.07 | 90.21 | 3636 |
| 3_v3 | 9/9 | 4.77 | 181.94 | 218.73 | 51.04 | 72.54 | 56.39 | 42.35 | 70.78 | 43956 |
| 4_baseline | 9/9 | 13.64 | 122.81 | 174.50 | 48.31 | 75.27 | 62.47 | 51.42 | 99.23 | 4216 |
| 4_v3 | 6/9 | 750.50 | 187.63 | 357.32 | 44.13 | 73.39 | 32.89 | 43.55 | 78.98 | 6374 |

| Run | Startup t90 from ramp (µs) | Startup overshoot % | Load excursion mV | Load settling µs | Line excursion mV | Line settling µs | MC yield |
|---|---:|---:|---:|---:|---:|---:|---:|
| baseline | 23.52 | 1.382 | 16.75 | 14.325 | 15.95 | 0.432 | 100% |
| v3 | 20.43 | 0.465 | 8.70 | 0.000 | 8.20 | 0.000 | 100% |
| 2_baseline | 20.48 | 0.427 | 11.47 | 0.000 | 21.27 | 0.533 | 100% |
| 2_v3 | 17.77 | 1.431 | 9.42 | 0.000 | 15.45 | 0.331 | 100% |
| 3_baseline | 19.51 | 0.724 | 8.22 | 0.000 | 9.05 | 0.000 | 100% |
| 3_v3 | 27.93 | 0.815 | 18.82 | 2.275 | 2.20 | 0.000 | 100% |
| 4_baseline | 19.30 | 1.246 | 10.97 | 0.000 | 11.84 | 0.000 | 100% |
| 4_v3 | 17.50 | 0.773 | 13.12 | 0.000 | 18.08 | 0.384 | 100% |

Startup t90 is sustained 90% of the commanded 1.2 V target (1.08 V), referenced to input ramp start. The verifier's load/line settling time is to a fixed ±15 mV target band; zero means the signal remained inside the band, not instantaneous response. Area uses the selected published Magic-PCell fit with a per-finger W conversion, continuous resistor interpolation and 30% routing allowance; extrapolation warnings are included per candidate. Individual PCell estimates need not reflect shared wells or final layout.

## Circuit schematics

Datasheet-style transistor schematics, independently redrawn from the eight frozen SPICE netlists by GPT-6.3 Astra (medium reasoning effort). The drawing agent received anonymized netlists and the visual reference only, with no scores, arm identities or previous drawings. The style reference is [TI TLC2262, equivalent schematic, page 4](https://www.ti.com/lit/ds/symlink/tlc2262.pdf#page=4). Identical parallel devices are grouped by multiplicity; the original netlists remain authoritative for device dimensions and connectivity. `GATE` and `GATE_DRIVE` are separate testbench interface pins. Click an image for full resolution.

| Pair | Baseline | V3 |
|---|---|---|
| Pilot | [![Pilot baseline](results/baseline/schematic.png)](results/baseline/schematic.png) | [![Pilot V3](results/v3/schematic.png)](results/v3/schematic.png) |
| Repeat 1 | [![Repeat 1 baseline](results/2_baseline/schematic.png)](results/2_baseline/schematic.png) | [![Repeat 1 V3](results/2_v3/schematic.png)](results/2_v3/schematic.png) |
| Repeat 2 | [![Repeat 2 baseline](results/3_baseline/schematic.png)](results/3_baseline/schematic.png) | [![Repeat 2 V3](results/3_v3/schematic.png)](results/3_v3/schematic.png) |
| Repeat 3 | [![Repeat 3 baseline](results/4_baseline/schematic.png)](results/4_baseline/schematic.png) | [![Repeat 3 V3](results/4_v3/schematic.png)](results/4_v3/schematic.png) |

## Matched outcomes and process

- **Pilot (different common guidance):** baseline 5/9; V3 9/9. V3 resolved PSRR with a supply-referenced driver then targeted stability corners. Baseline had a late illegal-primitive discovery and extra cloud outages. Treat the pilot separately.
- **Repeat 1:** baseline 6/9, V3 9/9. Baseline recognized physically implausible converged DC, reverted the compensation change, and corrected the dropout first-crossing interpretation; failed dropout, stability and line transient. V3 decomposed hot-light-load bandwidth into plant transconductance and amplifier gain, then changed channel length rather than escalating width sweeps; final full regression passed. But it used a large MIM capacitor.
- **Repeat 2:** both 9/9. Baseline achieved closure with a simple architecture and moderate bias/gain/mirror-offset correction, lower quiescent current and smaller area. V3 used a cascoded driver architecture and large MIM bank; excellent DC, noise and line response, but much higher area. A pass cannot distinguish these design tradeoffs.
- **Repeat 3:** baseline 9/9, V3 6/9. Baseline recognized cold-pass conductance as the dropout issue and moderately increased OTA and pass sizing; regression confirmed success. A later upward unity crossing of the series-injection ratio deserves further investigation despite passing the evaluator. V3 diagnosed and pursued the PM/NM follower headroom compromise but did not solve hot light-load DC ceiling, cold dropout and UGB. Independent verifier exposed a particularly severe FS hot light-load output excursion. V3 nevertheless had lower noise, and the final dynamic and mismatch checks passed.

**Matched aggregate:** both baseline and V3 pass 24/27 gates and fully pass two of three tasks. V3 produced larger estimated area in all three matched pairs; median PCell estimate ~16,231 µm² vs baseline ~4,216 µm². No area budget was given to either agent, so this is not a test of area-constrained optimization. Skill helped make some decisions more systematic, but the same reasoning also emerged unaided; the observed outcomes do not establish causal benefit or harm. A statistically meaningful experiment should use more tasks, repeated independent seeds, explicit model and equal measured token budgets, and predeclared area/performance evaluation.

## Observable text counts (not model I/O)

| Run | Commands | Recorded command words | Recorded tool-result words | Design-journal words |
|---|---:|---:|---:|---:|
| baseline | 60 | 2882 | 11070 | 444 |
| v3 | 50 | 2593 | 10995 | 416 |
| 2_baseline | 41 | 4618 | 10151 | 1263 |
| 2_v3 | 38 | 2428 | 8156 | 670 |
| 3_baseline | 31 | 2342 | 7701 | 527 |
| 3_v3 | 54 | 4270 | 7375 | 794 |
| 4_baseline | 47 | 2053 | 5020 | 457 |
| 4_v3 | 45 | 3410 | 15438 | 560 |

Counts use whitespace-separated text in recorded sandbox commands and results, excluding coordinator preflights. Shell whitespace escapes are normalized. The journal is counted independently; do not sum overlapping categories. Matched repeats baseline commands 9,013 words, recorded tool results 22,872; V3 commands 10,108, recorded tool results 30,969. **These are not actual model input/output words or tokens**: records can include outputs truncated before model delivery; repeated context and internal reasoning unavailable. Model I/O fields remain null. Raw logs are retained in the private checkpoint, not republished here; aggregate counting script is included.
