# How to read the expanded benchmark

The inventory lists every source ID once, with its generated operations and first gap. The generated inventory.json contains all recorded gaps and source test paths. The 33 NIST IDs derive from the pinned validation filenames. Their STEP inputs are outside this Partdown benchmark.

A case can produce several programs. For example, two overlapping boxes can be united, intersected, or subtracted in either order. A passing program means the checks below succeeded. The project does not reproduce all the kernel API assertions in the [source runner](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/run.rs). Report the number of translated IDs alongside the number of passing programs. Never add the original 387 to the expanded count.

## Expected results

* For volumes A and B and common volume I, the union has volume A + B − I. The two differences have volumes A − I and B − I. The suite supplies the intersection and primitive measurements. Zero-volume results cannot produce a solid STEP file. Where the source accepts contact or an empty solid, a missing export remains a failed program here.
* The manifest supplies expected values and absolute limits. For volume, the limit is 10⁻⁶ times the reference surface area plus 10⁻⁹ times the reference volume. Operations normally use combined operand measures, with a smaller reference for flagged tiny intersections. For area S and volume V the limit is 10⁻⁶(S + S²/V) + 10⁻⁹. Lengths use mm. These are local checks inspired by B2.
* For 860 Boolean programs with no usable volume formula, the upstream geometry oracle classifies points from 96 samples per padded operand box. Points near a boundary are omitted. Both inside and outside samples are required. Quiddity reads the STEP and must agree on every retained point. A sample can miss a small feature.
* The bounds and point classification programs use upstream expectations. Bounds use an absolute 10⁻⁶ mm tolerance per coordinate. They test the exported geometry through the independent reader. They do not establish that a compiler exposes those queries itself.
* Each positive check also requires nonempty, resolved geometry with valid solids and finite positive volume and area. A volume match alone cannot verify shape, orientation or position.
* Negative programs require explicit rejection. The PartUp adapter recognises specific input diagnostics. Missing files alone never count as successful rejections. When comparing existing exports, report the 59 negative programs separately as unobserved unless an invalid input produced a STEP.

## Equivalent constructions

The program name records the operation. A profile fillet or chamfer changes the 2D corners of a prism before extrusion. A profile chain can then perform further edits. These programs test resulting geometry without requiring a general 3D blend selector. A sequential many-tool Boolean uses successive operations. Reflected unions and transformed constructions use calculated input frames. Nested unions of tools may be applied sequentially. These distinctions matter when attributing capabilities to a kernel.

The translator skips cases it cannot express faithfully, including unsupported curve types, ambiguous edge selections, unsupported operation chains and tests that allow several different outcomes. STEP import and many kernel queries require their own interfaces. A gap describes the current translator and verifier, without asserting that a particular compiler lacks the feature.

## Reproduction

Use a fresh directory, Python 3.10+ and stable Rust. Record the corpus commit, compiler revision and verifier version. The generator reads geometry from the pinned upstream crate without any producer output. CI compares the regenerated ID and operation ledger with the checked-in version, runs controls and publishes all generated files. The default workflow checks corpus integrity independently of compiler scores.
