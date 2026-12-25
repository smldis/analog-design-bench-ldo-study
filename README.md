# Independent Analog Design Bench 0.8 V LDO skill study

**Acknowledgements.** This is noncommercial independent research, made possible by [Zhishuai (Token) Zhang / Arcadia-1](https://github.com/Arcadia-1) and the [Analog Design Bench Team](https://analog-design-bench.tokenzhang.com/). We particularly acknowledge **Jing Wang**, author of the `sky130-ldo-ota5-robust-pvt-mc` task. The benchmark, reference solution, original electrical verifier, and V3 design skill are their work, not ours. Cite *Analog Design Bench Team, Long-Horizon Analog Design Bench: Benchmarking Agents on Hours-Long Analog and Mixed-Signal Circuit Design Tasks*, [arXiv:2609.33356v2](https://arxiv.org/abs/2609.33356v2), Dec 17, 2026. Project source: [Arcadia-1/analog-design-bench](https://github.com/Arcadia-1/analog-design-bench); [Experiment Skills](https://analog-design-bench.tokenzhang.com/skills). Also thanks to SkyWater/open-source PDK and ngspice contributors, and OpenPDKs developers for published rules and layout generators.

## Overview

This fresh study compares baseline agents against the published V3 analog-design skill on a **0.8 V, 30 mA LDO** using a corrected dual-injection stability verifier, a **90 dB** minimum loop gain, and a hard monotonic loop-magnitude constraint.

- [New results and designs](ldo08/stability_v2/RESULTS.md) — four fresh blind outcomes, first 10/10 design: [repeat 2 baseline](ldo08/stability_v2/results/2_baseline/) · [transistor schematic](ldo08/stability_v2/results/2_baseline/SCHEMATIC.md).
- **Final continuation:** [baseline #1 10/10](ldo08/stability_v2/refinements/1_baseline/round7/) · [transistor schematic](ldo08/stability_v2/refinements/1_baseline/round7/SCHEMATIC.md), [final four-arm comparison](ldo08/stability_v2/REFINEMENTS.md#final-outcomes). Three of four designs now independently satisfy all ten gates (one blind, two feedback-assisted).
- [Engineering discussion](ldo08/stability_v2/DISCUSSION.md) · [feedback continuation](ldo08/stability_v2/REFINEMENTS.md), including the independently verified [V3 #2 feedback-assisted 10/10 design](ldo08/stability_v2/refinements/2_v3/round3/) · [transistor schematic](ldo08/stability_v2/refinements/2_v3/round3/SCHEMATIC.md).
- [Task and operating conditions](ldo08/stability_v2/TASK.md) · [machine-readable spec](ldo08/stability_v2/spec.toml)
- [Reproducible protocol and solver tools](ldo08/stability_v2/README.md)
- [Earlier stability-method diagnosis](https://github.com/smldis/analog-design-bench-ldo-study/blob/archive/ldo08-voltage-only/ldo08/STABILITY-DIAGNOSTIC.md)

Earlier designs and scores are superseded, not carried forward. The original snapshots remain accessible only as historical studies: [0.8 V voltage-only experiment](https://github.com/smldis/analog-design-bench-ldo-study/tree/archive/ldo08-voltage-only), [1.2 V experiment](https://github.com/smldis/analog-design-bench-ldo-study/tree/archive/ldo-1p2v).

## Latest exploratory design: Astra High compact LDO

**10/10 independent gates passed · 0.01946 mm² estimated area · 73.8% smaller than the original Astra High design.** The compact sizing is the latest version of the single product-oriented baseline; it is not part of the matched-pair results.

[Compact results, full spec comparison and reproduction](ldo08/stability_v2/astra-high-product-baseline/compact/README.md) · [Optimized netlist](ldo08/stability_v2/astra-high-product-baseline/compact/circuit.spi) · [Engineering discussion](ldo08/stability_v2/astra-high-product-baseline/compact/DISCUSSION.md) · [Original 0.0744 mm² results and separate product concept](ldo08/stability_v2/astra-high-product-baseline/README.md). The [original transistor schematic](ldo08/stability_v2/astra-high-product-baseline/schematic/README.md) shows identical connectivity, but the compact netlist supersedes its sizing.

| Metric | Spec | Compact result |
|---|---|---:|
| Independent gates / loops | 10/10, 77/77 | ✅ 10/10, 77/77 |
| Loop gain / minimum PM / minimum UGB | ≥90 dB / 60° / 50 kHz | ✅ 96.322 dB / 69.584° / 61.403 kHz |
| DC error / maximum Iq | ≤13.333 mV / 200 µA | ✅ 7.599 mV / 186.248 µA |
| Noise rms | ≤100 µV | ✅ 67.016 µV |
| Load excursion / settling | ≤13.333 mV / 5 µs | ✅ 10.989 mV / 3.175 µs |
| Line excursion / settling | ≤13.333 mV / 5 µs | ✅ 5.176 mV / 0 µs |
| Large-signal line peak overshoot | ≤10% | ✅ +1.063% |
| Estimated area | Not scored | **0.01946 mm²** |

### Area distribution

![Compact LDO PCell-fit treemap](ldo08/stability_v2/astra-high-product-baseline/compact/compact-LDO-component-area-map.png)

### Independent transient responses

Nine load-step, nine normal line-step and eighteen large-signal line-step conditions, replayed with the exact compact netlist. All 36 replay metrics match the independent verifier.

![Compact load-step response](ldo08/stability_v2/astra-high-product-baseline/compact/transients/load-step.png)

![Compact line-step response](ldo08/stability_v2/astra-high-product-baseline/compact/transients/line-step.png)

![Compact 1.8 V line-step response](ldo08/stability_v2/astra-high-product-baseline/compact/transients/line-step-1p8V.png)

## Experiment

Two fresh independent matched pairs: no-skill baseline and [design-analog-circuits V3](https://analog-design-bench.tokenzhang.com/skills/design-analog-circuits/v3.md). The arms have the same starter, simulator, operating conditions, public dual-injection diagnostic tool, resource allocation, and inherited agent model/effort; only the V3 arm receives the V3 skill. No previous candidate or results are supplied. Freeze and score candidate bytes independently. Feedback-assisted continuation, if needed, is tracked separately from blind attempts.

## Benchmark operating conditions

| Condition | Bench coverage |
|---|---|
| Input voltage | 1.08, 1.20, 1.32 V normally; 1.8 V held for additional AC measurements and large-signal line transient |
| Reference and bias | External 0.533333 V and 50 µA bias supply; external feedback divider (300 kΩ / 600 kΩ) |
| DC load | 1, 10, 30 mA |
| Process and temperature | TT, FF, SS, FS, SF; −40, 27, 125 °C (135 DC combinations) |
| Output network | Nominal 1 µF / 50 mΩ; 0.8/1.2 µF crossed with 20/100 mΩ |
| Dropout | 30 mA; VIN 0.76–1.20 V across all five corners and three temperatures |
| Loop stability | 59 normal-supply cases plus 18 held-1.8 V cases; dual injection, 100 points/decade from 1 Hz to 100 MHz |
| Load transient | 1 → 25 → 1 mA, 200 ns edges |
| Normal line transient | 1.32 → 1.08 → 1.32 V, 200 ns edges, 10 mA |
| Large-signal line transient | VIN step to 1.8 V at 20 µs, held until 70 µs; 200 ns rise; 18 corner/load/network cases |
| Startup | 80 Ω load; 20 µs supply ramp starts at 1 µs |
| Dynamic PVT | TT/27 °C/1.20 V, SS/125 °C/1.08 V, FF/−40 °C/1.32 V, SF/125 °C/1.08 V, FS/−40 °C/1.32 V |
| PSRR | Nine nominal supply/load and five representative PVT points |
| Noise | 10 Hz–1 MHz at TT/27 °C/1.2 V, 10 mA |
| Mismatch | 30 deterministic process-plus-local-mismatch samples (seeds 72000–72029) |

SKY130 1.8 V-class physical devices only; no ideal or behavioral components in the DUT. No additional device-dimension discretization or area gate.

## Electrical specifications

| Metric | Specification |
|---|---|
| VOUT | 0.8 V |
| DC error | ≤13.333 mV |
| Iq | 0–200 µA |
| Dropout at 30 mA | ≤166.667 mV |
| Loop gain at 1 Hz | **≥90 dB** |
| Loop magnitude | **Non-increasing from 1 Hz to 100 MHz** (maximum cumulative rise ≤0.001 dB, numerical tolerance only) |
| Phase margin / UGB | ≥60° / ≥50 kHz, exactly one downward unity crossing |
| PSRR (100 Hz / 1 kHz / 100 kHz / 1 MHz) | ≥40 / 40 / 20 / 10 dB |
| Output noise | ≤100 µVrms |
| Startup | Sustained 90% of target by 30 µs from simulation start; ±2% settling ≤10 µs after ramp; overshoot ≤33.333 mV |
| Load and normal line | Excursion ≤13.333 mV; settle within ±10 mV in ≤5 µs |
| Large-signal line | Peak positive deviation ≤10% of target (0.88 V ceiling); pre/post regulation inside DC band |
| Mismatch | ≥90% yield within 0.78–0.82 V |

All 77 loop cases must pass all loop criteria. Exactly 197 condition rows and 274 simulator invocations constitute full signoff: 102 unchanged nonloop cases, 77 dual-injection conditions × two AC runs, and 18 large-signal line-transient tests.

## Layout

- `ldo08/stability_v2/TASK.md`, `spec.toml`: new specification.
- `ldo08/stability_v2/loop_measure.py`: public dual-injection model and analysis.
- `ldo08/stability_v2/verify.py`, `run.sh`: independent ten-gate verifier using the pinned upstream nonloop testbench material.
- `ldo08/stability_v2/prepare-solvers.py`, `feedback.py`: fresh workspaces and measurement-only feedback.
- `ldo08/stability_v2/RESULTS.md`: new outcomes and candidate links.
- `metadata/pins.json`: benchmark, skill, starter, simulator digest. The image includes SKY130 models and ngspice 46 KLU.

## Reproduce

From the repository root on Linux x86-64 with git, Python 3.11+, bash, curl, tar, taskset, unshare, bwrap and user namespaces:

```sh
bash ldo08/recover-simulator.sh
python3 ldo08/stability_v2/prepare-solvers.py fresh-ldo08-v2 v3.md
```

Evaluate a frozen candidate:

```sh
bash ldo08/stability_v2/run.sh . path/to/circuit.spi ldo08-v2-output
```

Add `--smoke` for execution-only testing or `--loop-only` for all 77 loop conditions. The [protocol README](ldo08/stability_v2/README.md) contains public solver commands and implementation details. The PCell-fitted area estimate is unchanged; [measured Magic PCell fit source](https://github.com/chennakeshavadasa/SCH_AREA_ESTIMATOR/tree/a2e3a042dccc55041b1346c87e394354a4585343/sky130).

## License and publication boundary

The upstream project separates Apache-2.0 software from CC BY-NC 4.0 benchmark content, including tasks, reference assets, testbench fixtures, docs and benchmark results. See `metadata/upstream-LICENSE.txt` and the [original license](https://github.com/Arcadia-1/analog-design-bench/blob/d47cd153b915efa5ec6b524000bc15647c9b825f/LICENSE). This independent research is noncommercial. The generated benchmark-derived run logs and circuits are research artifacts, with upstream attribution. Do not treat this as commercial-use permission, reuse benchmark material for training, or redistribute it as an original benchmark. Third-party PDK, simulator and dependencies retain their respective licenses. This bundle intentionally omits the upstream dataset, reference circuits, verifier source, OCI layers, PDK files, account data, private session history and credentials; retrieve the upstream material directly from its authorized sources if replaying. No STMicroelectronics proprietary circuits, data or credentials are part of the experiments.
