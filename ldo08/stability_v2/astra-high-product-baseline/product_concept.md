# A dedicated 0.85 V rail for AD5770R channel 3

**Decision.** Develop a companion PMIC channel for the PVDD3 pin of Analog Devices’ AD5770R current-output DAC, initially for a photonics heater test card. Retain the 0.8 V schematic as a separate benchmark. The DAC allows **0.8 V minimum** on that pin, so a nominal 0.8 V design has no allowance for droop, manufacturing spread or board loss. The proposed product uses 0.85 V and different compensation. It requires a negative analog rail.

## What the real hardware requires

- The [AD5770R Rev. B data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5770r.pdf), Table 1, specifies 0.8 V ≤ PVDDx ≤ AVDD − 0.4 V and 2.5 V ≤ PVDDx − AVEE ≤ 5.5 V. Channel 3 sources current into an output voltage up to PVDD3 − 0.275 V at full scale. Table 10 lists about 23 mA at scaling code 63 in the 45 mA range. The DAC operating range ends at +105 °C.
- The [EVAL-AD5770R-PMDZ hardware guide](https://wiki.analog.com/resources/eval/user-guides/circuits-from-the-lab/eval-ad5770r-pmdz) describes external PVDDx supplies and a supply header at P5. This motivates a separately supplied channel. Verify AVEE routing, channel isolation, grounding and actual capacitors before reusing a board. A custom carrier is assumed here. The concept does not assert anything about proprietary circuitry inside the DAC.
- Page 33 of the [data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ad5770r.pdf#page=33) recommends local bypassing with a 10 µF tantalum capacitor and 0.1 µF low-impedance capacitor per supply. Their ESR, placement and parasitics matter to both loop stability and DAC performance.

## Proposed power and signal chain

```text
1.2 V buck ── PMOS LDO ──┬── PVDD3 → channel 3 → 18 Ω heater → AGND
                         ├── 10 µF and 0.1 µF to analog return
                         ├── 356.25 kΩ / 600 kΩ feedback
                         └── 105 Ω / 245 Ω preload with startup tap
PMIC sequencer ── 1.8 V startup control → temporary Y-to-tap switch
```

**Design assumptions.** The 1.2 V buck is dedicated to this path and can ramp in 4 ms. The PMIC provides the 533.33 mV reference and 50 µA bias. For the DAC, choose AVDD = DVDD = 3.3 V, IOVDD = 1.8 V, AVEE = −2.0 V and PVEE0 = 0 V. Other channels have separate valid supplies. PVDD3 − AVEE is 2.85 V nominal. A board with AVEE strapped to ground cannot use this rail within the published operating conditions. The DAC reference is separate from the regulator reference.

Budget 24 mA for channel current and use 125 µA as a nominal idle-current proxy, informed by Table 1. At 24 mA and 18 Ω the load needs 432 mV and dissipates 10.37 mW. At the 800 mV rail floor there is 93 mV of compliance margin, or about 50 mV with a +10% heater resistance. Include wiring resistance in that limit. Keep the output disabled during power sequencing and read back the range and scaling configuration before enabling. The default, unscaled 45 mA range can overload this rail.

At a nominal 850 mV, the 350 Ω preload costs 2.43 mA and 2.06 mW. It is an intentional system load, separate from LDO Iq. At the 24 mA test step the total draw is about 26.55 mA before LDO bias. This leaves 3.45 mA to the 30 mA design point. At 1.32 V input, the pass path then dissipates about 12.5 mW. Reducing the DAC rail from 1.20 to 0.85 V removes about 8.4 mW from the DAC output stage at 24 mA and transfers that heat to the regulator. The linear stage and preload increase system losses. Use this approach when supply isolation and local DAC heating justify them.

## Two separate simulations

| Item | Frozen benchmark | Preliminary PVDD3 circuit |
|---|---|---|
| DUT | Eight pins in `circuit.spi` | Derived circuit with two extra tap and control pins in the product experiment only |
| Target | 0.800 V with 300 kΩ / 600 kΩ | 0.850 V with 356.25 kΩ / 600 kΩ |
| Output | 0.8–1.2 µF, 20–100 mΩ | 10 µF at assumed 80 mΩ in parallel with 0.1 µF at assumed 15 mΩ |
| Feedback dynamics | 54 pF VOUT to Y | 160 pF VOUT to Y, startup switch and split preload |
| Load | 1–30 mA, 80 Ω at startup | 0.125 ↔ 24.125 mA plus preload, 6.8 kΩ idle proxy plus preload at startup |
| Startup | 20 µs VIN ramp | 4 ms VIN ramp, switch release at 4.4 ms |
| Evidence | Public 77-case loop matrix and separate simulations below | Eight supply and temperature points, each with two loop measurements, a load pulse and startup |

An early transfer experiment with the larger bypass network gave roughly 1.017 V at startup at TT and only 47.6° idle margin at SS/125 °C. Charging the larger output capacitor delayed the output rise long enough for the integrating node Y to lose its intended startup charge. The revised circuit connects Y to 70% of VOUT through a standard 12 µm / 0.5 µm NMOS while the rail ramps. The control falls from 1.8 V to zero over 1 µs. A trial preload of 750 Ω still gave 45.9° at FS/105 °C. A 350 Ω split load and a larger feedforward capacitor improve the idle margin. This is a tradeoff against standby current and about 0.053 mm² of extra nominal MIM plate area.

### Proposed product results

The modified SKY130 design reached a **minimum 66.48° phase margin** over 16 dual-injection tests. Minimum idle bandwidth was 11.68 kHz. With 200 ns load edges, the rail stayed between **839.93 and 855.15 mV** over the eight runs. This leaves 39.9 mV above the published floor in the worst proxy test. Startup peaked at 857.64 mV, settled to ±1% by 4.458 ms in every case and drew up to 40.66 mA from VIN. A 6.4 ms startup simulation included the handoff from the sequencer. Full numerical results are in [product_sweep.csv](product_sweep.csv).

| Process, °C, VIN | Idle PM | Full PM | Load pulse range, mV | Startup peak, mV |
|---|---:|---:|---:|---:|
| TT, 27, 1.2 V | 89.5° | 127.9° | 846.07–853.19 | 849.80 |
| SS, 105, 1.08 V | 81.9° | 108.7° | 843.85–855.15 | 849.80 |
| SF, 105, 1.08 V | 81.1° | 108.5° | 844.22–855.08 | 849.93 |
| FF, -40, 1.32 V | 98.3° | 149.9° | 847.28–852.09 | 849.78 |
| FS, -40, 1.32 V | 97.9° | 149.7° | 846.99–852.18 | 849.70 |
| FS, 105, 1.32 V | 66.5° | 110.8° | 839.93–853.93 | 857.64 |
| SF, -40, 1.08 V | 97.1° | 131.0° | 847.39–853.07 | 850.32 |
| SS, -40, 1.08 V | 97.5° | 130.7° | 847.02–853.10 | 850.16 |

This product test uses load proxies, ideal control and supply sources and lumped capacitors. No DAC silicon or behavioral DAC model was used. The lower idle bandwidth and longer startup belong to the separate product design. The product test does not qualify as a benchmark pass. Require power-good and a verified supply sequence before enabling conversions. Reserve at least 50 mA transient source capacity for the proposed branch pending inrush and protection design.

## How the benchmark circuit works

A 50 µA input produces the NMOS mirror bias and a higher cascode gate voltage through approximately 6.1 kΩ of poly. Long-channel input devices compare FB with VREF. Self-biased PMOS cascodes and NMOS cascodes raise the impedance at Y. The high-impedance stage supplies DC precision. The fast path couples VOUT directly to Y, bypassing the first stage at high frequency. A rise at Y pulls X down, reducing the gate sink current. The pass gate rises toward VIN and pass current falls.

The gate pull-up combines about 21.2 kΩ to VIN with a diode-connected low-threshold PMOS. Its incremental conductance grows with pass drive. That keeps the gate pole higher at heavy load without paying the same current at light load. The 4.8 pF input-supply coupling to Y compensates line feedthrough. About 24 pF to the first tail node and 3 pF to ground shape charge sharing during startup. The 5.5 pF across the top feedback resistor reduces divider noise. Values are nominal area-based estimates. The five MIM plates total about 0.04565 mm² before layout overhead. Each of 12 pass banks has 128 fingers of 5 µm width and 0.46 µm length. Wider short-channel devices initially met cold drive needs but leaked too much at hot light load. The selected length balances both effects.

For context, [Fan et al., IEEE TCAS II, 2024](https://ieeexplore.ieee.org/document/10304368/) report adaptive impedance, feedforward and dynamic bias techniques with a 1 µF load, 1.8–3.3 V output and up to 150 mA. The design here uses passive charge coupling and an adaptive gate load at a substantially lower voltage. The [TI TPS7A10 data sheet](https://www.ti.com/lit/ds/symlink/tps7a10.pdf) gives a commercial comparison with 300 mA operation, a separate 1.7–5.5 V bias rail, typical 1.6 µA input and 6 µA bias quiescent currents and built-in soft start. The present design spends more bias current for feedback speed and uses an external current and reference. Different conditions and the absence of measured silicon preclude a record-performance claim.

## Frozen benchmark evidence

[Benchmark netlist](circuit.spi) • [77 public loop measurements](loop_results.jsonl) • [Selected traces](verification.svg)

SHA256 `3895e775c23e84014e5d2d728ef2f8afffd8ab112aafa6bbd2019f17b615c640`

The supplied legality checker accepted the pin order and physical devices with optional geometry enforcement enabled. The public loop tool ran unchanged. The other measurements used independent decks based on the public fixtures, with ngspice 46 and the pinned continuous SKY130 library. Official scoring remains separate.

| Measurement | Observed on this schematic | Requirement |
|---|---|---|
| DC and Iq, 135 points | 796.190–800.298 mV, maximum error 3.810 mV, 91.95–187.12 µA | ±13.333 mV and 0–200 µA |
| Sustained 99% at 30 mA, 15 sweeps | Worst SF/−40 °C at VIN = 946 mV, VOUT = 796.02 mV on a 2 mV grid. Headroom 149.98 mV, or 146 mV referenced to target | ≤166.67 mV |
| Loop, 77/77 | Minima 95.87 dB at 1 Hz, 66.92° PM, 69.04 kHz unity gain. One downward crossing per case, zero cumulative gain rise | ≥90 dB, ≥60°, ≥50 kHz, rise ≤0.001 dB |
| PSRR at 100 Hz / 1 kHz / 100 kHz / 1 MHz | Minima 46.50 / 46.34 / 26.46 / 31.95 dB on 147 distinct AC cases | ≥40 / 40 / 20 / 10 dB |
| Integrated noise | 28.18 µV rms at TT, 1.20 V, 27 °C, 10 mA | ≤100 µV rms over 10 Hz–1 MHz |
| Startup, nine cases | Sustained 90% by 22.075 µs, ±2% within 5.275 µs of ramp end, peak 815.04 mV | By 30 µs, within 10 µs, ≤833.33 mV |
| 1 → 25 → 1 mA, nine cases | Worst 9.820 mV from target, remained inside ±10 mV | ≤13.333 mV, settle ≤5 µs |
| 1.32 → 1.08 → 1.32 V, nine cases | Worst 3.815 mV from target, remained inside ±10 mV | Same limits |
| Step to 1.8 V, 18 cases | Highest 804.731 mV. Worst pre- and final-window errors 0.289 and 0.917 mV. Largest negative excursion 15.01 mV | ≤880 mV positive peak, both DC windows within ±13.333 mV |
| Independent mismatch check | 30/30 in range, 795.786–805.981 mV, sample σ 2.277 mV | ≥27/30 in 780–820 mV |

**Interpretation.** VIN current minus load includes bias and divider current. PSRR includes the 135 nominal-network DC points and all three loads at four additional SS output networks. Startup, load and ordinary line tests use the five representative conditions and four SS networks. The large-line limit applies to positive excursions. The negative dip deserves separate review for any load with a tight brownout limit. The benchmark startup reached about 191 mA input briefly, well above the continuous load rating. The noise analysis includes the divider and ideal bias and reference sources. Mismatch used the library’s process Monte Carlo option with local mismatch also enabled in the fixture, independent seeds 13001–13030. Those samples cannot predict production yield or confirm unpublished seeds.

**Operating point cross-check.** At TT and VIN = 1.20 V the pass transconductance rose from 16.57 mS at 1 mA to 216.19 mS at 30 mA. The estimated local gate resistance fell from 13.07 kΩ to 2.37 kΩ using the reciprocal sum of the poly conductance, replica gm and gds, and sink gds. At 10 mA the precision and fast tail currents were 0.94 and 35.81 µA. The worst cold SF 1.08 V, 1 mA PSRR case leaves only about 3 mV between the left NMOS cascode VDS and the model VDSAT estimate. Recheck that headroom after extraction and with mismatch.

![Bode and transient traces from the frozen schematic](verification.svg)

In both Bode panels, blue is FS/−40 °C at 1.32 V, 30 mA, 0.8 µF and 20 mΩ. Teal is SS/125 °C at 1.08 V, 1 mA, 1.2 µF and 20 mΩ. Orange is SF/125 °C at 1.08 V, 30 mA, 1.2 µF and 100 mΩ. Purple is SS/125 °C at 1.8 V, 30 mA, 0.8 µF and 20 mΩ.

## What still needs engineering

1. Budget reference accuracy, resistor-ratio drift, distribution loss and coupled noise against the measured product rail floor. As an initial allocation, limit reference plus divider error to 1% of 850 mV, board loss to 10 mV and unmodeled transients to 10 mV. Measure each at the DAC pins. Check compliance using the DAC monitor and a calibrated load.
2. Verify startup, brownout, shutdown and backfeed with the real PMIC, DAC rail order and timing. Implement current limiting, thermal protection and power-good. Check transient current and terminal stresses including enable sequencing and the benchmark 1.8 V step.
3. Lay out a symmetric matched input pair, common-centroid mirrors and a distributed pass gate with wide supply straps, via arrays and Kelvin sensing. Check body and well ties, gate resistance, EM/IR, substrate coupling, DRC and LVS. Extract parasitics and rerun corners and Monte Carlo with bias/reference errors and mismatch. The current diffusion estimates assume 0.29 µm shared diffusion lengths.
4. Characterize the capacitor network over bias, temperature, aging, tolerance and board inductance. Repeat stability and noise measurements with the buck spectrum present and measure DAC output noise and thermal drift. The regulator simulations alone cannot establish system noise or yield.
