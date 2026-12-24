# Partdown conformance handover

## Native Rust milestone

[UpPart 3077983](https://github.com/pzfreo/uppart/tree/30779832030d96fea4fd64e0f66ef90f30994506) passes **5452/5452 expanded and 387/387 shared** with the locked verifier, without Open Cascade. Expanded comprises 5387 observed and 65 inferred programs. All 59 required rejections are included. Shared overlaps expanded. Follow [evidence/README.md](evidence/README.md) for exact reproduction and [the compiler handover](https://github.com/pzfreo/uppart/blob/30779832030d96fea4fd64e0f66ef90f30994506/HANDOVER.md) for the geometry decisions. No reference data, input, scorer, tolerance or evidence classification changed.

All ten failures in ef8fd53 reproduced, then passed after native partition of periodic trims. See evidence/scores/native-changes.csv. Separate solids must stay separate. Regression tests cover a clipped ring with a disconnected pad, a pole-bearing spindle and a short tip. The 15 evidence tests check archived inputs and recorded results. The legacy split-scores files remain a historical comparison. Use evidence/scores for native work.

Next seek independent evidence for 59 rejection contracts, three placed partial turns and three perforated shells. Keep results/ as the historical original-input comparison. Rebuild every program with the native release CLI when refreshing evidence/scores and SHA256SUMS. Preserve clean-room independence. Update both handovers at significant milestones.

## Previous runs at ef8fd53

Start with [evidence/README.md](evidence/README.md) and [UpPart HANDOVER.md](https://github.com/pzfreo/uppart/blob/5d1954ba0df687472c06ff786da4a128cea2c6ec/HANDOVER.md). Use UpPart 5d1954b and the locked partdown-measure from the benchmark checkout. Preserve clean-room independence, all reference answers and all tolerances. No other compiler or reference geometry supplies language evidence.

Relative to conformance 8f5177d the tangent cylinder now passes natively. The native run passed **5442/5452**. Six random-chain programs still disagree on containment and four lemons-and-apples programs lack mass. See evidence/scores/all-programs.csv. The split-face run passed **5452/5452** with the same program archive, manifests, scorer and verifier. Both passed the overlapping shared suite **387/387**. The complete native and split-face runs were independent local builds of every input. CI checks regeneration, recorded entries and checksums separately.

The optional Python exporter uses cadquery-ocp 7.8.1.1.post1. It splits closed faces on trimmed periodic geometry. It retains the native file with a warning on invalid topology or a different solid count. Two tiny caps needed that guard. Face names and rounding can change. The consistency check in evidence/scores/step-occt.csv covers the previous eleven failures. Open Cascade also writes the optional profile, so use the locked reader for scoring.
