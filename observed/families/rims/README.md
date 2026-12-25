# Edge selections and conic profiles

**50 previously unsupported IDs passed at 1e-7.** The pilot recorded and independently replayed 105 cases with the same outcomes and results. The 50 passes are disjoint from the 117 and 13 in earlier pilots and the 2,793 in the [published run](../../../results/standalone). The official score stays unchanged pending a combined run.

[Recorded case folders](cases) · [All pilot outcomes](outcomes.csv) · [Selection](../inventory.csv) · [Construction code](../rim_models.py)

| Family | Size | Sample passed | Further passed | Untested in this pilot |
| --- | ---: | ---: | ---: | ---: |
| Curved prism edges | 127 | 2/3 | — | 124 |
| Conic profiles | 122 | 0/3 | — | 119 |
| Partial or successive edge sets | 96 | 3/3 | 45/93 | 0 |
| STEP solid import, diagnostic only | 106 | 0/3 | — | 103 |

These are the next three largest modelling families in the frozen inventory. STEP import falls between them by size and is an excluded group in the official run. Springcraft reported unsupported on all three STEP probes before requesting a build. Their empty indexes are intentional. There were 50 passes, one failure and 51 unsupported modelling cases, plus the three unsupported diagnostics.

## What worked

- For a [slightly bent polygon edge](cases/fillet-slight-corners-of-a-top-loop-13406dfaa93de789), sweep a quarter-circle cutter past both ends of each straight side. The cylinders trim one another at the corners. All vertical edges stay sharp.
- An [L with all convex edges rounded](cases/opened-l-prisms-16fe823038e30772) can be made by joining two separately rounded rectangular bars. This also works after moving the frame. For a [selected inside corner](cases/fillet-mixed-corners-01276e3eaf1e3306), remove a notch with a circular end. Its radius grows from r to 2r at the top. Revolve the section at the corner and sweep the same section straight along the two arms.
- The 48 partial selection passes comprise 20 opened L prisms, 20 mixed corners, four simultaneous inner rounds and four top loops. The 48 unsupported cases include successive edits and edges ending at concave corners. Keep the first holdout results fixed.
- For a [bevel on a rounded polygon](cases/chamfer-top-loop-rounded-00695b6a57285a64), use a straight slope in the swept section. At equal radii it ends on the axis. For [two arcs with slightly different tangents](cases/fillet-slight-kinks-between-arcs-05196e5214bbce03), split along the second arc's starting radius, trim that sector, add back the first sector and trim the larger rim.

## What stopped

The [tight corner](cases/fillet-chains-tight-0979fb21fee0abf4) has a larger top rounding radius than the existing upright corner radius. The inset polygon has sharp corners. A ball turning at each vertex gives the upper cap but leaves a discontinuity where it meets the lower stock. Q11 detected four creases. Rebuilding the subsequent sphere cuts retained this failure. Next investigate a surface tangent to both the vertical round and the turning cap. Keep the crease check.

The [spheroid](cases/spheroids-114a4a0af73bbe38) and [elliptical drum](cases/chamfer-two-elliptic-drum-0cb63644641591ae) require unequal axes of 6 and 3 or 10 and 6. For a circular arc the two tangent segments from the apex to the endpoints would have equal lengths. The [turned profile](cases/conic-profiles-0c8878b6f2bdd764) is a noncollinear quadratic with unit weight, a parabola. Splitting any of these curves into a finite number of lines and circular arcs cannot reproduce it exactly.

The 326 rows in the [public register](https://github.com/pzfreo/partup/blob/9f45274/docs/language-sources.tsv) matched 325 distinct file hashes. A case-insensitive search for calls named ellipse, conic, parabola, ellipsoid, ellipticalArc, scale, readStep or importStep (including underscore variants of the STEP names) found none. This leaves those forms unverified. No approximations, experimental imports or changes to the judge were used.

## Reproduce

Follow the [standalone build instructions](../../../suite) for Springcraft 3.1.1 and default PartUp 62762f6. Run from the conformance root. The first command checks the recorded files without the translator. The second runs the frozen triples, advances only groups with three strict passes, records every request and verifies the replay. Use a fresh directory.

```sh
python3 -B observed/families/rims.py observed/families/rims --replay-only
python3 -B observed/families/rims.py /tmp/rim-pilot
diff -qr observed/families/rims/cases /tmp/rim-pilot/cases
python3 suite/compare.py observed/families/rims/outcomes.csv /tmp/rim-pilot/outcomes.csv
```

The 475 recorded requests produced 272 standalone files, including 257 distinct programs. Every file passed the evidence validator and the native parser with experimental features disabled. The adapter has no case-specific rules. The pilot uses its own output tree and leaves the 5,217 official indexes untouched.
