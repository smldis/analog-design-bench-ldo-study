# Feedback-assisted continuation — stability verifier v2

The [four fresh blind scores](RESULTS.md) remain immutable. Per the user's requested continuation, only failing agents receive their own independent measured failure cases; the same agent continues from its frozen candidate, with identical constraints and no other-arm information.

| Arm | Blind score | Feedback status |
|---|---:|---|
| 1 baseline | 6/10 | [Round 1: 7/10](refinements/1_baseline/round1/); round 2 running |
| 1 V3 | 4/10 | [Round 1: 7/10](refinements/1_v3/round1/); round 2 queued |
| 2 baseline | 10/10 | Complete, no changes |
| 2 V3 | 2/10 | Round 1 running |

Subsequent frozen revisions will be retained separately and scored with the same automatic dual-injection verifier. A diagnosis or local partial pass is not signoff.

## Independently scored refinements

| Revision | Gates | Loop cases | Monotonic cases | Min. gain | Min. PM | Min. UGB | Max. rise | Area |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [1 baseline / round 1](refinements/1_baseline/round1/) | 7/10 | 64/77 | 65/77 | 103.98 dB | −31.07° | 58.93 kHz | 1.7557 dB | 0.1237 mm² |
| [1 V3 / round 1](refinements/1_v3/round1/) | 7/10 | 51/77 | 60/77 | 89.02 dB | 46.49° | 52.01 kHz | 14.8925 dB | 0.3980 mm² |

- Baseline #1 repaired dropout (independent worst 119.607 mV), preserving DC, PSRR/noise, normal/large line and all MC samples; it regressed strict loop closure and retains startup/load failures. Earlier monotonic blind version is preserved as a possible rollback.
- V3 #1 repaired startup, load and large-line gates using physical soft-start, mixed pass bank, gate isolation and bias diffusion changes. Dropout is 167.543 mV versus ≤166.667 mV; normal line excursion 13.704 mV versus ≤13.333 mV. Loop response now has a unique crossing in all 77 cases and all 18 held-high magnitudes monotonic, but gain, PM and normal monotonicity remain open.

Both revisions independently completed all 274 simulator calls with no execution errors. The blind scores and word counts remain separate.
