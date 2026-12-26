# Empty intermediate Boolean results

The initial [report](../record.json) stopped five chains at a harness
guard when an intermediate construction produced the explicit empty-set
diagnostic. The worker now preserves the source and submits the complete
history. It does not simplify away any empty operands. If an earlier call
was empty, a generic empty diagnostic cannot establish which operation
stopped the next build. It receives no credit for a successful final Boolean.

[The five repeated IDs](selection.ids) all changed from unsupported to refused
in the [0.2.4 repeat](record-0.2.4.json). The [0.2.5 repeat](record.json)
reproduced all five refusals. Use these five marks in
place of the initial five, counting each ID once. For 1dddf8f5a6b24b86,
b7d3ad01988b169c and ebe088a164e176b2 the refusal is during operand A.
For c626e97b00f1178f and e390f2bd13889b1a it occurs on the union itself.

For every ID the complete standalone union also exits 1 with
`kernel: boolean removed all material`. The union must contain operand B.
In selection order B is a sphere, a conical frustum, a sphere and two
ring tori, each with strictly positive volume. No assumption about the
volume of A is necessary. Reproduce from the root with

~~~sh
while read -r id
do
  "$PARTUP" build "suite/cases/$id/union.part" -o "target/$id.step"
done < results/round8/retest/selection.ids
~~~

[PartUp #96](https://github.com/pzfreo/partup/issues/96) contains a
[minimal example](empty-union.part) with three cylinders. The first two
are disjoint. Their intersection united with the third has volume 12π mm³.
PartUp 0.2.4 stops before exporting this nonempty result. This is a
compiler capability gap for Springcraft. No paired reader mark is possible
for a refused build without an export.
