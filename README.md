# Independent Analog Design Bench LDO skill study

**Acknowledgements.** This is noncommercial independent research, made possible by [Zhishuai (Token) Zhang / Arcadia-1](https://github.com/Arcadia-1) and the [Analog Design Bench Team](https://analog-design-bench.tokenzhang.com/). We particularly acknowledge **Jing Wang**, author of the `sky130-ldo-ota5-robust-pvt-mc` task. The benchmark, reference solution, original electrical verifier, and V3 design skill are their work, not ours. Cite *Analog Design Bench Team, Long-Horizon Analog Design Bench: Benchmarking Agents on Hours-Long Analog and Mixed-Signal Circuit Design Tasks*, [arXiv:2609.33356v2](https://arxiv.org/abs/2609.33356v2), Dec 17, 2026. Project source: [Arcadia-1/analog-design-bench](https://github.com/Arcadia-1/analog-design-bench); [Experiment Skills](https://analog-design-bench.tokenzhang.com/skills). Also thanks to SkyWater/open-source PDK and ngspice contributors, and OpenPDKs developers for published rules and layout generators.

## Experiment

**Complete:** eight independently verified runs. See [results and process critique](RESULTS.md), [machine-readable results](results/index.csv), and [all eight circuit schematics](RESULTS.md#circuit-schematics).

One early pilot and three independent paired repeats: no-skill baseline vs published design-analog-circuits V3 (paper skill #6). Both arms of each pair use identical task/starter, simulator, resources and same inherited OpenAI agent model/effort; only V3 receives the skill. Repeats include identical explicit minimal component guidance in both arms (no ideal components inside DUT). The pilot therefore should be shown separately. Four CPU affinity slots per arm, ~20-minute cap, network-isolated simulator, no hidden verifier or reference available to solvers. Agents report their own chronological design decisions; the coordinator freezes artifacts and then scores with the original verifier. Cloud connection interruptions occurred. Do not equate this with the paper's six-hour DeepSeek V4 Pro experiments, claim causal effect from a few stochastic runs, or infer token consumption from tool calls. Exact inherited model identity and token totals were not exposed; the nested CLI telemetry probe could not initialize in the cloud sandbox. Machine-scoped conversation/system instructions are not exported. The workflow and score replay are reproducible; new solver sessions are inherently stochastic and cannot promise identical trajectories without an explicit equivalent agent/model configuration.

## Benchmark operating conditions

The task targets a **1.2 V, 30 mA PMOS-pass LDO with an external 1 µF output capacitor**. These conditions are important when interpreting a passing design; they are not a general-purpose LDO specification. Source: [pinned task specification](https://github.com/Arcadia-1/analog-design-bench/blob/d47cd153b915efa5ec6b524000bc15647c9b825f/tasks/sky130-ldo-ota5-robust-pvt-mc/instruction.md).

| Condition | Bench coverage |
|---|---|
| Input voltage | 1.62, 1.80, 1.98 V |
| Reference and bias | External 0.8 V reference and 50 µA bias supply; external feedback divider (300 kΩ / 600 kΩ) |
| DC load | 1, 10, 30 mA; specified minimum load is 1 mA |
| Process and temperature | TT, FF, SS, FS, SF; −40, 27, 125 °C (135 DC combinations) |
| Output network | Nominal 1 µF / 50 mΩ ESR; extremes 0.8 and 1.2 µF crossed with 20 and 100 mΩ ESR |
| Dropout | 30 mA; input sweep from 1.15 to 1.80 V across process and temperature |
| Loop stability | Nominal TT supply/load grid; representative PVT corners at 1 and 30 mA, also across the output-network extremes |
| Load transient | 1 → 25 → 1 mA with 200 ns edges; excursion ≤ 20 mV, settling within ±15 mV in ≤ 5 µs |
| Line transient | 1.98 → 1.62 → 1.98 V with 200 ns edges, at 10 mA; same excursion and settling limits |
| Startup | 120 Ω resistive load (10 mA nominal), 20 µs input ramp starting at 1 µs; sustained 90% of target by 30 µs from simulation start |
| Dynamic corner coverage | TT/27 °C/1.8 V, SS/125 °C/1.62 V, FF/−40 °C/1.98 V, SF/125 °C/1.62 V and FS/−40 °C/1.98 V; output-network extremes additionally tested at SS/125 °C/1.62 V |
| PSRR | Nominal TT supply/load grid and five representative PVT conditions at 30 mA; 100 Hz, 1 kHz, 100 kHz and 1 MHz |
| Noise | Integrated 10 Hz–1 MHz at TT/27 °C/1.8 V, 10 mA |
| Mismatch | 30 process-plus-local-mismatch samples at 1.8 V/27 °C, 10 mA; ≥90% within 1.17–1.23 V |

**Interpretation:** The fixed external output capacitance and nonzero minimum load can favor a simple OTA directly driving the pass transistor. The benchmark does not establish no-load operation, response to 0 → 30 → 0 mA steps, faster edges, stability outside the specified capacitor/ESR range, or post-layout parasitic robustness. Those are worthwhile additional validation tests, not failures of the existing verifier. No area limit is imposed. See the [per-metric specifications and pass/fail results](RESULTS.md#electrical-signoff-and-selected-area-estimate).

## Layout

- `metadata/pins.json`: benchmark commit, exact V3 file checksum, starter checksum and pinned AMD64 simulator OCI digest. The image includes SKY130 models and ngspice 46 KLU.
- `prompts/`: repeat prompt template, pilot protocol notes. The original task and V3 material are retrieved from their published sources with pinned checksums.
- `code/`: the original rootless simulator wrapper, independent verifier wrapper, supplemental measured-PCell estimator adapter, optional transient measurement script. The supplemental wrapper preserves the original 9-gate score; no area penalty, discrete W/L snapping or extra legality condition.
- `results/index.json` and `index.csv`: completed, independently verified runs only. Each run folder contains frozen circuit, hash, unchanged verifier output/reports, design journal and (in the private archive) command/result logs. Public repository omits raw command logs containing upstream material; running arms are omitted until final results exist. The private command logs are execution traces rather than full private model transcripts. The retained simulator outputs are not proof that all solver hypotheses are correct.

## Replay the original electrical score and area estimate

On Linux x86-64, prerequisites: git, Python 3 (standard library), bash, curl, Docker (for acquiring the pinned rootfs, or an equivalent OCI unpacker), `taskset`, `unshare`, `bwrap`, sha256sum. The execution wrappers need user namespaces permitted by the host. CPU sets 0–3 and 4–7 are the original configuration; adapt to equal available CPU sets on another host. This setup script is a portable recipe for the same pinned OCI image, not the exact original OCI layer extraction command. The experiment itself ran a digest-checked rootless extraction (download helper retained), without Docker. The script has not been exercised on an independent Docker host yet.

```sh
bash scripts/prepare.sh
bash scripts/replay.sh 3_baseline
```

Replay backs up the destination candidate then checks out the selected archived bytes in the solver directory. It recomputes signoff and area in an isolated verifier directory. Expected score is in `results/index.csv`. A nonzero process exit can mean a valid scored circuit failed a gate. For the selected Magic PCell-fitted area metric alone, no local PDK installation is needed. It downloads the pinned public measured-device database and estimator on first use (not vendored):

```sh
python3 code/area/pcell_compare.py results/3_baseline/circuit.spi --cache upstream-cache/pcell --output area.json
```

We credit [Chennakeshavadasa's SCH_AREA_ESTIMATOR](https://github.com/chennakeshavadasa/SCH_AREA_ESTIMATOR/tree/a2e3a042dccc55041b1346c87e394354a4585343/sky130) for the measured Magic PCell fits. Our adapter makes the SKY130 total-width to per-finger-width conversion, uses continuous resistor-width interpolation rather than snapping, and handles hierarchy/multiplicity on literal geometry. The estimator's default 30% routing allowance is retained. It reports per-device PCell bounding boxes including border/terminal geometry, not DRC, LVS or routed area. The measured sweep only covers a limited geometry range; large finger banks and capacitors are extrapolations and warnings are emitted. Common-well placement could lower the actual area relative to individual PCell boxes. This is the only area metric used in the published comparison. No area gate or extra design restriction is introduced. Startup t90 is the sustained 90% of 1.2 V target (1.08 V), measured from ramp beginning (i.e. original t90 minus 1 µs); overshoot percentage is relative to the 1.2 V target. Load/line t90 at this absolute threshold is zero if all samples start and remain above 1.08 V. Do not confuse these with optional peak-relative recovery metrics in the supplemental transient script, which were considered but not adopted for the target-based comparison.

## Fresh solver repeats

After `prepare.sh`, launch two independent agents with no inherited circuit history and identical prompts (use `prompts/repeat-template.txt`; remove the V3-only clause for baseline). Adjust root and arm names and set a common deadline. They should use `repeats/run-arm <arm> <command>` and only their own solver sandbox. The direct host shell can have broader filesystem access, so enforce this boundary with your chosen harness; no hidden files should be visible to the model. The wrapper logs command, stdout/stderr and status automatically. Score only after freezing both candidates, with `supplemental/area/verify-with-area <arm>`. It is preferable for future studies to use an explicit agent model and token-metered runner; no token-extrapolation is used here.

## License and publication boundary

The upstream project separates Apache-2.0 software from CC BY-NC 4.0 benchmark content, including tasks, reference assets, testbench fixtures, docs and benchmark results. See `metadata/upstream-LICENSE.txt` and the [original license](https://github.com/Arcadia-1/analog-design-bench/blob/d47cd153b915efa5ec6b524000bc15647c9b825f/LICENSE). This independent research is noncommercial. The generated benchmark-derived run logs and circuits are research artifacts, with upstream attribution. Do not treat this as commercial-use permission, reuse benchmark material for training, or redistribute it as an original benchmark. Third-party PDK, simulator and dependencies retain their respective licenses. This bundle intentionally omits the upstream dataset, reference circuits, verifier source, OCI layers, PDK files, account data, private session history and credentials; retrieve the upstream material directly from its authorized sources if replaying. No STMicroelectronics proprietary circuits, data or credentials are part of the experiments.
