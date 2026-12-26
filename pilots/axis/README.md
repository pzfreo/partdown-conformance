# Axis crossing and tangency, 26 December 2026 UTC

The [Partdown 2 guide](https://github.com/pzfreo/partup/blob/1c9884b5c9ca3851a5b67282f9b3f691965f129f/docs/guide/partdown-2/reference/profiles.md#join-an-ellipse-to-a-rectangle)
documents joining a rectangle to an ellipse inside a sketch. The
reference is Apache-2.0, dated 25 December 2026, checked 26 December.
[Springcraft's profile](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/conics.rs#L523-L562)
has three straight sides and two rational quarters with weight 1/√2.
For positive depth d, half height h and width w ≥ d, its region is

    ([0,w] × [−h,h]) ∪ {(x,y) | (x/d)² + (y/h)² ≤ 1}.

The rectangle covers the entire right half of the ellipse. Its left
half reaches −d. At height zero every x between −d and w lies inside,
so the y axis passes through the interior. The resulting [first](../../suite/cases/dips-past-axis-a2a62b8ea2af8c7b/make.part)
and [second](../../suite/cases/dips-past-axis-ae06cddb0ec67579/make.part)
programs preserve the invalid revolution. Each compiled input matched
the standalone file byte for byte.

## Results

The [nine-case report](record.json) contains three curved crossings,
three rectangular crossings and three valid tangent turns. All six
crossings passed B18 with the specific diagnostic “revolve axis crosses
the profile”. All three tangent cases passed at 1e-7. The two new
elliptical crossings exhaust that input form. Their individual rows
were extracted with the original run metadata for [pilot128](../../results/pilot128/axis/record.json)
and [round128](../../results/round128/axis/record.json). The seven
controls keep their previous records. The other two conics in this
family have weight 1.5, so the same ellipse construction cannot apply.
Two more inputs require periodic control splines.

Reproduce using PartUp 0.2.5 and Quiddity 0.7.3 from the repository root.

~~~sh
cargo build --locked --release --bins
target/release/partdown-corpus run pilots/axis/selection.ids target/axis9 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
