# Face deletion, height fields and path sweeps

**Isolated judge pilot, 3/9 strict passes.** The live recording and
translator-free replay agreed on all nine outcomes and tiers with the
[supplied compiler](compiler.json). Face deletion passed 3/3 at 1e-7.
Height fields and path sweeps each remained unsupported 3/3. No family
expansion or promotion into the combined score. See [outcomes](outcomes.csv)
and [43 requests across 27 standalone files](cases). The six offline
examples match the first two files of each deletion case byte for byte.

The observed adapter initially inherited the protocol's unsupported default
for delete_faces. Enabling the existing forwarding method in the observed
build let the selected requests reach the translator. Only the isolated
trial advertises this capability in observed mode. The judge was unchanged.

All nine [frozen samples](../inventory.csv) are
unsupported in the combined run. Their families account for 200 of the 1729
unsupported cases. These are the largest three groups without a dedicated
follow-up after the initial survey. Results here do not change any verdict.

The [offline check](../check_healing.py) reads only the selected stock inputs
from the [archived models](../reports/models.json.gz). It regenerates the
[six standalone files](programs) and checks them against the repository
evidence validator. It does not compile, measure or score a part. No target
solid is used in the translation. The trial accepts the actual face witnesses
from the judge. The archive omits them, so offline checks use interior points
at azimuth zero, equivalent by axial symmetry.

## Missing translation coverage

[Springcraft 3.1.1](https://github.com/springcraft-ai/brep-conformance/tree/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src)
defines the selections in generate.rs (delete_face), generate/edits.rs
(removal_delete) and generate/faces.rs (delete_closing). The
[trial translator](../healing.py) transforms world points to local radius
and height, requires exactly the listed faces and extends surviving surfaces.
The 1e-8 coordinate guard is for identifying interior witnesses only.
The judge and measurement tolerances are unchanged.

| Frozen ID | Surface extension and independent volume check |
| --- | --- |
| delete-faces-11467e259f538080 | Delete the groove wall and both shoulders. The two outer walls share radius R and extend to a cylinder of length L. Added volume is π(R²−w²)(t−h) for groove radius w and axial interval [h,t]. |
| deleted-bosses-3a1604cd8ca488f0 | Delete the boss wall and lid. Extend the annular shoulder across the axis at h. Removed volume is πw²(t−h) for boss radius w and lid height t. |
| delete-closing-1a6501bc9b99e34f | Delete the disk at z = 3. Its rim satisfies 4²+3² = 5². Continue the sphere to z = 5 in the stock frame. Integrating π(25−z²) from 3 to 5 adds 52π/3. |

The stock uses intersecting-area rectangle unions or a through-point arc
and line in a meridian. A full turn around sketch y maps onto local z.
The healed cylinders use circle extrusions. The sphere can use any axis
through the centre. See the [placement, finishing and rotary evidence](../../../evidence/README.md)
and the unchanged [validator](../../../evidence/tools/split.py). These are
independent reconstructions of the selected edits. No face deletion syntax
is assumed.

## Insufficient language evidence

The [primitive definitions](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/protocol/src/model.rs)
specify a clamped bicubic spline. At u = 0 each selected slab has one cubic
Bézier span in v. Its second derivative at v = 0 is six times the second
difference of the first three coefficients. All three are nonzero, ruling
out planar stock or an exact piecewise planar substitution. The existing
loft evidence does not specify bicubic coefficients or knots.

| Frozen ID | First second difference |
| --- | ---: |
| slabs-074946ecc1dc0de1 | 0.582510297654836 |
| slab-inside-its-limit-2038e68137fef0b7 | −0.3844519601785765 |
| chamfer-curved-slab-top-with-boss-and-hole-0add8b23a9bd43e8 | −1 |

| Frozen ID | Missing evidence for an exact construction |
| --- | --- |
| sweeps-05f66f97793025ad | Two straight sections flank bends of 1.059841 and 0.950600 radians at different radii. Each bend could use a partial revolution about the current local y through the curvature centre. Placed partial turns remain inferred. |
| sweeps-twisted-15ca7d7c987644df | A straight length of 10 carries a circle of radius 0.5 centred 1.5 off axis through 64 turns. Its centre follows a helix of pitch 10/64. Identical end circles cannot justify an extrusion. |
| chamfer-sweep-path-caps-0ab92278b69f219f | The three nonzero cubic controls have scalar triple product −10. The path is nonplanar. The centred circular profile removes twist sensitivity but still needs an exact normal-plane sweep before the cap chamfer. |

These gaps do not establish a language limitation or a compiler defect.

## Reproduction

From the conformance root run the offline check with Python 3.11 or newer.

```sh
python3 -B observed/families/check_healing.py
```

For the isolated live run use the pinned Springcraft checkout in
[suite setup](../../../suite/README.md), stable Rust and a supplied native
default-feature PartUp executable. Set PARTUP to its absolute path and
record its version and digest. Use a fresh output directory.

```sh
mkdir -p target
test -x "$PARTUP" && sha256sum "$PARTUP"
cargo build --release --locked --manifest-path original/Cargo.toml --features observed
python3 -B observed/families/rims.py target/healing-nine --pilot healing
```

This option selects the
nine frozen IDs, records and replays the same IDs, and disables automatic
expansion. Inspect the live selections, any downstream Booleans and the
replay tiers before deciding on a larger study.

To replay the archived selection with the same bridge and PARTUP setting run

```sh
python3 -B observed/families/rims.py observed/families/healing --pilot healing --replay-only
```
