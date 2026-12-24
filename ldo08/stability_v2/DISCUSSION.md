# Engineering discussion: stability verifier v2

The fresh blind comparison is 16/20 gates across the two baseline designs versus 6/20 across the two V3 designs. Only repeat 2 baseline achieves 10/10. This small, nonrandom replication is descriptive; it does not establish a general skill effect or token efficiency.

## What appears to have mattered

- **Repeat 2 baseline:** the winning sequence was physical and incremental. The supply-referenced PMOS common-source driver improved line feedthrough; the physical MIM capacitor across the feedback divider eliminated the startup lag; longer LVT pass devices fixed hot off leakage while increased width retained dropout. A frequency-dependent damping branch across the adaptive Miller resistance then eliminated the gain rise. A separate high-supply-enabled compensation branch improved phase margin at held VIN=1.8 V. Its final independent loop gate passes all 77 cases, gain ≥90.69 dB, PM ≥61.28°, UGB ≥60.91 kHz and max rise exactly 0.0000 dB. The circuit uses estimated 0.1517 mm², and load excursion **13.3279 mV** is close to the 13.3333 mV limit, so this is not generous design margin. No layout or silicon signoff claimed.
- **Repeat 1 baseline:** achieved monotonic magnitude in all 77 cases, but failed phase margin at 1.8 V/FS cold, two light-load bandwidth tests, dropout, startup and load recovery. Its main challenge after steady-state loop shaping was dynamics.
- **Repeat 1 V3:** an isolated bias-replica repair recovered all 135 DC conditions and gain ≥90 dB. The largest remaining stability issue was nonmonotonic response, in particular none of the 18 held-high loop cases passed jointly, and six lacked a unique crossing. More targeted compensation and transient closure are needed.
- **Repeat 2 V3:** intermittent false/nonphysical operating points became the dominating risk. The initial supply and startup monitor, mixed pass devices and additional compensation paths improved targeted tests, but the final candidate returned nonphysical DC/transient/AC values and one failed condition. The 2/10 is the unchanged independent score, not a judgment that those anomalous voltages represent actual behavior. Stable bias and convergence deserve priority before aggressive compensation optimization.

The corrected stability constraint materially changes what constitutes success. All required loop measurements use dual injection, evaluate complete magnitude monotonicity and a unique downward crossing, and include the held supply endpoint. The 10/10 design is the first passing circuit of this protocol, not an earlier result.

## Cost observations

The sole blind pass uses neither the smallest nor largest estimated area. No area gate was imposed. Baseline #2's projected 0.1517 mm² includes PCell-fit extrapolations. V3 #2 at ~0.991 mm² incurs a much larger estimated footprint but offers no signoff advantage. These are geometry estimates only.

Recorded command/tool-result/journal word counts in [results](RESULTS.md) are incomplete proxies rather than actual model input/output accounting. Some command logs were interrupted by cloud reattachment; no exact model token usage is available. The comparison does not imply a token-efficiency result.

See the individual chronological journals and exact verifier output for each candidate.

## Post-signoff review: compensation-island common-mode bias

The winning baseline's C1 and C2 block DC between the first-stage/driver nodes and the internal c1/c2 compensation island. RM connects c1/c2 and BR1/BR2 have their PMOS gate, source and bulk tied to VIN, so the island is only weakly biased through nominally off devices; this is not a robust intentional bias conductance. In the exact frozen circuit's simulator DC solution c1, c2, c4 and cx settle close to VIN over TT/27 °C/1.2 V/10 mA, FS/−40 °C/1.32 V/30 mA, SS/125 °C/1.08 V/30 mA and SF/125 °C/1.8 V/1 mA, including GMIN varied from 10⁻¹⁵ to 10⁻⁹ S.

Supplemental diagnostic: inject a small DC sink from the local c1 node to VSS (testbench perturbation, not part of the DUT or original specification), hold original VREF/bias/load and measure the DC nodes. At TT and cold FS, the results are:

| Diagnostic sink current | TT c1 (V) | FS cold c1 (V) |
|---|---:|---:|
| 0 | 1.2000 | 1.3200 |
| 1 pA | 1.0846 | 1.2049 |
| 10 pA | −0.2726 | −0.1376 |
| 100 pA | −1.4507 | −1.3444 |
| 1 nA | −2.3011 | −2.2076 |

VOUT remains approximately 0.79993 V in TT and 0.80058 V in FS, so ordinary DC output regulation does not detect the island-bias weakness. Negative internal values are diagnostic model outcomes and may leave the valid model domain, not claimed achievable silicon voltages. The sensitivity is sufficient to warrant a deliberately defined weak DC bias path and a full regression on any repaired revision. The original 10/10 score and exact frozen netlist are preserved; the added leakage sensitivity diagnostic is not in the existing scoring protocol.
