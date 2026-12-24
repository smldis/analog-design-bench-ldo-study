# 0.8 V high-gain LDO results

**Status:** All four designs independently verified.

[Task and conditions](TASK.md) · [Discussion](DISCUSSION.md) · [Original 1.2 V study](../RESULTS.md).

✅ in spec; ❌ outside spec; no marker = no limit. Comparisons use unrounded values. Missing downward unity crossing is shown as NC, rather than a physical −180° margin. The original scorer marks such cases as failed.

| Metric | Specification | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| Ten grouped signoff gates | 10/10 | 9/10 ❌ | 7/10 ❌ | 8/10 ❌ | 6/10 ❌ |
| DC output error max | ≤ 13.33 mV | 9.29 ✅ | 5.61 ✅ | 10.51 ✅ | 4343723.36 ❌ |
| Iq min | ≥ 0 µA | 65.28 ✅ | 107.06 ✅ | 65.55 ✅ | 103.40 ✅ |
| Iq max | ≤ 200 µA | 136.41 ✅ | 165.21 ✅ | 118.34 ✅ | 11792794.91 ❌ |
| Dropout max | ≤ 166.7 mV | 138.72 ✅ | 149.45 ✅ | 151.50 ✅ | 216.92 ❌ |
| Loop gain min | ≥ 100 dB | 113.33 ✅ | 106.45 ✅ | 54.55 ❌ | 123.13 ✅ |
| Phase margin min | ≥60° | NC ❌ | 60.22 ✅ | NC ❌ | 45.27 ❌ |
| UGB min | ≥50 kHz | NC ❌ | 55.42 ✅ | NC ❌ | 53.49 ✅ |
| PSRR 100 Hz min | ≥ 40 dB | 74.68 ✅ | 37.56 ❌ | 41.35 ✅ | 44.19 ✅ |
| PSRR 1 kHz min | ≥ 40 dB | 55.33 ✅ | 30.24 ❌ | 41.36 ✅ | 43.71 ✅ |
| PSRR 100 kHz min | ≥ 20 dB | 21.71 ✅ | 25.80 ✅ | 37.88 ✅ | 32.32 ✅ |
| PSRR 1 MHz min | ≥ 10 dB | 23.55 ✅ | 20.76 ✅ | 29.24 ✅ | 31.21 ✅ |
| Noise rms | ≤ 100 µV | 41.40 ✅ | 87.18 ✅ | 45.15 ✅ | 30.14 ✅ |
| Estimated PCell area | No limit | 0.1683 mm² | 4.0442 mm² | 0.0570 mm² | 1.8224 mm² |

## Dynamics and mismatch

| Metric | Specification | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| Startup t90 (sim start) | ≤ 30 µs | 20.81 ✅ | 21.38 ✅ | 24.28 ✅ | 23.08 ✅ |
| Startup settling after ramp | ≤ 10 µs | 0.87 ✅ | 11.88 ❌ | 12.33 ❌ | 8.28 ✅ |
| Startup overshoot | ≤ 4.167 % | 1.79 ✅ | 6.54 ❌ | 0.27 ✅ | 0.37 ✅ |
| Load excursion | ≤ 13.33 mV | 8.03 ✅ | 11.17 ✅ | 8.23 ✅ | 14.39 ❌ |
| Load settling | ≤ 5 µs | 0.00 ✅ | 1.83 ✅ | 0.00 ✅ | 24.78 ❌ |
| Normal line excursion | ≤ 13.33 mV | 10.09 ✅ | 12.43 ✅ | 5.44 ✅ | 6.79 ✅ |
| Normal line settling | ≤ 5 µs | 1.86 ✅ | 5.96 ❌ | 0.00 ✅ | 0.00 ✅ |
| Large-signal line-transient peak overshoot | ≤10% | 1.73 ✅ | 3.63 ✅ | 0.52 ✅ | 2.05 ✅ |
| MC yield | ≥ 90 % | 100 ✅ | 90 ✅ | 100 ✅ | 100 ✅ |

Startup: 90% of 0.8 V (0.72 V), sustained; subtract 1 µs from simulation-start t90 for input-ramp t90. Large-signal line transient: step to 1.8 V; overshoot is positive deviation above 0.8 V as % of target; pre and final regulation must also pass. Zero normal settling means output stayed inside the allowed band. Area is the same measured-PCell estimator as the original study; the per-run reports include geometry extrapolation warnings.

## Grouped gate matrix

| Metric | Specification | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| complete signoff | Pass | ✅ | ✅ | ✅ | ✅ |
| pvt dc regulation and iq | Pass | ✅ | ✅ | ✅ | ❌ |
| dropout | Pass | ✅ | ✅ | ✅ | ❌ |
| loop stability | Pass | ❌ | ✅ | ❌ | ❌ |
| psrr and output noise | Pass | ✅ | ❌ | ✅ | ✅ |
| startup | Pass | ✅ | ❌ | ❌ | ✅ |
| load transient | Pass | ✅ | ✅ | ✅ | ❌ |
| line transient | Pass | ✅ | ❌ | ✅ | ✅ |
| monte carlo output | Pass | ✅ | ✅ | ✅ | ✅ |
| large signal line transient | Pass | ✅ | ✅ | ✅ | ✅ |

## Observable trace counts

| Metric | Specification | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| Executed commands | No limit | 101 | 100 | 26 | 29 |
| Recorded command words | No limit | 6028 | 6150 | 3521 | 2510 |
| Recorded result words | No limit | 15862 | 22260 | 13220 | 6942 |
| Design journal words | No limit | 931 | 907 | 879 | 514 |

These counts are not actual model input/output words or tokens. Second-pair counts are partial when the recorded cloud reset applies. Recorded output may exceed delivered tool output; context replay and internal reasoning are unavailable. Model I/O fields remain null. Counts are separate, overlapping categories, not summed.

## Individual candidates

- R1 baseline: [circuit](results/1_baseline/circuit.spi), [measurements](results/1_baseline/base-summary.json), [line transient](results/1_baseline/large-line-transient-measures.csv), [design journal](results/1_baseline/design_decisions.md), [area](results/1_baseline/pcell-fit-area.json).
- R1 V3: [circuit](results/1_v3/circuit.spi), [measurements](results/1_v3/base-summary.json), [line transient](results/1_v3/large-line-transient-measures.csv), [design journal](results/1_v3/design_decisions.md), [area](results/1_v3/pcell-fit-area.json).
- R2 baseline: [circuit](results/2_baseline/circuit.spi), [measurements](results/2_baseline/base-summary.json), [line transient](results/2_baseline/large-line-transient-measures.csv), [design journal](results/2_baseline/design_decisions.md), [area](results/2_baseline/pcell-fit-area.json).
- R2 V3: [circuit](results/2_v3/circuit.spi), [measurements](results/2_v3/base-summary.json), [line transient](results/2_v3/large-line-transient-measures.csv), [design journal](results/2_v3/design_decisions.md), [area](results/2_v3/pcell-fit-area.json).
