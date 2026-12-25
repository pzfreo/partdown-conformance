# Expansion audit through round 52

[All 156 triples](expansions52.csv) · [Selections](selection.csv) · [Current gaps](open.csv)

There were 468 pilot slots in the 52 rounds, with 363 strict passes.
110 triples passed 3/3, nine passed 2/3, fifteen passed 1/3 and 22
had no passes. A retried ID can occupy more than one slot.

Of the 110 successful triples, 91 had a same-round expansion with at
least one more case. Across those expansions, 502 of 522 attempts
passed. The audit verifies exact membership against the frozen plans,
including the explicit [subgroups](subgroups.csv), and checks the
1e-7 tier. It does not count the [one pooled circular loft](extend19circles/outcomes.csv)
or [250 contact follow-ups](extend5/outcomes.csv) as same-round additions.
The latter expansion was selected from contacts and also covered
the remaining joined edges and affine transforms from round 5.

For each of the 19 successful groups with no direct additions, compare
the generator names in the pilot IDs with the outstanding IDs. The
following table includes **all** 14 generators shared by any successful
triple and an unresolved modelling case at the end of round 52.
Names alone do not establish that two cases use the same construction.

| Shared generator or generators | Open IDs | Scope check |
|---|---:|---|
| stretches, transform-limits | 33 | All attempted. The outstanding stock is curved and the affine box reduction does not apply. |
| spheroids | 19 | The round 20 reduction needs equal radii. The unequal half-ellipse is blocked by PartUp #14. |
| lofts | 19 | Each has a moving off-centre arc. Neither equal sections nor the round 30 polygon construction suffices. |
| tangent-to-axis | 11 | Nine conic or spline profiles and [two partial horn retries](../../../diagnostics/horn-placements/README.md). |
| blend-post-foot-on-a-ball-by-kind, fillet-square-hole-rim-in-a-ball | 7 | Four G2 joins and three conic blends remain beyond the circular wall offsets of round 32. |
| sweeps | 6 | Round 47 reached reverse subtraction at adjacent bends. The single-bend proof does not cover that cut. |
| spline-prisms-low-degree | 3 | The six degree-one reductions passed. The remaining splines require curved spans. |
| delete-closing | 3 | The deletion batch attempted all three. Continuing the noncircular conic needs more evidence. |
| shell-round-an-inside-corner, fillet-rim-takes-the-whole-end, fillet-onto-an-earlier-round-turned, fillet-corner-radius-equals-round | 11 | All attempted. These passed only with a diagnostic reader and remain uncredited. |

The 112 overlaps accounted for 80 evidence gaps, 19 compiler blockers,
11 reader investigations and the two horn retries. No unattempted ID
in this intersection was established to fit the original reduction.
The 46 incomplete triples supply individual successes but no blanket
authorization to extrapolate a construction.

A second check across generator names examined the 128 translation
gaps. Apart from the horns, 126 feature inputs comprised 10 unequal
elliptical drum chamfers and 116 other treatments. Filtering for one
constant fillet or equal chamfer with one witness on two primitive
faces in a union or difference identified 29 candidates. One box and
cylinder already met the round 50 fillet checks. Three pipe tees used
the same intersection with the round 52 chamfer syntax. The other 25
required additional surface equations. Cases with several witnesses,
nested tools or two setbacks were kept outside this proof.
See [round 53](README.md#partdown-2-round-53).

Regenerate the historical pilot ledger from the repository root without
running a compiler or judge.

```bash
python3 -B observed/families/expansion_audit.py --through 52 > /tmp/expansions52.csv
diff -u observed/families/coverage/expansions52.csv /tmp/expansions52.csv
```
