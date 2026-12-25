# The three largest families

**Five of the nine original samples passed at 1e-7.** Only joined solid edges passed all three, so only that family advanced. Eight of the 179 additional joined cases passed. The pilot produced **13 new strict passes in 188 attempts**. The other 175 requests were unsupported. These are separate from the earlier 117 pilot wins and from the published full-suite score.

| Family at 133fbad | Backlog | Sample passed | Further cases passed | Still untried with these rules |
| --- | ---: | ---: | ---: | ---: |
| Spline boundaries | 204 | 0/3 | — | 201 |
| Joined solid edges | 182 | 3/3 | 8/179 | 0 |
| Cut or nested solid edges | 154 | 2/3 | — | 151 |

[All verdicts](outcomes.csv) · [Source links](matches.csv) · [444 distinct validated programs](inputs.tar.gz) · [Sample judge report](sample.json.gz) · [Follow-up judge report](remaining.json.gz)

Each passing case has a source match for the initial shape and every requested edit in the original pose. Both reports use the pinned Springcraft 3.1.1 judge, seed 1, and default native PartUp. No answers, tolerances or language rules changed. The adapter receives only modelling requests. The report and sample IDs never enter the construction code.

## Joined solid edges

The three samples work for different reasons. The rectangular boss needs a straight sweep of the material between a sharp corner and a quarter circle. The post on a ball has a wall through the sphere centre. The seam lies on a great circle, so the tangent round can be revolved and clipped at the ends of the wall. The overhang has matching corner centres above and below the ledge. When the lower round runs into the upper one, their centres must be separated by the sum of their radii. The adapter sweeps that section along straight sides and turns it around the corners.

The wider results show the limits of grouping by the last operation. The 11 wins comprise six straight boss edges, three posts on balls and two rolled ledges. Of the other 171 cases, 40 start with a fillet on two joined boxes, 19 on two extruded profiles, 19 on a profile joined to a cylinder and 17 on a ball joined to a box. A shared operation name does not guarantee a shared construction. Next split these by the geometry of the contact and whether the round reaches an end wall. Keep the follow-up results as recorded before any further work.

## Cut or nested solid edges

The rectangular pocket passed using one added quarter-circle section per selected edge. The convex pyramid also passed. Moving its supporting planes inward turns a four-face apex into a ridge. The inset has six vertices and nine edges, compared with five and eight originally. Recompute the inset faces, edges and vertices before adding the radius back with prisms, cylinders and balls.

The remaining sample cuts intersecting cylindrical channels. Its selected round ends where the supporting faces meet tangentially. A fixed straight section or a single full revolution does not track that junction. The next investigation is the locus of the rolling centre and the end conditions. The remaining 151 cases were held back.

## Spline boundaries

All 326 files matched the hashes in the [public design register](https://github.com/pzfreo/partup/blob/07549a4/docs/language-sources.tsv). Searching for spline, bspline and bezier calls found spline calls in source IDs 30, 40, 154, 245, 269 and 271. These establish examples of the spelling. They do not establish how to supply a degree and knot vector or how those points map to the requested curve. [R050](https://github.com/pzfreo/partup/blob/07549a4/docs/language-audit.md) remains inferred. The path sweep also lacks an observed adapter operation.

The [span probe](spans.csv) evaluated the exported decimal inputs as exact fractions. On a polynomial span of degree at most p, p+1 distinct interior values suffice to check containment in a line. All eight cubic profile spans, 48 quadratic profile spans and four cubic path spans were nonlinear. A nonconstant polynomial curve cannot lie on a circle over an interval, since the sum of its squared coordinate polynomials has positive leading coefficient. Thus these unweighted spans cannot be reproduced exactly by splitting them into lines and circular arcs. No polygonal approximation or inferred spline call was used. This conclusion applies to these three inputs only.

## Reproduce

Follow the [family setup](../README.md) with the same upstream revision and neutral request export. Keep experimental features disabled. Run from the conformance root with a fresh output directory.

```sh
python3 -B observed/test_worker.py
python3 -B observed/families/spans.py /tmp/observed-requests.jsonl /tmp/spans.csv
diff -u observed/families/largest/spans.csv /tmp/spans.csv
python3 -B observed/families/largest.py /tmp/largest /tmp/observed-requests.jsonl
(cd observed/families/largest && sha256sum -c SHA256SUMS)
```

The runner reads the [frozen inventory](../inventory.csv) and sets the pilot mode only for its child processes. Only three strict passes unlock a family's remaining cases. Compare verdicts and source hashes across runs because the raw JSON contains timings.
