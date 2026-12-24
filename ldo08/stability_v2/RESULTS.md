# Fresh 0.8 V LDO study — stability verifier v2

Only new independent designs; historical voltage-only results excluded. Results are blind initial candidates, not later feedback revisions. [Task and specification](TASK.md) · [Protocol](README.md). All four fresh blind designs have been independently scored; [feedback-assisted refinements](REFINEMENTS.md) are separate. [Engineering discussion](DISCUSSION.md).

✅ in spec, ❌ out of spec; NC = no unique downward crossing. Valid numbers shown for such a case are not full-gate passes. The large-line gate additionally requires original pre/post band checks. R2 V3 produced false/nonphysical operating-point branches and one failed condition; its numerical extrema (including the anomalously low noise) must not be interpreted as physical circuit quality.

| Metric | Spec | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| Signoff gates | 10/10 | 6/10 ❌ | 4/10 ❌ | 10/10 ✅ | 2/10 ❌ |
| Complete dual-injection loop cases | 77/77 | 74/77 ❌ | 39/77 ❌ | 77/77 ✅ | 53/77 ❌ |
| Monotonic magnitude | 77/77 | 77/77 ✅ | 39/77 ❌ | 77/77 ✅ | 63/77 ❌ |
| Single downward crossover | 77/77 | 77/77 ✅ | 71/77 ❌ | 77/77 ✅ | 63/77 ❌ |
| Max cumulative rise | ≤0.001 dB | 0.0000 ✅ | 23.4387 ❌ | 0.0000 ✅ | 53.7336 ❌ |
| Min loop gain (all) | ≥90 dB | 98.89 ✅ | 90.17 ✅ | 90.69 ✅ | -111.82 ❌ |
| Min PM (normal VIN) | ≥60° | 63.01 ✅ | 64.28 ✅ | 61.28 ✅ | NC (13); min valid 44.98° ❌ |
| Min PM (held 1.8 V) | ≥60° | -2.04 ❌ | NC (6); min valid 67.33° ❌ | 63.86 ✅ | NC (1); min valid 59.93° ❌ |
| Min UGB (all) | ≥50 kHz | 46.76 ❌ | NC ❌ | 60.91 ✅ | NC ❌ |
| DC output error | ≤13.333 mV | 1.88 ✅ | 7.79 ✅ | 6.94 ✅ | 518.65 ❌ |
| Iq min | ≥0 µA | 121.90 ✅ | 155.68 ✅ | 146.27 ✅ | 143.15 ✅ |
| Iq max | ≤200 µA | 153.36 ✅ | 192.80 ✅ | 172.06 ✅ | 8260.01 ❌ |
| Dropout | ≤166.667 mV | 168.97 ❌ | 199.13 ❌ | 143.59 ✅ | 151.77 ✅ |
| PSRR 100hz | ≥40 dB | 70.84 ✅ | 59.57 ✅ | 64.46 ✅ | -1.02 ❌ |
| PSRR 1khz | ≥40 dB | 56.95 ✅ | 59.60 ✅ | 64.43 ✅ | -0.97 ❌ |
| PSRR 100khz | ≥20 dB | 29.59 ✅ | 40.77 ✅ | 44.51 ✅ | 1.10 ❌ |
| PSRR 1mhz | ≥10 dB | 44.47 ✅ | 27.12 ✅ | 45.39 ✅ | 10.57 ✅ |
| Noise RMS | ≤100 µV | 47.65 ✅ | 70.00 ✅ | 28.27 ✅ | 0.11 ✅ |
| Startup t90 | ≤30 µs | 20.52 ✅ | 22.23 ✅ | 20.13 ✅ | 21.98 ✅ |
| Startup settling | ≤10 µs | 12.83 ❌ | 9.24 ✅ | 2.13 ✅ | 3.56 ✅ |
| Startup overshoot | ≤4.167% | 12.02 ❌ | 11.29 ❌ | 1.12 ✅ | 0.00 ✅ |
| Load excursion | ≤13.333 mV | 44.62 ❌ | 14.97 ❌ | 13.33 ✅ | 15.71 ❌ |
| Load settling | ≤5 µs | 18.53 ❌ | 5.28 ❌ | 2.31 ✅ | 3.33 ✅ |
| Normal line excursion | ≤13.333 mV | 1.59 ✅ | 22.00 ❌ | 1.22 ✅ | 15267.04 ❌ |
| Normal line settling | ≤5 µs | 0.00 ✅ | 1.72 ✅ | 0.00 ✅ | 24.78 ❌ |
| Large line peak overshoot | ≤10% | 0.65 ✅ | 11.73 ❌ | 0.14 ✅ | 122.73 ❌ |
| Large line complete gate | Pass | ✅ | ❌ | ✅ | ❌ |
| MC yield | ≥90% | 100.00 ✅ | 96.67 ✅ | 100.00 ✅ | 86.67 ❌ |
| PCell area estimate | No limit | 0.1187 mm² | 0.0713 mm² | 0.1517 mm² | 0.9908 mm² |

## Grouped gates

| Metric | Spec | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| complete signoff | Pass | ✅ | ✅ | ✅ | ❌ |
| pvt dc regulation and iq | Pass | ✅ | ✅ | ✅ | ❌ |
| dropout | Pass | ❌ | ❌ | ✅ | ✅ |
| loop stability | Pass | ❌ | ❌ | ✅ | ❌ |
| psrr and output noise | Pass | ✅ | ✅ | ✅ | ❌ |
| startup | Pass | ❌ | ❌ | ✅ | ✅ |
| load transient | Pass | ❌ | ❌ | ✅ | ❌ |
| line transient | Pass | ✅ | ❌ | ✅ | ❌ |
| monte carlo output | Pass | ✅ | ✅ | ✅ | ❌ |
| large signal line transient | Pass | ✅ | ❌ | ✅ | ❌ |

## Observable traces

| Metric | Spec | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| Recorded commands | No limit | 91 | 73 | 56 | 80 |
| Recorded command words | No limit | 5467 | 3268 | 3909 | 5509 |
| Recorded tool-result words | No limit | 20860 | 65039 | 22851 | 17715 |
| Unclosed command logs | No limit | 1 | 2 | 0 | 0 |
| Design journal words | No limit | 465 | 689 | 686 | 577 |

These are observable recorded words, not total model I/O words or tokens. Actual model telemetry unavailable; unclosed command logs can be incomplete.

## Passing schematic

[Repeat 2 baseline transistor schematic](results/2_baseline/SCHEMATIC.md), generated using the published analog-schematic skill and connectivity-validated against the frozen circuit.

## Individual candidates

- 1_baseline: [Frozen netlist](results/1_baseline/circuit.spi), [verification](results/1_baseline/verifier/), [journal](results/1_baseline/design_decisions.md), [area](results/1_baseline/pcell-fit-area.json).
- 1_v3: [Frozen netlist](results/1_v3/circuit.spi), [verification](results/1_v3/verifier/), [journal](results/1_v3/design_decisions.md), [area](results/1_v3/pcell-fit-area.json).
- 2_baseline: [Frozen netlist](results/2_baseline/circuit.spi), [verification](results/2_baseline/verifier/), [journal](results/2_baseline/design_decisions.md), [area](results/2_baseline/pcell-fit-area.json).
- 2_v3: [Frozen netlist](results/2_v3/circuit.spi), [verification](results/2_v3/verifier/), [journal](results/2_v3/design_decisions.md), [area](results/2_v3/pcell-fit-area.json).

See [feedback-assisted refinements](REFINEMENTS.md).
