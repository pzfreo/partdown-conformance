# Can the supplied faces be found on the starting solids?

26 December 2026 UTC. **All 170 Partdown 2 starting programs built.**
The [pinned PartUp CLI](../main1ce7/README.md) at 1ce74656 exported
one valid solid per ID. Quiddity 0.7.3 found every original Springcraft
witness on exactly one trimmed face in these checks. The largest
point residual was 1.56 × 10⁻¹⁴ mm, rounded up. All 170 IDs still
need a faithful edit. No edited result or judge mark follows from a
stock measurement.

| Operation | IDs | Witnesses | What remains to demonstrate |
|---|---:|---:|---|
| [Delete faces](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#delete_faces) | 78 | 128 | Remove all named faces and extend or trim neighbours to heal the gap |
| [Move faces](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#move_faces) | 56 | 74 | Apply the supplied rigid matrix to the selected faces alone and retrim neighbours |
| [Thicken](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#thicken) | 36 | 39 | Return only the layer swept along the signed face normals, joining adjacent layers |

The [Partdown 2 drilling reference](https://github.com/pzfreo/partup/blob/03fad970e810cbe6e509b0e39f32143217980824/docs/guide/partdown-2/reference/drilling.md)
(03fad970e810cbe6e509b0e39f32143217980824, Apache-2.0, dated and accessed
26 December 2026 UTC) documents point-selected shell openings and a
bounded side layer that changes the stock. A shell leaves wall material.
A side layer needs a sketch and a distance. Neither establishes the three
operations above. The [public drilling examples](../../evidence/discovery/dec26/selectors/README.md)
show a different use of face selection. All 170 cases remain B.

## Coverage and records

Each batch has a matching .ids file. The first nine deliberately include
three different deletion point counts, a rotation and translations, and
three curved primitives. Each subsequent pilot has three cases per
family. Expansions used the same validated stock checks.

| Pilot | Stock focus | Additional IDs |
|---|---|---:|
| [1](pilot.csv) | Delete faces, move faces and thicken | [63](remaining.csv) |
| [2](pilot2.csv) | Closing deletions, motion into holes and thickening bores | [27](remaining2.csv) |
| [3](pilot3.csv) | Curved neighbours, motion just inside and past limits | [15](remaining3.csv) |
| [4](pilot4.csv) | Bore, dome and hemisphere rounds | 0 |
| [5](pilot5.csv) | Rim, foot and root rounds | [1](remaining5.csv) |
| [6](pilot6.csv) | Countersinks, rim bevels and bore grooves | 0 |
| [Final expansion](final.csv) | Bosses, inside rounds and both remaining moves past closure | 10 |

Each CSV row identifies a source file by ID and SHA-256, its recorded
STEP hash, volume, area and one original point in order. The record
path is relative to results. The [reader](../../examples/face_stock.rs)
uses the source solid's exported faces. It checks validity and projects
each point onto the surfaces, counting projections within the trim
and the [10ε face naming tolerance](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/doc/api.md#changing-a-solid)
of 10⁻⁶ mm. Quiddity also classifies each point as On. The residual
reports distance to the nearest accepted projection. This checks the
exported geometry. It does not establish how PartUp would resolve an
edit selector.

## Independent checks

The [offline checker](check.mjs) uses only the input primitive and
feature points from the original requests. It checks the case list and
hashes of the current suite sources. For the 27 boxes, eight cylinders,
three balls, three tori and two cones it uses standard solid formulas.
For 78 extrusions, signed profile area is half the integral of x dy − y dx.
Multiply by height for volume. Add two end areas to perimeter times
height for surface area. For 49 full revolutions integrate πx² dy for
volume and 2πx ds for area in radial and axial coordinates. Lines and
circular arcs use closed expressions. Rational quadratic segments use
Simpson integration at 2048 and 4096 intervals with agreement within
10⁻⁹ per integral. Largest absolute discrepancies were less than
3.64 × 10⁻¹² mm³ and 1.37 × 10⁻¹² mm². The diagnostic requires absolute
errors below 10⁻⁷. Springcraft's judge and tolerances are untouched.

## Reproduce

Run the first command offline from the repository root. For fresh
measurements set PARTUP to the pinned executable. Each CSV references
one recording. STEP timestamps and hashes can vary across builds.
Compare fresh numeric values with the analytic predictions using a
temporary copy of the checker and batch lists.

~~~bash
set -eo pipefail
d=pilots/face-stock
node "$d/check.mjs"
cargo build --quiet --release --locked --example face_stock
w=$(mktemp -d)
cp "$d/check.mjs" "$d/mass.mjs" "$d"/*.ids "$w/"
for g in pilot remaining pilot2 remaining2 pilot3 remaining3 pilot4 pilot5 remaining5 pilot6 final; do
  bash "$d/build.sh" "$d/$g.ids" "$w/$g"
  target/release/examples/face_stock "$w/$g" > "$w/$g.csv"
  node "$w/check.mjs" "$g"
done
node "$w/check.mjs"
~~~
