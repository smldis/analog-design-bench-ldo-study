# Results and engineering-process critique

All eight frozen circuits were evaluated using the original 161-simulation electrical verifier. No solver accessed the hidden verifier. Pilot did not include the same additional component guidance as the three repeats. Paired outcomes are descriptive, not statistically conclusive.

## Electrical signoff and selected area estimate

**Legend:** ✅ within spec; ❌ outside spec; no marker = no applicable specification. B = baseline; R1–R3 = matched repeats (repository runs `2_*` through `4_*`). Limits are from the [pinned original verifier](https://github.com/Arcadia-1/analog-design-bench/blob/d47cd153b915efa5ec6b524000bc15647c9b825f/tasks/sky130-ldo-ota5-robust-pvt-mc/tests/verify.py). Comparisons use unrounded measurements. Individual metric flags do not change the original nine grouped signoff gates.

### DC and AC performance

| Metric | Specification | Pilot B | Pilot V3 | R1 B | R1 V3 | R2 B | R2 V3 | R3 B | R3 V3 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Signoff gates | 9/9 | 5/9 ❌ | 9/9 ✅ | 6/9 ❌ | 9/9 ✅ | 9/9 ✅ | 9/9 ✅ | 9/9 ✅ | 6/9 ❌ |
| DC output error max (mV) | ≤ 20 mV | 25.73 ❌ | 16.29 ✅ | 18.16 ✅ | 11.40 ✅ | 11.81 ✅ | 4.77 ✅ | 13.64 ✅ | 750.50 ❌ |
| Iq min (µA) | ≥ 0 µA | 88.32 ✅ | 170.16 ✅ | 129.42 ✅ | 162.05 ✅ | 133.60 ✅ | 139.44 ✅ | 115.38 ✅ | 147.45 ✅ |
| Iq max (µA) | ≤ 200 µA | 177.88 ✅ | 178.29 ✅ | 197.37 ✅ | 175.36 ✅ | 139.47 ✅ | 181.94 ✅ | 122.81 ✅ | 187.63 ✅ |
| Dropout max at 30 mA (mV) | ≤ 250 mV | 175.41 ✅ | 203.43 ✅ | 403.70 ❌ | 73.43 ✅ | 129.41 ✅ | 218.73 ✅ | 174.50 ✅ | 357.32 ❌ |
| Loop DC gain min (dB) | ≥ 40 dB | 45.38 ✅ | 47.88 ✅ | 43.85 ✅ | 48.19 ✅ | 47.67 ✅ | 51.04 ✅ | 48.31 ✅ | 44.13 ✅ |
| Phase margin min (°) | ≥ 60 ° | 59.45 ❌ | 67.39 ✅ | 50.62 ❌ | 64.41 ✅ | 85.89 ✅ | 72.54 ✅ | 75.27 ✅ | 73.39 ✅ |
| UGB min (kHz) | ≥ 50 kHz | 54.86 ✅ | 65.39 ✅ | 41.97 ❌ | 53.54 ✅ | 56.58 ✅ | 56.39 ✅ | 62.47 ✅ | 32.89 ❌ |
| PSRR 100 Hz min (dB) | ≥ 40 dB | 39.68 ❌ | 43.92 ✅ | 43.69 ✅ | 40.69 ✅ | 43.07 ✅ | 42.35 ✅ | 51.42 ✅ | 43.55 ✅ |
| PSRR 1 kHz min (dB) | ≥ 40 dB | 39.68 ❌ | 43.92 ✅ | 43.69 ✅ | 40.69 ✅ | 43.07 ✅ | 42.34 ✅ | 51.42 ✅ | 43.55 ✅ |
| PSRR 100 kHz min (dB) | ≥ 20 dB | 37.03 ✅ | 43.60 ✅ | 40.02 ✅ | 39.34 ✅ | 44.49 ✅ | 37.58 ✅ | 48.10 ✅ | 42.27 ✅ |
| PSRR 1 MHz min (dB) | ≥ 10 dB | 25.64 ✅ | 34.21 ✅ | 21.47 ✅ | 22.11 ✅ | 29.65 ✅ | 46.09 ✅ | 25.41 ✅ | 29.07 ✅ |
| Output noise (µVrms) | ≤ 150 µVrms | 72.93 ✅ | 80.83 ✅ | 74.13 ✅ | 81.24 ✅ | 90.21 ✅ | 70.78 ✅ | 99.23 ✅ | 78.98 ✅ |
| PCell fit area (µm²) | No limit | 10144 | 6042 | 6754 | 16231 | 3636 | 43956 | 4216 | 6374 |

### Transient response and mismatch

| Metric | Specification | Pilot B | Pilot V3 | R1 B | R1 V3 | R2 B | R2 V3 | R3 B | R3 V3 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Startup t90, from sim start (µs) | ≤ 30 µs | 24.525 ✅ | 21.425 ✅ | 21.475 ✅ | 18.767 ✅ | 20.510 ✅ | 28.925 ✅ | 20.305 ✅ | 18.505 ✅ |
| Startup t90, from input ramp (µs) | ≤ 29 µs (equiv.) | 23.525 ✅ | 20.425 ✅ | 20.475 ✅ | 17.767 ✅ | 19.510 ✅ | 27.925 ✅ | 19.305 ✅ | 17.505 ✅ |
| Startup settling after ramp (µs) | ≤ 10 µs | 4.775 ✅ | 1.025 ✅ | 1.075 ✅ | 0.000 ✅ | 0.225 ✅ | 9.425 ✅ | 0.035 ✅ | 0.000 ✅ |
| Startup overshoot (%) | ≤ 4.167 % | 1.382 ✅ | 0.465 ✅ | 0.427 ✅ | 1.431 ✅ | 0.724 ✅ | 0.815 ✅ | 1.245 ✅ | 0.773 ✅ |
| Load excursion max (mV) | ≤ 20 mV | 16.75 ✅ | 8.70 ✅ | 11.47 ✅ | 9.42 ✅ | 8.22 ✅ | 18.82 ✅ | 10.97 ✅ | 13.12 ✅ |
| Load settling max (µs) | ≤ 5 µs | 14.325 ❌ | 0.000 ✅ | 0.000 ✅ | 0.000 ✅ | 0.000 ✅ | 2.275 ✅ | 0.000 ✅ | 0.000 ✅ |
| Line excursion max (mV) | ≤ 20 mV | 15.95 ✅ | 8.20 ✅ | 21.27 ❌ | 15.45 ✅ | 9.05 ✅ | 2.20 ✅ | 11.84 ✅ | 18.08 ✅ |
| Line settling max (µs) | ≤ 5 µs | 0.432 ✅ | 0.000 ✅ | 0.533 ✅ | 0.331 ✅ | 0.000 ✅ | 0.000 ✅ | 0.000 ✅ | 0.384 ✅ |
| Monte Carlo yield (%) | ≥ 90 % | 100 ✅ | 100 ✅ | 100 ✅ | 100 ✅ | 100 ✅ | 100 ✅ | 100 ✅ | 100 ✅ |

Startup t90 requires the output to reach and remain above 90% of the commanded 1.2 V (1.08 V), not 90% of the peak. The original limit is 30 µs from simulation start; since the input ramp starts at 1 µs, the equivalent from-ramp limit is 29 µs. Startup settling is within ±2% of target after ramp end. Overshoot limit is 50 mV, equivalent to 4.1667% of 1.2 V. Load/line settling uses a fixed ±15 mV target band; zero means the signal remained inside the band, not instantaneous response. Monte Carlo yield counts samples within 1.17–1.23 V (30 trials). Area has no benchmark limit and uses the selected published Magic-PCell fit with a per-finger W conversion, continuous resistor interpolation and 30% routing allowance; extrapolation warnings are included per candidate. Individual PCell estimates need not reflect shared wells or final layout.

### Original grouped signoff gates

| Metric | Specification | Pilot B | Pilot V3 | R1 B | R1 V3 | R2 B | R2 V3 | R3 B | R3 V3 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Complete simulations | 161 runs, no failures; full PVT coverage | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| DC and Iq | All DC/Iq metrics in spec | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Dropout | Dropout in spec | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Loop stability | Gain, PM and UGB in spec | ❌ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | ❌ |
| Rejection and noise | All four PSRR limits and noise in spec | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Startup | All three original startup limits in spec | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Load transient | Excursion and settling in spec | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Line transient | Excursion and settling in spec | ✅ | ✅ | ❌ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Monte Carlo | Yield ≥ 90% | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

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
