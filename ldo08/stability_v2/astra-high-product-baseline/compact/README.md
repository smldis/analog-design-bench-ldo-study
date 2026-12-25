# Astra High compact 0.8 V LDO (U0)

**10/10 independent gates passed** · **0.01946 mm²** estimated footprint · **73.8% smaller** than the [original Astra High baseline](../README.md).

This is the sizing-optimized continuation of the single Astra 6.3 High product-oriented baseline, not an additional blind matched-pair run. The topology, all 25 device connections, the 12-bank PMOS pass stage and the output driver are unchanged. The precision stage and compensation capacitors were resized. The [original schematic](../schematic/README.md) is valid for connectivity only; use the [compact netlist](circuit.spi) for all device dimensions. The separate 0.85 V AD5770R concept has not been requalified with U0 dimensions.

[Exact netlist](circuit.spi) · [Independent verifier data](verifier/) · [Area estimate](pcell-fit-area.json) · [Engineering discussion](DISCUSSION.md) · [Specification and conditions](../../TASK.md)

SHA-256: `a0f3551bb6952824cce905f0a366fcff80a5278d0097a4e624059beb794b2ecc`.

## Independent electrical results

Same pinned ngspice 46/SKY130 simulator and unchanged stability-v2 verifier. All 197 condition rows and 274 simulator invocations completed, zero execution errors. ✅ indicates in spec.

| Metric | Spec | Original | Compact U0 |
|---|---|---:|---:|
| Grouped gates | 10/10 | ✅ 10/10 | ✅ 10/10 |
| Complete / monotonic / single crossover loops | 77/77 each | ✅ 77/77 | ✅ 77/77 |
| Maximum cumulative magnitude rise | ≤0.001 dB | ✅ 0.0000 | ✅ 0.0000 |
| Minimum 1 Hz loop gain | ≥90 dB | ✅ 95.873 dB | ✅ 96.322 dB |
| Normal / held-1.8 V minimum PM | ≥60° | ✅ 66.917° / 68.139° | ✅ 69.584° / 70.214° |
| Minimum UGB | ≥50 kHz | ✅ 69.037 kHz | ✅ 61.403 kHz |
| DC error | ≤13.333 mV | ✅ 3.809 mV | ✅ 7.599 mV |
| Iq | 0–200 µA | ✅ 91.951–187.113 µA | ✅ 91.300–186.248 µA |
| Dropout at 30 mA | ≤166.667 mV | ✅ 152.591 mV | ✅ 152.591 mV |
| PSRR 100 Hz / 1 kHz / 100 kHz / 1 MHz | ≥40 / 40 / 20 / 10 dB | ✅ 55.045 / 51.404 / 29.736 / 31.948 | ✅ 55.919 / 49.935 / 27.842 / 35.567 |
| Noise rms | ≤100 µV | ✅ 28.188 µV | ✅ 67.016 µV |
| Startup t90 / settling after ramp | ≤30 / 10 µs | ✅ 22.075 / 5.275 µs | ✅ 22.475 / 5.925 µs |
| Startup overshoot | ≤33.333 mV | ✅ 15.042 mV | ✅ 15.456 mV |
| Load excursion / settling | ≤13.333 mV / 5 µs | ✅ 9.830 / 0 µs | ✅ 10.989 mV / 3.175 µs |
| Normal line excursion / settling | ≤13.333 mV / 5 µs | ✅ 3.815 mV / 0 µs | ✅ 5.176 mV / 0 µs |
| Large-line peak overshoot | ≤10% | ✅ +0.5914% | ✅ +1.0632% |
| MC yield | ≥90% | ✅ 30/30 | ✅ 30/30 |
| PCell-fit area | Not scored | 0.07438 mm² | **0.01946 mm²** |

The 0 µs settling values mean that the waveform never left the ±10 mV settling band. The original measurements are from the [original verification](../verifier/).

## Transient responses

Independent replays of the exact compact netlist over 36 conditions. All common metrics matched the independent verifier exactly. Blue = nominal, orange = worst criterion, grey = other cases. Green denotes the ±10 mV settling band where applicable.

### Load step: 1 → 25 → 1 mA, 200 ns edges
![Compact LDO load step](transients/load-step.png)

### Line step: 1.32 → 1.08 → 1.32 V, 200 ns edges
![Compact LDO normal line step](transients/line-step.png)

### Large-signal line step to 1.8 V, 200 ns edge
![Compact LDO line step to 1.8 V](transients/line-step-1p8V.png)

[Replay condition metrics](transients/metrics.json).

## Area distribution

![Compact LDO component-area treemap](compact-LDO-component-area-map.png)

| Estimated contribution | Original µm² | Compact µm² |
|---|---:|---:|
| Xpass (12 banks) | 8,715 | 8,715 |
| All five MIM capacitors | 46,686 | 4,815 |
| Other 19 devices | 1,816 | 1,442 |
| Routing allowance (30% of device area) | 17,165 | 4,491 |
| Total | 74,382 | 19,463 |

Measured Magic PCell-fit estimates with geometric extrapolation; this is pre-layout footprint, not an extracted physical area. No discrete W/L snapping or area gate was added. See [per-device estimates](pcell-fit-area.json) and the [pinned PCell fit source](https://github.com/chennakeshavadasa/SCH_AREA_ESTIMATOR/tree/a2e3a042dccc55041b1346c87e394354a4585343/sky130).

## Reproduce

From the repository root on Linux, recover the pinned simulator, then verify the exact compact netlist in a new output directory:

```sh
bash ldo08/recover-simulator.sh
D=ldo08/stability_v2/astra-high-product-baseline/compact
bash ldo08/stability_v2/run.sh . "$D/circuit.spi" compact-verification
```

To regenerate waveform figures without modifying the committed result, run the replay and plot scripts in a fresh directory (host plotting requires NumPy and Matplotlib):

```sh
R=$(pwd)
O=$(mktemp -d)
cp "$D/circuit.spi" "$D/transients/"{replay,plot}.py "$O/"
mkdir -p rootfs/{variant,upstream}
unshare -Urn bwrap --die-with-parent --unshare-pid \
  --ro-bind "$R/rootfs" / --proc /proc --dev /dev \
  --tmpfs /tmp --tmpfs /root --bind "$O" /app \
  --ro-bind "$R/ldo08" /variant \
  --ro-bind "$R/benchmark/tasks/sky130-ldo-ota5-robust-pvt-mc/tests" /upstream \
  --clearenv --setenv PATH /opt/ngspice/bin:/usr/bin:/bin \
  --setenv HOME /root --setenv OMP_NUM_THREADS 1 --chdir /app \
  /bin/bash -c 'printf "%s\n" "set num_threads=1" > /root/.spiceinit; exec /usr/bin/python3 /app/replay.py'
python "$O/plot.py"
```

Recreate the area treemap with `chart.py` and `pcell-fit-area.json` in a fresh directory; run `python chart.py`. No upstream verifier or PDK assets are redistributed. See the [root README](../../../../README.md) for attribution and noncommercial licensing.
