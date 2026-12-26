# Per-edge radii, spline outlines and closed shells

For each family take the first, middle and last sorted IDs remaining
after [round 110](../pilot110/README.md). These are three distinct
requests left open by the public evidence.

* Four [post finishes](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/posts.rs#L1639-L1700)
  assign different radii to different edges in one operation. In the
  [argument review](../../evidence/discovery/syntax-audit/README.md#argument-review-and-version-separation-25-december-2026-utc)
  the apparent list arguments choose one radius by index. Separate
  calls would change the body between selections.
* Four sloping rims require [periodic spline control vertices and knots](../../evidence/profile-gaps.md)
  on the original stock. Sampling points would alter its section.
* Thirteen [closed shells](../../pilots/v3/README.md#closed-shells)
  lack a documented version 2 opening-free form. The version 3 preview
  assumes an inward wall. Check the direction independently before
  scoring. A box should have a cavity of height H − 2t and footprint
  (W − 2t)(D − 2t). A cylinder should have the same cavity height and
  radius R − t. Keep version 3 observations separate from these marks.

All nine pilots and twelve expansion cases retained unsupported marks
and remain B. The judge stopped before building any of the four post
stocks because per-edge fillets were unavailable. The four periodic
profiles stopped at the missing spline. All thirteen shell base files
matched the archived inputs. Their successful stock builds do not
establish a closed-shell result.

Replay with PartUp 0.2.5 and Quiddity 0.7.3.

~~~sh
target/release/partdown-corpus run results/pilot111/selection.ids target/p111 --normals --closest --screw --sweep --sweep-path --cylinder
target/release/partdown-corpus run results/round111/selection.ids target/exp111 --normals --closest --screw --sweep --sweep-path --cylinder
~~~
