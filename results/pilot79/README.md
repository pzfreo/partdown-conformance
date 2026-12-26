# Shell limits and inside corners

> Historical results. See the [post-release retests](../main30aa.md) for updated issue assessments.

All eight boxes below the limit passed at 1e-7. The eight beyond it
were refused as required. For an open top on a box with dimensions
w, d and h, a positive cavity requires w − 2t, d − 2t and h − t
all positive. The limiting wall is min(w/2, d/2, h).

All six [L-shaped trays](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/partway.rs)
were refused with missing planar shell opening at witness. The top
point (b/2,a/2,h) lies in the overlap of the two arms. Both half widths
exceed the outer corner radius. The inside arc adds material to this
overlap. Three prior fillets affect the bottom rim only. All 47 primary
programs matched the recorded inputs.

The original [control](elbow.part) isolates this on an extrusion with
just one concave arc. Run the following with PartUp 0.2.5.

~~~sh
sed '/tray = shell/d' results/pilot79/elbow.part >target/elbow-stock.part
"$PARTUP" build target/elbow-stock.part -o target/elbow-stock.step
"$PARTUP" build results/pilot79/elbow.part -o target/elbow.step
~~~

The stock builds. The shell gives the same diagnostic even though the
point is 5 mm from the nearest boundary. The arc has centre (15,15)
and radius 5 by the 3–4–5 triangle. A 1 mm wall increases the inner
concave radius to 6. Exact material volume is
8[500 + 25(1 − π/4)] − 7[384 + 36(1 − π/4)] = 1260 + 13π mm³.
Added to [PartUp #101](https://github.com/pzfreo/partup/issues/101#issuecomment-8079788510).
