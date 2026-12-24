# Independent Analog Design Bench 0.8 V LDO skill study

**Acknowledgements.** This is noncommercial independent research, made possible by [Zhishuai (Token) Zhang / Arcadia-1](https://github.com/Arcadia-1) and the [Analog Design Bench Team](https://analog-design-bench.tokenzhang.com/). We particularly acknowledge **Jing Wang**, author of the `sky130-ldo-ota5-robust-pvt-mc` task. The benchmark, reference solution, original electrical verifier, and V3 design skill are their work, not ours. Cite *Analog Design Bench Team, Long-Horizon Analog Design Bench: Benchmarking Agents on Hours-Long Analog and Mixed-Signal Circuit Design Tasks*, [arXiv:2609.33356v2](https://arxiv.org/abs/2609.33356v2), Dec 17, 2026. Project source: [Arcadia-1/analog-design-bench](https://github.com/Arcadia-1/analog-design-bench); [Experiment Skills](https://analog-design-bench.tokenzhang.com/skills). Also thanks to SkyWater/open-source PDK and ngspice contributors, and OpenPDKs developers for published rules and layout generators.

## Overview

Two independent paired experiments compare a no-skill baseline against the published V3 analog-design skill on a more demanding **0.8 V, 30 mA, high-gain LDO**. The first four blind designs and subsequent feedback-assisted revisions are recorded separately.

- [Electrical results and specifications](ldo08/RESULTS.md) — four original blind designs and per-metric specification/pass/fail tables.
- [Feedback-assisted revisions](ldo08/REFINEMENTS.md) — latest independently evaluated designs and signoff status.
- [Circuit netlists and design journals](ldo08/RESULTS.md#individual-candidates) — exact frozen designs, measurements and area estimates.
- [Task and machine-readable specifications](ldo08/TASK.md) · [spec.toml](ldo08/spec.toml).
- [Discussion](ldo08/DISCUSSION.md) — engineering-process observations and tradeoffs.
- [Machine-readable blind results](ldo08/results/index.json).
- [Archived 1.2 V study](https://github.com/smldis/analog-design-bench-ldo-study/tree/archive/ldo-1p2v) — all eight original designs and their schematics.

## Experiment

The experiment consists of two independent paired attempts: a no-skill baseline and [design-analog-circuits V3](https://analog-design-bench.tokenzhang.com/skills/design-analog-circuits/v3.md) (paper skill #6).

- Identical task, starter netlist, physical component guidance, simulator, resources and inherited OpenAI agent model/effort within each pair; V3 is the only treatment.
- Four CPU-affinity slots per arm, approximately 30-minute cap for the blind attempts, network-isolated simulator, no hidden verifier source or reference solution available to solvers.
- Each agent recorded a chronological design journal. Candidates were frozen and independently evaluated using the adapted 179-simulation electrical verifier. No area gate was added.
- After each blind attempt, the original agent can continue from its own exact failing measurement cases until all ten independent gates pass. These feedback-assisted revisions do not overwrite or replace the blind results.

## Benchmark operating conditions

The task targets a **0.8 V, 30 mA PMOS-pass LDO with an external 1 µF output capacitor**, restricted to the SKY130 1.8 V MOS voltage class. It is an independent adaptation of the [pinned original task](https://github.com/Arcadia-1/analog-design-bench/blob/d47cd153b915efa5ec6b524000bc15647c9b825f/tasks/sky130-ldo-ota5-robust-pvt-mc/instruction.md).

| Condition | Bench coverage |
|---|---|
| Input voltage | 1.08, 1.20, 1.32 V normally; 1.8 V for large-signal line transient |
| Reference and bias | External 0.533333 V reference and 50 µA bias supply; external feedback divider (300 kΩ / 600 kΩ) |
| DC load | 1, 10, 30 mA; specified minimum load 1 mA |
| Process and temperature | TT, FF, SS, FS, SF; −40, 27, 125 °C (135 DC combinations) |
| Output network | Nominal 1 µF / 50 mΩ ESR; extremes 0.8 and 1.2 µF crossed with 20 and 100 mΩ ESR |
| Dropout | 30 mA; VIN sweep 0.76–1.20 V across all five processes and three temperatures |
| Loop stability | 59 cases: nine nominal TT supply/load points, ten representative PVT/load points, 40 representative PVT/load/output-network extremes. Voltage-injection sweep 1 Hz–100 MHz, 50 points per decade |
| Load transient | 1 → 25 → 1 mA with 200 ns edges |
| Normal line transient | 1.32 → 1.08 → 1.32 V with 200 ns edges at 10 mA |
| Large-signal line transient | Step VIN to 1.8 V at 20 µs, 200 ns rise, hold until 70 µs; 18 cases including 1/30 mA loads at each representative PVT and SS output-network extremes |
| Startup | 80 Ω resistive load (10 mA nominal), 20 µs input ramp starting at 1 µs |
| Dynamic corner coverage | TT/27 °C/1.2 V, SS/125 °C/1.08 V, FF/−40 °C/1.32 V, SF/125 °C/1.08 V, FS/−40 °C/1.32 V; output-network extremes as specified by each bench |
| PSRR | Nine nominal TT supply/load points and five representative PVT conditions at 30 mA; 100 Hz, 1 kHz, 100 kHz and 1 MHz |
| Noise | Integrated 10 Hz–1 MHz at TT/27 °C/1.2 V, 10 mA |
| Mismatch | 30 deterministic process-plus-local-mismatch samples (seeds 72000–72029) at 1.2 V/27 °C, 10 mA |

## Electrical specifications

| Metric | Specification |
|---|---|
| Target output | 0.8 V |
| DC regulation | Maximum absolute error ≤13.333 mV |
| Quiescent current | 0–200 µA |
| Dropout at 30 mA | ≤166.667 mV |
| Loop gain at 1 Hz | ≥100 dB |
| Phase margin / UGB | ≥60° / ≥50 kHz |
| PSRR (100 Hz / 1 kHz / 100 kHz / 1 MHz) | ≥40 / 40 / 20 / 10 dB |
| Integrated output noise | ≤100 µVrms |
| Startup | Sustained 90% of target by 30 µs from simulation start; settle within ±2% in ≤10 µs after supply ramp; overshoot ≤33.333 mV |
| Load and normal line transients | Excursion ≤13.333 mV; settle within ±10 mV in ≤5 µs |
| Large-signal line transient | Peak positive deviation ≤10% of target (0.88 V maximum); pre-step and final regulation inside DC band |
| Mismatch | ≥90% yield within 0.78–0.82 V |

See the [complete metric-by-metric results](ldo08/RESULTS.md) and [current refinement results](ldo08/REFINEMENTS.md).

## Designs

| Original blind design | Independent gates | Frozen circuit |
|---|---:|---|
| Repeat 1 baseline | 9/10 ❌ | [Netlist](ldo08/results/1_baseline/circuit.spi) |
| Repeat 1 V3 | 7/10 ❌ | [Netlist](ldo08/results/1_v3/circuit.spi) |
| Repeat 2 baseline | 8/10 ❌ | [Netlist](ldo08/results/2_baseline/circuit.spi) |
| Repeat 2 V3 | 6/10 ❌ | [Netlist](ldo08/results/2_v3/circuit.spi) |

**First full-pass design under the original voltage-only verifier:** Repeat 1 baseline, refinement round 1. All 10 grouped gates pass; 179 simulations completed without errors. Minimum loop gain 111.66 dB, phase margin 64.66°, UGB 61.92 kHz, worst dropout 138.73 mV, large-signal line overshoot +1.575%, mismatch yield 100%, estimated PCell area 0.1682 mm². [Netlist](ldo08/refinements/1_baseline/round1/circuit.spi) · [Verifier outputs](ldo08/refinements/1_baseline/round1/verifier/) · [Journal](ldo08/refinements/1_baseline/round1/design_decisions.md).

For later independent revisions, see the [refinement record](ldo08/REFINEMENTS.md). Schematic and electrical verification are distinct; circuit netlists are the simulation inputs. A [supplemental stability diagnostic](ldo08/STABILITY-DIAGNOSTIC.md) identifies an optimistic voltage-only loop margin; original electrical scores are preserved.

## Layout

- `metadata/pins.json`: benchmark commit, exact V3 file checksum, starter checksum and pinned AMD64 simulator OCI digest. The image includes SKY130 models and ngspice 46 KLU.
- `ldo08/TASK.md` and `ldo08/spec.toml`: task and electrical requirements.
- `ldo08/verify.py`, `run.sh`, `test_verify.py`: adapted verifier, isolated execution and unit tests. The original verifier and decks are checked against pinned hashes at runtime.
- `ldo08/prepare-solvers.py` and `run-solver.sh`: identical isolated starter workspaces and public diagnostic benches.
- `ldo08/results/index.json` and `ldo08/results/<arm>/`: frozen blind netlists, hashes, verifier reports, design journals and PCell area estimates.
- `ldo08/refinements/<arm>/<round>/` and `ldo08/REFINEMENTS.md`: separately preserved feedback-assisted candidates, verified scores, exact hashes and journals.
- `ldo08/feedback.py`: measurement-only feedback extracted from the candidate's own independent signoff.
- `ldo08/VALIDATION.md`: replay of the earlier 1.2 V design under the more demanding specification.

## Replay the electrical score and area estimate

On Linux x86-64, prerequisites: git, Python 3.11+ (standard library), bash, curl, tar, `taskset`, `unshare`, `bwrap`, sha256sum. The execution wrappers need user namespaces permitted by the host. The recovery script downloads the pinned benchmark, V3 skill and digest-checked rootless simulator image; no Docker daemon is required.

From the repository root:

```sh
bash ldo08/recover-simulator.sh
bash ldo08/run.sh . ldo08/refinements/1_baseline/round1/circuit.spi ldo08-output-full
```

The expected result is 10/10 independent gates. A nonzero process exit can mean a valid scored circuit failed a gate. For a smoke test append `--smoke`; this tests execution, not full signoff.

For the selected Magic PCell-fitted area metric alone, no local PDK installation is needed. It downloads the pinned public measured-device database and estimator on first use:

```sh
python3 code/area/pcell_compare.py ldo08/refinements/1_baseline/round1/circuit.spi --cache upstream-cache/pcell --output area.json
```

The selected area estimate uses [Chennakeshavadasa's SCH_AREA_ESTIMATOR](https://github.com/chennakeshavadasa/SCH_AREA_ESTIMATOR/tree/a2e3a042dccc55041b1346c87e394354a4585343/sky130) and its measured Magic PCell fits. The adapter converts total to per-finger MOS width, continuously interpolates resistor fits, and handles hierarchy and multiplicity. The original 30% routing allowance is retained. The comparison uses this one estimate only, with no dimensions snapped to a discrete grid.

## Fresh solver repeats

Prepare independent starting directories:

```sh
bash ldo08/recover-simulator.sh
python3 ldo08/prepare-solvers.py fresh-ldo08 v3.md
```

Launch two independent agents with no inherited circuit history and identical instructions to read their own `/app/instruction.md`, use the public diagnostic benches and design a valid physical netlist. Only the V3 arm receives the V3 skill. Use the wrapper `bash ldo08/run-solver.sh . fresh-ldo08 1_baseline <command>` (V3 arm: `1_v3`). Give both arms the same budget/resources. Adapt CPU sets to equal available CPU sets on another host. The host shell can have broader visibility than the simulator, so enforce the separate agent workspaces through the harness. Freeze exact candidate bytes before independently scoring. For feedback-assisted continuation, extract the candidate's own measurement-only feedback with `ldo08/feedback.py` and record subsequent versions separately.

## License and publication boundary

The upstream project separates Apache-2.0 software from CC BY-NC 4.0 benchmark content, including tasks, reference assets, testbench fixtures, docs and benchmark results. See `metadata/upstream-LICENSE.txt` and the [original license](https://github.com/Arcadia-1/analog-design-bench/blob/d47cd153b915efa5ec6b524000bc15647c9b825f/LICENSE). This independent research is noncommercial. The generated benchmark-derived run logs and circuits are research artifacts, with upstream attribution. Do not treat this as commercial-use permission, reuse benchmark material for training, or redistribute it as an original benchmark. Third-party PDK, simulator and dependencies retain their respective licenses. This bundle intentionally omits the upstream dataset, reference circuits, verifier source, OCI layers, PDK files, account data, private session history and credentials; retrieve the upstream material directly from its authorized sources if replaying. No STMicroelectronics proprietary circuits, data or credentials are part of the experiments.
