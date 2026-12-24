# Partdown conformance handover

## Original Springcraft coverage

Count original seed-1 IDs separately. The frozen 5452 programs map to 2067 of 5217 IDs. Shared overlaps expanded. The new target is all 3150 missing IDs including queries, rejection and STEP. Preserve the original judge as the authority for case outcomes.

The new supplement maps 3150 previously empty IDs to 5482 additional programs. The join audit against the original expanded archive finds exactly 5217 distinct IDs. Of the 3150, 2475 request modelling operations, 299 supply query operands and query metadata, 190 require rejection, 185 read or sew STEP, and one checks validation. The 33 NIST dependencies are external. Only 408 of these 3150 use exclusively the basic translator, including 292 query inputs. That is a syntax inventory, not public confirmation. Do not add these counts to the evidence scores.

The upstream judge baseline with point edges on the previous native compiler passed 955 of 2781 additional positive requests. It left 1786 unsupported, 24 refused and 16 failed. Rejection and STEP were outside this baseline. For the new experiment see the sibling supplement/README.md and its optional judge command. Check every cohort's outcome separately. File generation, STEP export, judge passes and independent semantic confirmation are four different claims.

UpPart candidate 0fb61a7 passed 92 default and 88 no-default Rust tests and strict Clippy. All 5482 supplement files parsed. The archive plus 33 locally restored NIST inputs reproduced the generation directory byte for byte. The first completed cohorts under the original judge passed 190/190 rejection, 297/299 query inputs, 20/20 STEP exchanges and 1/1 validation. The two outstanding query failures are ambiguous point classifications in clear-inside-the-box, both on intersections with a 0.0001 mm radial wall. Preserve those failures. See supplement/reports/outcomes.csv in partdown-conformance for the latest individual results and unscored IDs. The live adapter is enabled by the supplement feature. Its verdicts must stay separate from archive build checks and frozen evidence.

Engineering decisions include checking edge witnesses against trimmed physical edges, retaining signed sphere radii and real hole loops, periodic controls for single B-spline loops, separate full affine and rigid operations and restricted sibling STEP paths. Imported STEP and new editing syntax are experimental. Known limits include empty intersections, some blends at their limits, complex spline operations and STEP readback. Run the four original controls in UpPart tests/extensions.rs and the complete Rust checks before publishing changes. Keep the frozen manifests, expected answers, original judge and tolerances unchanged.

## Native Rust milestone

[UpPart 3077983](https://github.com/pzfreo/uppart/tree/30779832030d96fea4fd64e0f66ef90f30994506) passes **5452/5452 expanded and 387/387 shared** with the locked verifier, without Open Cascade. Expanded comprises 5387 observed and 65 inferred programs. All 59 required rejections are included. Shared overlaps expanded. Follow [evidence/README.md](evidence/README.md) for exact reproduction and [the compiler handover](https://github.com/pzfreo/uppart/blob/30779832030d96fea4fd64e0f66ef90f30994506/HANDOVER.md) for the geometry decisions. No reference data, input, scorer, tolerance or evidence classification changed.

All ten failures in ef8fd53 reproduced, then passed after native partition of periodic trims. See evidence/scores/native-changes.csv. Separate solids must stay separate. Regression tests cover a clipped ring with a disconnected pad, a pole-bearing spindle and a short tip. The 15 evidence tests check archived inputs and recorded results. The legacy split-scores files remain a historical comparison. Use evidence/scores for native work.

Next seek independent evidence for 59 rejection contracts, three placed partial turns and three perforated shells. Keep results/ as the historical original-input comparison. Rebuild every program with the native release CLI when refreshing evidence/scores and SHA256SUMS. Preserve clean-room independence. Update both handovers at significant milestones.

## Previous runs at ef8fd53

Start with [evidence/README.md](evidence/README.md) and [UpPart HANDOVER.md](https://github.com/pzfreo/uppart/blob/5d1954ba0df687472c06ff786da4a128cea2c6ec/HANDOVER.md). Use UpPart 5d1954b and the locked partdown-measure from the benchmark checkout. Preserve clean-room independence, all reference answers and all tolerances. No other compiler or reference geometry supplies language evidence.

Relative to conformance 8f5177d the tangent cylinder now passes natively. The native run passed **5442/5452**. Six random-chain programs still disagree on containment and four lemons-and-apples programs lack mass. See evidence/scores/all-programs.csv. The split-face run passed **5452/5452** with the same program archive, manifests, scorer and verifier. Both passed the overlapping shared suite **387/387**. The complete native and split-face runs were independent local builds of every input. CI checks regeneration, recorded entries and checksums separately.

The optional Python exporter uses cadquery-ocp 7.8.1.1.post1. It splits closed faces on trimmed periodic geometry. It retains the native file with a warning on invalid topology or a different solid count. Two tiny caps needed that guard. Face names and rounding can change. The consistency check in evidence/scores/step-occt.csv covers the previous eleven failures. Open Cascade also writes the optional profile, so use the locked reader for scoring.
