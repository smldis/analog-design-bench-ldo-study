# 0.8 V high-gain LDO results

**Status:** First matched pair independently verified; second pair in progress.

[Task and conditions](TASK.md) · [Discussion](DISCUSSION.md) · [Original 1.2 V study](../RESULTS.md).

✅ in spec; ❌ outside spec; no marker = no limit. Comparisons use unrounded values. Missing downward unity crossing is shown as NC, rather than a physical −180° margin. The original scorer marks such cases as failed.

| Metric | Specification | R1 baseline | R1 V3 |
|---|---|---:|---:|
| Ten grouped signoff gates | 10/10 | 9/10 ❌ | 7/10 ❌ |
| DC output error max | ≤ 13.33 mV | 9.29 ✅ | 5.61 ✅ |
| Iq min | ≥ 0 µA | 65.28 ✅ | 107.06 ✅ |
| Iq max | ≤ 200 µA | 136.41 ✅ | 165.21 ✅ |
| Dropout max | ≤ 166.7 mV | 138.72 ✅ | 149.45 ✅ |
| Loop gain min | ≥ 100 dB | 113.33 ✅ | 106.45 ✅ |
| Phase margin min | ≥60° | NC ❌ | 60.22 ✅ |
| UGB min | ≥50 kHz | NC ❌ | 55.42 ✅ |
| PSRR 100 Hz min | ≥ 40 dB | 74.68 ✅ | 37.56 ❌ |
| PSRR 1 kHz min | ≥ 40 dB | 55.33 ✅ | 30.24 ❌ |
| PSRR 100 kHz min | ≥ 20 dB | 21.71 ✅ | 25.80 ✅ |
| PSRR 1 MHz min | ≥ 10 dB | 23.55 ✅ | 20.76 ✅ |
| Noise rms | ≤ 100 µV | 41.40 ✅ | 87.18 ✅ |
| Estimated PCell area | No limit | 0.1683 mm² | 4.0442 mm² |

## Dynamics and mismatch

| Metric | Specification | R1 baseline | R1 V3 |
|---|---|---:|---:|
| Startup t90 (sim start) | ≤ 30 µs | 20.81 ✅ | 21.38 ✅ |
| Startup settling after ramp | ≤ 10 µs | 0.87 ✅ | 11.88 ❌ |
| Startup overshoot | ≤ 4.167 % | 1.79 ✅ | 6.54 ❌ |
| Load excursion | ≤ 13.33 mV | 8.03 ✅ | 11.17 ✅ |
| Load settling | ≤ 5 µs | 0.00 ✅ | 1.83 ✅ |
| Normal line excursion | ≤ 13.33 mV | 10.09 ✅ | 12.43 ✅ |
| Normal line settling | ≤ 5 µs | 1.86 ✅ | 5.96 ❌ |
| Large-signal line-transient peak overshoot | ≤10% | 1.73 ✅ | 3.63 ✅ |
| MC yield | ≥ 90 % | 100 ✅ | 90 ✅ |

Startup: 90% of 0.8 V (0.72 V), sustained; subtract 1 µs from simulation-start t90 for input-ramp t90. Large-signal line transient: step to 1.8 V; overshoot is positive deviation above 0.8 V as % of target; pre and final regulation must also pass. Zero normal settling means output stayed inside the allowed band. Area is the same measured-PCell estimator as the original study; the per-run reports include geometry extrapolation warnings.

## Grouped gate matrix

| Metric | Specification | R1 baseline | R1 V3 |
|---|---|---:|---:|
| complete signoff | Pass | ✅ | ✅ |
| pvt dc regulation and iq | Pass | ✅ | ✅ |
| dropout | Pass | ✅ | ✅ |
| loop stability | Pass | ❌ | ✅ |
| psrr and output noise | Pass | ✅ | ❌ |
| startup | Pass | ✅ | ❌ |
| load transient | Pass | ✅ | ✅ |
| line transient | Pass | ✅ | ❌ |
| monte carlo output | Pass | ✅ | ✅ |
| large signal line transient | Pass | ✅ | ✅ |

## Observable trace counts

| Metric | Specification | R1 baseline | R1 V3 |
|---|---|---:|---:|
| Executed commands | No limit | 101 | 100 |
| Recorded command words | No limit | 6028 | 6150 |
| Recorded result words | No limit | 15862 | 22260 |
| Design journal words | No limit | 931 | 907 |

These counts are not actual model input/output words or tokens. Recorded output may exceed delivered tool output; context replay and internal reasoning are unavailable. Model I/O fields remain null. Counts are separate, overlapping categories, not summed.

## Individual candidates

- R1 baseline: [circuit](results/1_baseline/circuit.spi), [measurements](results/1_baseline/base-summary.json), [line transient](results/1_baseline/large-line-transient-measures.csv), [design journal](results/1_baseline/design_decisions.md), [area](results/1_baseline/pcell-fit-area.json).
- R1 V3: [circuit](results/1_v3/circuit.spi), [measurements](results/1_v3/base-summary.json), [line transient](results/1_v3/large-line-transient-measures.csv), [design journal](results/1_v3/design_decisions.md), [area](results/1_v3/pcell-fit-area.json).
