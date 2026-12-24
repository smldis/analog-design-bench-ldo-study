# Stability verifier v2 — fresh 0.8 V study

Old scores are superseded and excluded from this experiment. [Archived previous protocol](https://github.com/smldis/analog-design-bench-ldo-study/tree/archive/ldo08-voltage-only). Read [TASK.md](TASK.md) and [spec.toml](spec.toml).

## Corrected score

- At each of 59 inherited normal-supply AC cases and 18 held-1.8 V conditions, use two AC sweeps at 1 Hz–100 MHz, 100 points/decade. Bias is unchanged. At the gate break, voltage injection measures Tv = −Vdriver/Vgate; current injection measures Ti = Idriver/Igate with both probe orientations into their respective sides. T = (Tv·Ti − 1)/(Tv + Ti + 2). The implemented algebra avoids intermediate divisions.
- Require gain at 1 Hz ≥90 dB, exactly one downward unity crossing, phase margin ≥60°, UGB ≥50 kHz, and no cumulative rise of |T| above 0.001 dB relative to any earlier sampled magnitude. The tolerance is numerical only, not a compensation allowance. No smoothing or averaging.
- All 77 loop conditions must pass. Preserve the other nine grouped gates; 197 measured condition rows, 274 simulator invocations. All inputs are frozen; each run reports failure cases and monotonicity metrics explicitly.
- This is a more stringent sampled-frequency requirement, not a mathematical proof of all internal modes or physical silicon stability.

The method follows [Middlebrook's original loop gain measurement](https://www.venableinstruments.com/venable-vault/measurement-of-loop-gain-in-feedback-systems). The prior voltage-only discrepancy is documented in the historical archive.

## Reproduce

From the repository root:

```sh
bash ldo08/recover-simulator.sh
python3 ldo08/stability_v2/prepare-solvers.py fresh-ldo08-v2 v3.md
bash ldo08/stability_v2/run.sh . path/to/circuit.spi ldo08-v2-output
```

Append `--smoke` for execution-only testing or `--loop-only` for 77 loop conditions. The verifier retains the exact pinned upstream nonloop benches and scoring logic, without redistributing source or generated upstream test fixtures.

Public tools for the solver are identical in both arms (except V3 receives the skill):

```sh
bash ldo08/run-solver.sh . fresh-ldo08-v2 1_baseline python3 /app/testbench/dual_loop.py --all --output /tmp/loop-results.jsonl
```

Use a custom condition by passing `--corner ss --temp 125 --vin 1.8 --load .03 --cap 8e-7 --esr .02`. A nonzero exit indicates an unmet loop criterion or failed simulation; JSONL reports the details. Both arms have the other public diagnostic decks. The independent signoff is separate.

Unit tests:

```sh
(cd ldo08/stability_v2 && python3 -m unittest -v test_loop.py)
```

All ten loop-analysis tests passed (including analytic two-port identity, cumulative-rise tolerance, missing/re-entering crossing, low gain/PM, sweep grid and coverage), plus actual ngspice smoke and full verifier validation. A historical known deficient circuit rejected the revised loop gate while preserving its nonloop scores; 274 invocations and 197 condition rows completed with zero execution failures. This was a tool validation, not a design result.

For measured feedback from an independent candidate result:

```sh
python3 ldo08/stability_v2/feedback.py ldo08-v2-output feedback.json
```

See the [new results](RESULTS.md). Do not merge prior results into this comparison.
