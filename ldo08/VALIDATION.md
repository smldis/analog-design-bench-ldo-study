# Validation against an earlier circuit

The archived [repeat 2 baseline](../results/3_baseline/circuit.spi) (original 1.2 V task, 9/9) was replayed unchanged under the new 0.8 V requirements. This is a verifier check, not an independent new design run.

- 161 inherited tests and 18 large-signal line-transient tests completed with zero simulator errors.
- New score: **2/10**; the complete-signoff and Monte Carlo gates passed.
- A separate nominal TT loop probe at 1.20 V and 10 mA measured 47.594 dB at 1 Hz (spec ≥100 dB).
- The largest output during the new large-signal line transient was 1.0761825 V, equivalent to +34.52% of the 0.8 V target (spec ≤+10%); 11/18 line-transient conditions passed.
- The eight original results are unaffected. This previously optimized circuit was not retuned for the new specification.

The initial replay used the equivalent 0.88 V peak ceiling before the report terminology was changed to percentage overshoot. Unit tests cover exact threshold pass/fail, missing waveform coverage, initial regulation, sustained output recovery and job count.
