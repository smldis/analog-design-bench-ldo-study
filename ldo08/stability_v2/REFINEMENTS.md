# Feedback-assisted continuation — stability verifier v2

The [four fresh blind scores](RESULTS.md) remain immutable. Per the user's requested continuation, only failing agents receive their own independent measured failure cases; the same agent continues from its frozen candidate, with identical constraints and no other-arm information.

| Arm | Blind score | Feedback status |
|---|---:|---|
| 1 baseline | 6/10 | [Round 1: 7/10](refinements/1_baseline/round1/); [Round 2: 8/10](refinements/1_baseline/round2/); [Round 3: 9/10](refinements/1_baseline/round3/); [Round 4: 9/10](refinements/1_baseline/round4/); [Round 5: 9/10](refinements/1_baseline/round5/); [Round 6: 9/10](refinements/1_baseline/round6/); [Round 7: 10/10](refinements/1_baseline/round7/); complete |
| 1 V3 | 4/10 | [Round 1: 7/10](refinements/1_v3/round1/); [Round 2: 8/10](refinements/1_v3/round2/); [Round 3: retained Round 2](refinements/1_v3/round3/design_decisions.md); [Round 4: retained Round 2](refinements/1_v3/round4/design_decisions.md); paused (no demonstrated improvement) |
| 2 baseline | 10/10 | Complete, no changes |
| 2 V3 | 2/10 | [Round 1: 6/10](refinements/2_v3/round1/); [Round 2: 8/10](refinements/2_v3/round2/); [Round 3: 10/10](refinements/2_v3/round3/); complete |

Subsequent frozen revisions will be retained separately and scored with the same automatic dual-injection verifier. A diagnosis or local partial pass is not signoff.

## Independently scored refinements

| Revision | Gates | Loop cases | Monotonic cases | Min. gain | Min. PM | Min. UGB | Max. rise | Area |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [1 baseline / round 1](refinements/1_baseline/round1/) | 7/10 | 64/77 | 65/77 | 103.98 dB | −31.07° | 58.93 kHz | 1.7557 dB | 0.1237 mm² |
| [1 V3 / round 1](refinements/1_v3/round1/) | 7/10 | 51/77 | 60/77 | 89.02 dB | 46.49° | 52.01 kHz | 14.8925 dB | 0.3980 mm² |
| [1 baseline / round 2](refinements/1_baseline/round2/) | 8/10 | 57/77 | 71/77 | 103.68 dB | 40.51° | 56.40 kHz | 1.9729 dB | 0.1760 mm² |
| [2 V3 / round 1](refinements/2_v3/round1/) | 6/10 | 77/77 | 77/77 | 102.51 dB | 60.66° | 61.52 kHz | 0.0000 dB | 1.0460 mm² |
| [1 baseline / round 3](refinements/1_baseline/round3/) | 9/10 | 30/77 | 67/77 | 102.58 dB | −1.89° | 95.29 kHz | 0.6839 dB | 0.2199 mm² |
| [1 V3 / round 2](refinements/1_v3/round2/) | 8/10 | 57/77 | 57/77 | 91.09 dB | 61.58° | 52.41 kHz | 2.8348 dB | 0.3365 mm² |
| [2 V3 / round 2](refinements/2_v3/round2/) | 8/10 | 77/77 | 77/77 | 96.74 dB | 62.59° | 78.83 kHz | 0.0000 dB | 0.4270 mm² |
| [1 baseline / round 4](refinements/1_baseline/round4/) | 9/10 | 60/77 | 74/77 | 102.58 dB | 32.14° | 76.13 kHz | 3.8385 dB | 0.2258 mm² |
| [1 baseline / round 5](refinements/1_baseline/round5/) | 9/10 | 62/77 | 72/77 | 102.56 dB | 37.68° | 74.52 kHz | 3.7243 dB | 0.2324 mm² |
| [2 V3 / round 3](refinements/2_v3/round3/) | **10/10** | 77/77 | 77/77 | 98.30 dB | 61.64° | 93.21 kHz | 0.0000 dB | 0.7142 mm² |
| [1 baseline / round 6](refinements/1_baseline/round6/) | 9/10 | 74/77 | 74/77 | 102.51 dB | 66.41° | 68.34 kHz | 1.4474 dB | 0.2326 mm² |
| [1 baseline / round 7](refinements/1_baseline/round7/) | **10/10** | 77/77 | 77/77 | 102.51 dB | 66.47° | 68.34 kHz | 0.0000 dB | 0.2326 mm² |

- Baseline #1 repaired dropout (independent worst 119.607 mV), preserving DC, PSRR/noise, normal/large line and all MC samples; it regressed strict loop closure and retains startup/load failures. Earlier monotonic blind version is preserved as a possible rollback.
- V3 #1 repaired startup, load and large-line gates using physical soft-start, mixed pass bank, gate isolation and bias diffusion changes. Dropout is 167.543 mV versus ≤166.667 mV; normal line excursion 13.704 mV versus ≤13.333 mV. Loop response now has a unique crossing in all 77 cases and all 18 held-high magnitudes monotonic, but gain, PM and normal monotonicity remain open.

Both revisions independently completed all 274 simulator calls with no execution errors. The blind scores and word counts remain separate.

Baseline #1 round 2 independently fixed startup and retained dropout (166.105 mV); load excursion 22.259 mV and loop shape/phase still fail. Both prior stronger-loop alternatives are preserved.

V3 #2 round 1 repaired the nonphysical operating points through branch-tracked bias and a starvation auxiliary, then added a small gate damping capacitor. The frozen result independently passes all 77 loop conditions with exactly zero cumulative rise, DC/Iq, startup, large line and mismatch. Remaining failures are dropout 170.155 mV, PSRR at 100 kHz 15.81 dB, load 31.818 mV/18.775 µs and normal line 26.020 mV/14.862 µs. Area estimate 1.046 mm². Both rounds completed all 274 calls without execution errors. Continue to score later revisions separately.

Baseline #1 round 3 independently repaired the remaining load gate (8.570 mV maximum excursion). It passes all nine non-loop gates, but its worst measured phase margin is −1.889°; 30/77 loop cases pass. The physical feedback feed-forward and compensation changes improved the transient response but substantially worsened loop closure. Retain the prior better-loop candidates for further refinement.

V3 #1 round 2 independently repaired dropout (163.978 mV), supplies at least 91.088 dB gain, 61.579° phase margin and 52.405 kHz UGB across all 77 cases. The remaining loop failure is magnitude monotonicity (20/77 cases fail, maximum rise 2.835 dB); the normal-line transient still fails at 14.960 mV versus ≤13.333 mV. Both rounds completed all 197 condition rows and 274 simulator calls with no execution errors. The blind scores remain unchanged.

V3 #2 round 2 retained perfect loop monotonicity and repaired dropout (160.728 mV), PSRR (minimum at 100 kHz 22.959 dB), load (10.605 mV, 3.031 µs) and normal-line (12.930 mV, 2.811 µs). Its estimated area fell from 1.0460 to 0.4270 mm². The independent scorer found a nonphysical FS −40 °C, VIN 1.2 V, low-load DC solution (361.55 V error and 14.88 A apparent Iq), although the local sweep had reported a clean grid. Startup at SF 125 °C, VIN 1.08 V also overshoots 37.189 mV versus ≤33.333 mV. Do not interpret that nonphysical DC branch as a plausible silicon operating point; it is a reproducibility/operating-point robustness failure. All 274 invocations and 197 condition rows completed with zero execution errors. The revision is therefore 8/10, not the local anticipated 9/10.

Baseline #1 round 4 retained the nine non-loop gates and doubled complete loop coverage from 30/77 to 60/77, while 74/77 curves are monotonic. Minimum phase margin improved from −1.889° to 32.136° but is still below 60°. Worst load excursion remains in spec at 9.715 mV, dropout 157.738 mV and mismatch 30/30. The agent also found a separate local 77/77 loop solution that regressed startup and load; it is not the selected or independently scored candidate. All 197 rows and 274 simulator calls completed with no execution errors.

V3 #1 round 3 did not promote a new circuit. Its journal documents an internal gate-driver oscillation near 2.4 MHz in the FS cold normal-line case. Adaptive isolation, nested Miller compensation and source degeneration each introduced other DC, dropout, phase-margin or transient failures. The exact round-2 SHA and independently verified 8/10 score are retained. The next exploration should address driver architecture rather than further single-value tuning. No duplicate score or measurements are claimed for the unchanged circuit.

Baseline #1 round 5 preserved all nine non-loop gates and modestly improved overall loop coverage to 62/77 and minimum PM to 37.682°. All held-high curves are monotonic, but five normal cases are not. Load excursion is 9.938 mV, dropout 157.549 mV, mismatch 30/30. Architectural experiments with switched or nonlinear compensation and transient pulses encountered DC branch, dropout or stability regressions. Independent execution completed all 274 calls without errors. A further bounded architectural attempt is underway; continued marginal tuning is not a new signoff.

**V3 #2 round 3 is the first independently verified V3 10/10 under this protocol.** All 197 rows and 274 simulations completed, including all 77 loop cases. Replacing the high-resistance nonlinear poly models with physical generic-poly resistors, retuning compensation, and delaying the startup bypass release removed the observed nonphysical DC convergence branch and corrected startup. Independent maximum DC error 4.856 mV, Iq 195.909 µA, dropout 160.727 mV, startup overshoot 14.424 mV, load excursion 11.810 mV/2.760 µs, line 12.769 mV/2.637 µs, large-line peak +5.039%, mismatch 30/30. The agent additionally reported 405/405 direct OP solves across three tolerance settings; those are supplementary local diagnostics, not the independent gate. Area rises to 0.7142 mm². This is a feedback-assisted pass, not a second blind success. The exact circuit is frozen and this arm is complete.

Baseline #1 round 6 made substantial architectural progress using a current-limited compensation shunt with independent bias and a physical negative-output clamp. Independently all 77 cases meet gain, phase, UGB and unique-crossing criteria; only magnitude monotonicity fails in three cases (max 1.4474 dB rise), 74/77 total. All other gates retained, load 9.979 mV excursion, startup overshoot 14.419 mV, dropout 157.932 mV, MC30/30. All 274 invocations and 197 condition rows completed with no execution errors. A further bounded round addresses these three cases.

V3 #1 round 4 completed a bounded architecture investigation without promoting a new circuit. Its journal documents a continuous current mirror that suppresses the local FS cold transient oscillation but sacrifices cold dropout headroom; LVT restores drive but fails hot-light-load regulation. A current-steering alternative meets selected DC, dropout and transient checks but seriously regresses loop phase margin and magnitude monotonicity. Adaptive lead, degeneration and transient-assist alternatives likewise introduce DC/Iq, stability or line failures. The practical blocker is simultaneously achieving cold gate drive, hot-light-load shutoff and wide-PVT stability. The exact independently scored round-2 circuit (SHA256 `0f30f6e6ba37cd306e00170ac8e16f0d55b30cda6fb8f3fa24ca5273db82dcc5`, 8/10) remains the strongest demonstrated candidate. This arm is paused; no duplicate score is claimed.

**Baseline #1 round 7 independently closes all 10 gates.** The only netlist delta from round 6 is the pass-gate series xhigh poly resistor geometry, W/L 0.35/0.075 µm to 1/0.14 µm; the larger effective body length and modified parasitic/head-resistance partition are plausible explanations, not proven causality. All 77 corrected loop conditions now have zero cumulative magnitude rise, min gain 102.508 dB, PM 66.474°, UGB 68.335 kHz. Held-1.8 V minimum PM 67.708°. DC error 8.291 mV, Iq 192.006 µA, dropout 157.932 mV, startup overshoot 14.419 mV; load 9.979 mV and normal line 6.622 mV, both never exceed the settling band. Large-line peak +1.210%; independent mismatch yield 29/30 (96.667%), differing from local 30/30. All 197 condition rows and 274 simulator calls completed with zero execution errors. Area estimate 0.2326 mm² (45 device extrapolation warnings). Exact SHA `312830e50ffbb0eacef9fbff14c3fb07ce053d014c7dca6e90f22b0de5ab1f2a`. Freeze this arm.

## Final outcomes

| Arm | Blind | After own-feedback continuation | Min gain | Min PM | Min UGB | Est. area |
|---|---:|---:|---:|---:|---:|---:|
| 1 baseline | 6/10 | [10/10](refinements/1_baseline/round7/) | 102.51 dB | 66.47° | 68.34 kHz | 0.2326 mm² |
| 1 V3 | 4/10 | [8/10](refinements/1_v3/round2/) | 91.09 dB | 61.58° | 52.41 kHz | 0.3365 mm² |
| 2 baseline | 10/10 | [10/10](results/2_baseline/) (blind, unchanged) | 90.69 dB | 61.28° | 60.91 kHz | 0.1517 mm² |
| 2 V3 | 2/10 | [10/10](refinements/2_v3/round3/) | 98.30 dB | 61.64° | 93.21 kHz | 0.7142 mm² |

Baseline blind 1/2 full passes versus V3 0/2. With unequal own-feedback continuation, baseline 2/2 versus V3 1/2. These four runs do not establish a general skill benefit or penalty; the feedback round counts and unknown total model-token usage prevent a compute-matched comparison. The first baseline pass has the supplemental weak compensation bias concern documented in [discussion](DISCUSSION.md); an electrical pass is not equivalent to layout or silicon signoff. No additional unscored design has been promoted. All agents are stopped; the unresolved V3 #1 remains preserved for future research.
