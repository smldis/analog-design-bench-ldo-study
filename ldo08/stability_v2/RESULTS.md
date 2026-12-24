# Fresh 0.8 V LDO study — stability verifier v2

Only new independent designs; historical voltage-only results excluded. Results are blind initial candidates, not later feedback revisions. [Task and specification](TASK.md) · [Protocol](README.md). Both first-pair candidates are independently scored; the second matched pair is running.

✅ in spec, ❌ out of spec; NC = no unique downward crossing. Valid numbers shown for such a case are not full-gate passes. The large-line gate additionally requires original pre/post band checks.

| Metric | Spec | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| Signoff gates | 10/10 | 6/10 ❌ | 4/10 ❌ | Pending | Pending |
| Complete dual-injection loop cases | 77/77 | 74/77 ❌ | 39/77 ❌ | Pending | Pending |
| Monotonic magnitude | 77/77 | 77/77 ✅ | 39/77 ❌ | Pending | Pending |
| Single downward crossover | 77/77 | 77/77 ✅ | 71/77 ❌ | Pending | Pending |
| Max cumulative rise | ≤0.001 dB | 0.0000 ✅ | 23.4387 ❌ | Pending | Pending |
| Min loop gain (all) | ≥90 dB | 98.89 ✅ | 90.17 ✅ | Pending | Pending |
| Min PM (normal VIN) | ≥60° | 63.01 ✅ | 64.28 ✅ | Pending | Pending |
| Min PM (held 1.8 V) | ≥60° | -2.04 ❌ | NC (6); min valid 67.33° ❌ | Pending | Pending |
| Min UGB (all) | ≥50 kHz | 46.76 ❌ | NC ❌ | Pending | Pending |
| DC output error | ≤13.333 mV | 1.88 ✅ | 7.79 ✅ | Pending | Pending |
| Iq min | ≥0 µA | 121.90 ✅ | 155.68 ✅ | Pending | Pending |
| Iq max | ≤200 µA | 153.36 ✅ | 192.80 ✅ | Pending | Pending |
| Dropout | ≤166.667 mV | 168.97 ❌ | 199.13 ❌ | Pending | Pending |
| PSRR 100hz | ≥40 dB | 70.84 ✅ | 59.57 ✅ | Pending | Pending |
| PSRR 1khz | ≥40 dB | 56.95 ✅ | 59.60 ✅ | Pending | Pending |
| PSRR 100khz | ≥20 dB | 29.59 ✅ | 40.77 ✅ | Pending | Pending |
| PSRR 1mhz | ≥10 dB | 44.47 ✅ | 27.12 ✅ | Pending | Pending |
| Noise RMS | ≤100 µV | 47.65 ✅ | 70.00 ✅ | Pending | Pending |
| Startup t90 | ≤30 µs | 20.52 ✅ | 22.23 ✅ | Pending | Pending |
| Startup settling | ≤10 µs | 12.83 ❌ | 9.24 ✅ | Pending | Pending |
| Startup overshoot | ≤4.167% | 12.02 ❌ | 11.29 ❌ | Pending | Pending |
| Load excursion | ≤13.333 mV | 44.62 ❌ | 14.97 ❌ | Pending | Pending |
| Load settling | ≤5 µs | 18.53 ❌ | 5.28 ❌ | Pending | Pending |
| Normal line excursion | ≤13.333 mV | 1.59 ✅ | 22.00 ❌ | Pending | Pending |
| Normal line settling | ≤5 µs | 0.00 ✅ | 1.72 ✅ | Pending | Pending |
| Large line peak overshoot | ≤10% | 0.65 ✅ | 11.73 ❌ | Pending | Pending |
| Large line complete gate | Pass | ✅ | ❌ | Pending | Pending |
| MC yield | ≥90% | 100.00 ✅ | 96.67 ✅ | Pending | Pending |
| PCell area estimate | No limit | 0.1187 mm² | 0.0713 mm² | Pending | Pending |

## Grouped gates

| Metric | Spec | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| complete signoff | Pass | ✅ | ✅ | Pending | Pending |
| pvt dc regulation and iq | Pass | ✅ | ✅ | Pending | Pending |
| dropout | Pass | ❌ | ❌ | Pending | Pending |
| loop stability | Pass | ❌ | ❌ | Pending | Pending |
| psrr and output noise | Pass | ✅ | ✅ | Pending | Pending |
| startup | Pass | ❌ | ❌ | Pending | Pending |
| load transient | Pass | ❌ | ❌ | Pending | Pending |
| line transient | Pass | ✅ | ❌ | Pending | Pending |
| monte carlo output | Pass | ✅ | ✅ | Pending | Pending |
| large signal line transient | Pass | ✅ | ❌ | Pending | Pending |

## Observable traces

| Metric | Spec | R1 baseline | R1 V3 | R2 baseline | R2 V3 |
|---|---|---:|---:|---:|---:|
| Recorded commands | No limit | 91 | 73 | Pending | Pending |
| Recorded command words | No limit | 5467 | 3268 | Pending | Pending |
| Recorded tool-result words | No limit | 20860 | 65039 | Pending | Pending |
| Unclosed command logs | No limit | 1 | 2 | Pending | Pending |
| Design journal words | No limit | 465 | 689 | Pending | Pending |

These are observable recorded words, not total model I/O words or tokens. Actual model telemetry unavailable; unclosed command logs can be incomplete.

## Individual candidates

- 1_baseline: [Frozen netlist](results/1_baseline/circuit.spi), [verification](results/1_baseline/verifier/), [journal](results/1_baseline/design_decisions.md), [area](results/1_baseline/pcell-fit-area.json).
- 1_v3: [Frozen netlist](results/1_v3/circuit.spi), [verification](results/1_v3/verifier/), [journal](results/1_v3/design_decisions.md), [area](results/1_v3/pcell-fit-area.json).

Feedback-assisted refinements, if any, are recorded separately.
