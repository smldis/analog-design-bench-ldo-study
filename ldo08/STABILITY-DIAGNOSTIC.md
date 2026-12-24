# Supplemental loop-stability diagnostic: voltage-only versus dual injection

The ring visible in the [first verified baseline](refinements/1_baseline/round1/) large-signal line response prompted an independent check of the return-ratio measurement. The frozen circuit SHA256 is `93003bd0e4077c0df5b2d3309836cacac86980b42558a9e7e19b779174a4b345`. The original ten-gate result is preserved; no scorer or electrical specification was altered.

## Conditions and findings

SS, 125 °C, 30 mA, COUT = 0.8 µF, ESR = 20 mΩ. The large-signal VIN step from 1.08 V to 1.8 V shows damped ringing at approximately 2.23 MHz. The load-injection closed-loop output impedance at VIN = 1.8 V peaks at 0.677 Ω near 2.19 MHz.

| VIN | Voltage-only first downward crossing | PM (voltage-only) | Dual-injection crossing | PM (dual injection) | Minimum magnitude of 1+T (dual) |
|---|---:|---:|---:|---:|---:|
| 1.08 V | 796.52 kHz | 87.51° | 1.106 MHz | 29.45° | 0.391 |
| 1.20 V | 1.059 MHz | 86.11° | 1.551 MHz | 26.16° | 0.331 |
| 1.32 V | 1.210 MHz | 84.97° | 1.872 MHz | 23.68° | 0.283 |
| 1.80 V | 1.319 MHz | 76.71° | 2.101 MHz | 11.17° | 0.137 |

Voltage-only injection also reports an upward unity crossing at 1.51, 1.99, 2.30 and 2.30 MHz respectively, and its magnitude rises at high frequency. Dual injection removes that behavior and exhibits a small phase margin consistent with the impedance peak and damped transient. These results do not prove an unstable closed loop; they expose an underdamped mode and a measurement-method limitation. The high VIN endpoint is supplemental, not in the original normal-supply AC matrix.

## Reproduction

Use the exact frozen circuit and the existing loop-bench operating conditions above. In a separate diagnostic directory, use the same physical SPICE models and replace the independent source with either of these circuits. All other AC stimuli are zero. Sweep 1 Hz to 100 MHz at 100 points/decade.

Voltage injection (reference convention for negative feedback):
```spice
VLOOP gate_drive gate DC 0 AC 1
.save v(gate_drive) v(gate)
.ac dec 100 1 100Meg
```
Calculate Tv = -V(gate_drive)/V(gate).

Current injection, with both current-sense voltages oriented into their respective sides:
```spice
VLEFT inj gate_drive DC 0
VRIGHT inj gate DC 0
IINJ 0 inj DC 0 AC 1
.save i(vleft) i(vright)
.ac dec 100 1 100Meg
```
Calculate Ti = I(VLEFT)/I(VRIGHT), then T = (Tv·Ti − 1)/(Tv + Ti + 2), using complex values at identical frequencies. Interpolate the downward unity crossing in log-frequency and log-magnitude with the unwrapped phase. For output impedance, restore zero-volt gate connection and excite the 30 mA load current source with AC 1 A; the magnitude of VOUT is then the output impedance in Ω.

Reference: [R. D. Middlebrook, Measurement of loop gain in feedback systems, 1975](https://www.venableinstruments.com/venable-vault/measurement-of-loop-gain-in-feedback-systems). A generalized dual-injection probe is appropriate when source/load impedance cannot be assumed sufficiently separated at the loop break.

## Interpretation for the study

The current voltage-only first-crossing gate is optimistic in this measured example, even within the ordinary VIN range. A robust revised stability assessment should evaluate a validated dual-injection return ratio with appropriate crossing/Nyquist checks and a held 1.8 V operating point, plus transient and output-impedance diagnostics. It should be a separately versioned scoring protocol; keep historical results identifiable.
