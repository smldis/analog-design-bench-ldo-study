# Feedback-assisted continuation — stability verifier v2

The [four fresh blind scores](RESULTS.md) remain immutable. Per the user's requested continuation, only failing agents receive their own independent measured failure cases; the same agent continues from its frozen candidate, with identical constraints and no other-arm information.

| Arm | Blind score | Feedback status |
|---|---:|---|
| 1 baseline | 6/10 | Round 1 running |
| 1 V3 | 4/10 | Round 1 running |
| 2 baseline | 10/10 | Complete, no changes |
| 2 V3 | 2/10 | Round 1 queued |

Subsequent frozen revisions will be retained separately and scored with the same automatic dual-injection verifier. A diagnosis or local partial pass is not signoff.
