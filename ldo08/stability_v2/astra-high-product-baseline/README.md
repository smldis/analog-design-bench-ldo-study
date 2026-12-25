# Single Astra 6.3 High product-oriented baseline

**Latest sizing:** [compact U0](compact/README.md), 10/10 independent gates and 0.01946 mm² estimated area. This page preserves the original frozen result and separate product concept.

**Outcome: 10/10 independent gates passed.** Fresh isolated baseline, no V3 or previous candidate, GPT-6.3-Astra High confirmed at admission. Web research and normal analog engineering workflow were permitted; one design trajectory only. This exploratory experiment is not a matched comparison with the earlier native-agent pairs. The engineering goal additionally included a preliminary real-product component concept, with no assigned product or architecture. No independent-verifier feedback was given before freeze.

- [Astra Low transistor schematic](schematic/README.md), with reproduction source and connectivity validation.
- [Exact frozen circuit](circuit.spi), [design journal](design_decisions.md), [independent verification](verifier/), [area estimate](pcell-fit-area.json)
- [Product concept: 0.85 V PVDD3 companion supply for AD5770R](product_concept.md), [product-only measurements](product_sweep.csv), [product circuit and fixtures](product-fixtures/)
- [Local public loop measurements](loop_results.jsonl), [selected traces](verification.svg), [observable trace counts](trace-counts.json)
- SHA256 `3895e775c23e84014e5d2d728ef2f8afffd8ab112aafa6bbd2019f17b615c640`.

## Independent benchmark result

| Metric | Spec | Result |
|---|---|---:|
| Grouped gates | 10/10 | ✅ 10/10 |
| Complete / monotonic / single crossover loops | 77/77 each | ✅ 77/77 each |
| Max cumulative magnitude rise | ≤0.001 dB | ✅ 0.0000 dB |
| Min DC loop gain | ≥90 dB | ✅ 95.873 dB |
| Min normal / held-high PM | ≥60° | ✅ 66.917° / 68.139° |
| Min UGB | ≥50 kHz | ✅ 69.037 kHz |
| DC error | ≤13.333 mV | ✅ 3.809 mV |
| Iq | 0–200 µA | ✅ 91.951–187.113 µA |
| Dropout | ≤166.667 mV | ✅ 152.591 mV |
| PSRR 100 Hz / 1 kHz / 100 kHz / 1 MHz | ≥40 / 40 / 20 / 10 dB | ✅ 55.045 / 51.404 / 29.736 / 31.948 dB |
| Noise rms | ≤100 µV | ✅ 28.188 µV |
| Startup t90 / settling after ramp | ≤30 / 10 µs | ✅ 22.075 / 5.275 µs |
| Startup overshoot | ≤33.333 mV | ✅ 15.042 mV |
| Load excursion / settling | ≤13.333 mV / 5 µs | ✅ 9.830 mV / 0 µs |
| Normal line excursion / settling | ≤13.333 mV / 5 µs | ✅ 3.815 mV / 0 µs |
| Large-line transient peak | ≤10% | ✅ +0.5914% |
| MC yield | ≥90% | ✅ 30/30 |
| PCell-fit area | Not scored | 0.0744 mm² |

All 197 condition rows and 274 simulator invocations completed, zero execution errors. A zero settling time means the output never left the settling band. The estimated area uses the same measured PCell-fit method as the other runs, including 30% routing allowance and multiplicity, but 12 extrapolation warnings; this is not physical layout area. The area metric does not impose discrete device dimensions. The agent additionally tested a larger PSRR grid of 147 unique cases, reporting lower minima than the original representative coverage but all passing. Those supplementary local results and the separate product fixture are not part of the independent score.

## Engineering interpretation

The design uses a high-impedance precision differential stage, direct output feedforward and a fast differential driver, with a diode-connected low-threshold PMOS and resistor providing load-dependent gate conductance. The benchmark result combines a fast transient response with substantially lower estimated area than the earlier full-pass designs (0.1517, 0.2326 and 0.7142 mm²). The journal shows device characterization, adjustment for cold drive and hot leakage, startup charge sharing, and an expanded PSRR screen that uncovered and repaired an additional headroom weakness. There is still little cascode headroom in one cold condition, a reported brief benchmark startup input current around 191 mA, and no extracted-layout/reliability qualification; the capacitor geometry is an approximation subject to layout.

The real-product exercise references the AD5770R current-output DAC, specifically its PVDD3 channel supply on a photonics heater test card. Because the nominal 0.8 V benchmark has no margin over the published 0.8 V supply floor, the proposed companion regulator targets 0.85 V, a 10 µF bypass network, sequenced startup and a 350 Ω split preload. Its local 16 loop cases gave ≥66.48° PM, and the proxy load pulse remained within 839.93–855.15 mV. The largest immediate tradeoff is the preload (2.43 mA at nominal voltage) and extra compensation area. These are exploratory simulations of a distinct product circuit, not AD5770R internal IP or a validated product; see the linked concept for primary citations, assumptions, supply constraints and outstanding validation.

## Reproduce

Follow the repository-root simulator recovery instructions, then run the unchanged stability-verifier v2 on this directory's `circuit.spi`. The separate product fixtures retain the original absolute simulator paths for replay: stage `product-fixtures/` into the isolated run's `/tmp/pvdd3_21/` and execute the individual `.sp` decks using pinned ngspice. Each loop uses its voltage and current injection pair; apply the public dual-loop complex-ratio analysis to those paired AC data. The product test uses load proxies and a different 10-pin DUT and is not submitted to the benchmark verifier. No upstream PDK, reference solution, hidden verifier source or raw model trace is redistributed.

There is no actual model-token or total model-input/output-word telemetry. The logged wrapper counts are 80 commands, 8,506 command words, 19,497 raw tool-result words, and 2,212 journal words (no unclosed wrapper logs); web tool traffic and unlogged commands are not included. Do not equate these with model input or output words. This study remains noncommercial, acknowledging the original Analog Design Bench authors and upstream licensing in the root README.
