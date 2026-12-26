# Direct cylinders and invalid dimensions

Use the first, middle and last sorted IDs in each of three groups.
The groups comprise 12 cylinder constructor tests, ten invalid
cylinders and five zero-depth extrusions. The 15 other invalid sizes
need separate constructors.

The [mapping and independent control](../../evidence/discovery/syntax-audit/cylinders.md)
explain the two-station tube used for the direct constructor. In
three cases the other operand is a box. The [judge](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs#L4619-L4625)
gates the tested constructor A, and supplies its own extrusion for
that companion operand. The program index lists each substitution.

For invalid inputs the axis with identical endpoints has length zero.
A cylinder of nonpositive radius or an extrusion with zero depth
cannot enclose positive three-dimensional volume. The worker sends
these dimensions unchanged in physical units. It requires the
corresponding PartUp diagnostic to classify a size rejection. The
cylinder regression also checks mismatched names, dimensions and
unknown commands. The original B18 judge decides whether a refusal
counts.

~~~sh
target/release/partdown-corpus run results/pilot89/selection.ids target/p89 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round89/selection.ids target/r89 --normals --closest --screw --sweep --sweep-path --cylinder
~~~

## Harness correction

In the [initial report](before-correction/record.json) the three
zero-depth extrusions returned unsupported. Each compiler diagnostic
included the source position before "expected positive sweep depth".
The worker now recognizes the exact located message for an extrusion
whose supplied depth is nonpositive. Regression checks reject unrelated
text, invalid positions and positive depths. No expected answer or
tolerance changed. All nine cases were run again. The three cylinder
tests passed at 1e-7 and the six refusal tests passed B18. All 30
files matched their recorded inputs in both runs.

All nine additional cylinders passed at 1e-7. The seven other invalid
cylinders and two other zero-height extrusions passed B18. All 81
additional programs matched. In total the 12 valid cylinder tests and
15 refusal tests passed.
