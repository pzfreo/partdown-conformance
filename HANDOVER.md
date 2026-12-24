# Partdown conformance handover

## Current runs

Start with [evidence/README.md](evidence/README.md) and [UpPart HANDOVER.md](https://github.com/pzfreo/uppart/blob/5d1954ba0df687472c06ff786da4a128cea2c6ec/HANDOVER.md). Use UpPart 5d1954b and the locked partdown-measure from the benchmark checkout. Preserve clean-room independence, all reference answers and all tolerances. No other compiler or reference geometry supplies language evidence.

Relative to conformance 8f5177d the tangent cylinder now passes natively. The native run passed **5442/5452**. Six random-chain programs still disagree on containment and four lemons-and-apples programs lack mass. See evidence/scores/all-programs.csv. The split-face run passed **5452/5452** with the same program archive, manifests, scorer and verifier. Both passed the overlapping shared suite **387/387**. The complete native and split-face runs were independent local builds of every input. CI checks regeneration, recorded entries and checksums separately.

The optional Python exporter uses cadquery-ocp 7.8.1.1.post1. It splits closed faces on trimmed periodic geometry. It retains the native file with a warning on invalid topology or a different solid count. Two tiny caps needed that guard. Face names and rounding can change. The consistency check in evidence/scores/step-occt.csv covers the previous eleven failures. Open Cascade also writes the optional profile, so use the locked reader for scoring.

## Next work

1. Develop a native partition of periodic trims using original clipped rings and spindles. Check tiny caps, untouched surfaces, assembly metadata and PMI. Rerun both complete tracks before claiming native parity.
2. Keep the 65 inferred cases visible. The 59 rejection policies, three placed partial turns and three perforated shells need public evidence even though they pass. Consult UpPart docs/remaining-evidence.md before another search.
3. Keep results/ as the historical original-input comparison. Refresh evidence/scores and evidence/split-scores independently using evidence/tools/score.py. After extraction, run the 15 evidence tests and verify evidence/SHA256SUMS. Update this file and the compiler handover at each significant milestone.
