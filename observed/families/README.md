# Three trials per family

[Coverage across all 38 families](coverage/README.md) · [Case counts](coverage/families.csv).
Rounds 6–101, their alternatives and expansions added 1,110 strict passes. All 1,453 distinct
isolated wins since combined are separate from the first 117 wins described below.

The [full combined run](../../results/combined) includes all 180 distinct wins from the first three pilots. The [nine new section and corner tests](sections) remain separate. The [healing trial](healing) added three isolated strict passes across nine IDs. The [other 75 face deletions](deletions) yielded 69 strict passes and the [contact and affine pilots](contacts) passed all nine. These results remain separate from combined. The inventory below is the historical selection used to fix the samples.

**117 previously unsupported cases passed at 1e-7 in the first pilot.** Four groups advanced to broader testing.

The [three largest families](largest) yielded 13 additional strict passes across 188 pilot attempts. Only joined solid edges passed all three initial samples.

The [edge and conic pilot](rims) added 50 distinct strict passes in isolation. Partial selections passed 48/96 and curved edges passed 2/3.

At [baseline 133fbad](https://github.com/pzfreo/partdown-conformance/tree/133fbad/observed) the backlog contained 1,959 unsupported cases, 249 excluded invalid-input cases and 179 excluded STEP cases. The 37 other failures or refusals already reached a check and were outside this study. A missing translation can reflect the adapter, the geometry engine, insufficient language evidence or a combination. It does not establish a limitation of Partdown.

[Inventory of all 2,387 cases](inventory.csv) · [114 trial results](reports/results.csv) · [106 further results](reports/holdout.csv) · [Unscored rejection diagnostics](reports/negative.csv) · [Source matches](reports/matches.csv) · [Partdown files](reports/inputs.tar.gz)

## How to read the results

Each case has one primary obstacle, based on the requested operation and the first recorded blocker. For example, an edge treatment on a spline wall can require spline construction before edge selection even begins. [The grouping rules](plan.py) assign each ID once. These are working groups across Springcraft generators, not upstream labels.

Within each family, the three most common upstream generators supply one ID each. Ties use alphabetical order. For fewer generators, cycle through them until there are three distinct IDs, taking the lowest remaining ID in each. The sample was fixed before testing. It is diagnostic and cannot estimate the overall pass rate.

- The baseline trial returned unsupported for all 90 modelling and 12 STEP samples. The invalid-input guard blocked the remaining 12.
- With the pilot translations, 12 of the 90 modelling samples passed. Another 77 were unsupported. One reached a construction refusal after moving the part. The 12 STEP samples remained unsupported. The judge declined to score all 12 invalid-input samples, so each also got an individual, unscored translation or build attempt.
- Only families with three strict passes advanced. All 106 remaining cases in those four families ran with the same code. There were 105 strict passes and one failed classification. All 117 wins have exact matches for the initial solid and its edit. The source archive includes intermediate builds and calibration files.

## Families that advanced

| Family | Sample passed | Remaining passed | Combined | Construction |
| --- | ---: | ---: | ---: | --- |
| All edges of convex prisms | 3/3 | 41/41 | 44/44 | Inset the polygon, sweep strips around it and revolve the same section at the corners. |
| Drilled plate offsets | 3/3 | 36/37 | 39/40 | Expand the plate, then turn a cutter for the smaller bore. When it closes, keep the two shallow depressions. |
| Rounded prism shells | 3/3 | 21/21 | 24/24 | Subtract an inset cavity. A wall thicker than the corner radius leaves a sharp inside corner. |
| Cone offsets | 3/3 | 7/7 | 10/10 | Offset the sloping line perpendicular to the side and join it to the caps with tangent arcs. |
| **Total** | **12/12** | **105/106** | **117/118** | |

The exception is `offset-past-holes-e6f7afc6cf60f80f`. The B15 point classification was ambiguous when reading the STEP solid. Keep that failure. Next isolate the point against an independent analytic section of the bore. Check the near-half-thickness plate refusal separately before promoting these rules to a full-suite run.

## What blocked the other samples

Every row below had three attempts and zero passes. Counts are whole-family sizes. The findings describe the samples only. Some stopped at the judge's capability check before the worker received geometry.

### Profiles and construction

| Family | Cases | Finding and next test |
| --- | ---: | --- |
| Spline boundaries | 204 | The profile reader lacks a verified spline form. Separate exact line and circular spans from genuinely freeform spans. |
| Conic profiles | 122 | An ellipse or parabola cannot generally be replaced by a circular arc. Seek public examples of exact conics. |
| Lofts | 93 | The judge requests a solid through sections. Check for identical aligned sections that reduce to a single extrusion. |
| Height fields | 65 | The adapter lacks the slab operation. Identify flat or piecewise planar tops before considering curved patches. |
| Path sweeps | 57 | A moving section needs a path and orientation rule. Start with straight paths and circular bends. |
| Helices and threads | 51 | A thread advances while rotating. Full revolutions alone lose the pitch. Seek public helical examples. |
| Revolutions and axis contact | 26 | The samples require partial turns. Check whether a full revolution clipped by radial planes preserves the intended sector. |
| Compound engineering parts | 8 | A finish can precede another cut. Preserve editable sections through the later operation. |

### Rounds and bevels

| Family | Cases | Finding and next test |
| --- | ---: | --- |
| Joined solid edges | 182 | The selected edge lies where two bodies meet. Separate straight junctions from intersections of curved surfaces. |
| Cut or nested solid edges | 154 | Earlier cuts change the edge being selected. Reconstruct a section at the selected point and track its adjacent faces. |
| Curved prism edges | 127 | The tangent-chain rule stops at changing curvature or a tight radius. Check whether the inward offset collapses first. |
| Partial or successive edge sets | 96 | Some edges must remain sharp. Separate the selected runs and model their ends. |
| Variable or noncircular blends | 90 | The requested law changes along the edge or across its section. Check constant-radius special cases first. |
| Corner transitions | 80 | Several radii or setbacks meet at a vertex. Independent rounds do not specify the joining patch. |
| Turned rim edits | 50 | The meridian is curved or the adjacent segment is too short. Solve tangent points on both supporting curves. |
| Face driven blends | 44 | Adjacent faces define the round. Resolve a common section before choosing a radius. |
| Meeting rounds | 40 | Two samples exhausted a shared edge. The third reached a topology refusal in a moved plate. Test the limit separately from near-contact. |
| Changing edge continuity | 39 | Tiny faces, curved contacts and changes in convexity require different transitions along one edge. |
| Asymmetric bevels | 21 | Separate setbacks lie on different faces. Resolve which face each distance follows on curved stock. |

### Editing existing solids

| Family | Cases | Finding and next test |
| --- | ---: | --- |
| Face deletion and healing | 78 | Removing a face requires extending neighbours. Try deleting an isolated boss from the original feature history. |
| Affine transforms | 46 | The current transform preserves angles. Try mapping polygon vertices and sweep vectors for planar stock. |
| Selected face movement | 41 | Rotations or curved neighbours prevent a simple wall shift. Intersect the new plane with the adjacent surfaces. |
| Thickening | 36 | A selected sheet needs an offset surface and side walls. Start with a single flat face. |
| Complex shells | 35 | Steps and curved transitions change the cavity. Try an inward offset in an axial section. |
| Other solid offsets | 29 | Sloped walls and disappearing holes change topology. Test offset planes or trimmed meridians. |
| Sewing | 27 | Loose faces need stitching and orientation before there is a solid. Keep exchange behaviour separate from sketch construction. |

### File operations and invalid inputs at the frozen baseline

The combined run gave [428 excluded IDs](exclusions.csv) zero credit. See the [current supplement ledger](../supplements.csv) and [public STEP import evidence](../../evidence/discovery/edits/README.md) for later work. The following findings describe the initial survey.
The 179 STEP cases test file exchange. No standard import route has been
established for these tests. The 249 required rejections include 190
unmapped inputs and 59 previously mapped by the [earlier adapter](../../ORIGINAL.md).
That adapter accepted specific invalid-input diagnostics with no STEP output.
Those findings alone cannot establish a portable Partdown 2 rejection contract.
Rebuild the cross-check with `python3 -B observed/families/exclusions.py`.

| Family | Cases | Finding and next test |
| --- | ---: | --- |
| STEP solid import | 106 | No evidenced STEP import operation. A native reader can measure exports but does not establish Partdown import syntax. |
| STEP external files | 33 | The observed adapter can now select the NIST fixtures. The initial three required unavailable STEP import. |
| STEP meshes | 20 | Tessellated input additionally needs a mesh interpretation. |
| STEP round trips | 20 | The test requires both writing and reading back a solid during a history. |
| Invalid construction | 94 | One native build succeeded, one rejected a size and one stopped at a conic profile. |
| Edge treatments beyond limits | 55 | One native build succeeded. Two requests stopped at edge selection. |
| Invalid edge selection or size | 53 | The samples stopped at unresolved selections or an unmapped edit. |
| Invalid edit | 47 | Moving walls collapsed boxes or the draft direction was unsupported. |

The rejection probes do not establish which inputs Partdown should reject. A translation failure or a local compiler diagnostic earns no credit. The two accepted builds warrant a review of whether the translator preserved the invalid condition.

## Reproduce

Use the compiler, locked observed adapter and pinned Springcraft checkout in [the parent instructions](../README.md), including the upstream NIST fixtures and the neutral request export. Run from the conformance repository. Use new output directories. The pilot environment variable is set only for the subprocess. Keep PartUp's experimental feature disabled.

```sh
git show 133fbad:observed/reports/outcomes.csv > /tmp/family-baseline.csv
python3 -B observed/families/plan.py /tmp/family-baseline.csv /tmp/inventory.csv
diff -u observed/families/inventory.csv /tmp/inventory.csv
python3 -B observed/families/trial.py /tmp/control --baseline
python3 -B observed/families/trial.py /tmp/pilot
python3 -B observed/families/rejections.py /tmp/observed-requests.jsonl /tmp/negative.csv
python3 -B observed/families/holdout.py /tmp/pilot/results.csv /tmp/remaining
python3 -B observed/families/archive.py /tmp/pilot /tmp/remaining /tmp/observed-requests.jsonl /tmp/pilot-reports
(cd observed/families/reports && sha256sum -c SHA256SUMS)
```

The modelling code receives only the request. It has no access to sample labels, verdicts or reference geometry. All emitted documents pass the existing evidence validator. The saved judge reports include timings, so compare verdicts and source hashes across runs.
