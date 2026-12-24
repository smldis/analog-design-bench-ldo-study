# Independent 0.8 V LDO challenge

This variant preserves the original 1.2 V study and its results. It adapts the pinned original task without redistributing the verifier or hidden decks. [Task specification](TASK.md) and [machine-readable electrical limits](spec.toml). See [four blind design results](RESULTS.md), [discussion](DISCUSSION.md), and [feedback-assisted refinements](REFINEMENTS.md).

## Changes

- Scale output and normal supply grid by 2/3 (0.8 V target; 1.08/1.20/1.32 V).
- Scale the reference, absolute output-error and transient limits, dropout headroom, noise limit, and Monte Carlo voltage window by 2/3. Keep the feedback ratio, load/current, capacitance, ESR, time, phase-margin, bandwidth and PSRR specifications.
- Change startup resistor to 80 Ω, maintaining 10 mA at nominal output.
- Raise minimum loop gain at 1 Hz from 40 to 100 dB.
- Permit only standard/LVT/HVT 1.8 V MOS wrappers and the physical continuous-library resistors and MIM passives. Original ideal-component restriction remains.
- Add a sustained large-signal line transient to 1.8 V, with +10% peak overshoot limit relative to the 0.8 V target (0.88 V ceiling), normal pre- and post-surge regulation and 18 stress conditions.
- Preserve the original nine grouped gates and add one large-signal line-transient gate. The completeness gate also requires zero simulation errors in the new line-transient conditions. No area or additional W/L-discretization gate.

## Run

From a repository with the original pinned benchmark and OCI rootfs prepared (see the main README), using the rootless simulator:

```sh
bash ldo08/run.sh . path/to/circuit.spi ldo08-output --smoke
bash ldo08/run.sh . path/to/circuit.spi ldo08-output-full
```

In this repository, `--smoke` tests bench execution, not a full score. The full path produces original-category measurements, the 18 large-signal line-transient measurements and a ten-gate report under the specified output directory. It does not alter the candidate or original benchmark. A nonzero exit (1) can mean a valid circuit failed an electrical gate; 2 indicates illegal netlist or smoke execution failure. The upstream verifier and deck hashes are checked before adapting them. Generated upstream-derived benches are local runtime artifacts, not distributed here.

Credits and noncommercial usage: see the main [README](../README.md); underlying benchmark materials are retrieved from the upstream project.
