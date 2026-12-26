# Edges picked on the result of earlier edits

Use the first, middle and last sorted IDs from each family.
All three groups have six requests. Each intermediate and final file
retains the full input history. In particular, the selectors in the
second call operate on the first edit's result. All links below use
the pinned Springcraft 3.1.1 inputs.

* [Mixed corners](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/two_calls.rs#L552-L567)
  include both orders. A chamfer over a round can follow its curved
  end. A round ending on an existing bevel is trimmed by the bevel's
  plane. Interchanging the calls changes the test.
* [Rounded top loops](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/pivot.rs#L330-L351)
  first round the uprights together. The second radius can lie just
  beyond the first. Preserve even that value and leave the original
  comparison to the judge.
* [Drafted L sections](https://github.com/springcraft-ai/brep-conformance/blob/a3d86dc4fd5d0bc3cbc825b92bcbac8c15006269/suite/src/generate/drafted_l.rs#L368-L389)
  supply their own Boolean stock. A single all-edge round and a
  concave round followed by the rest are separate requests. No stock
  or rounding operation is combined by the translator.

~~~sh
target/release/partdown-corpus run results/pilot92/selection.ids target/p92 --normals --closest --screw --sweep --sweep-path
~~~

All nine pilots and all nine remaining cases passed at 1e-7.
All 25 pilot files and 26 remaining files matched the programs
recorded by the worker. Replay the expansion using the command
above with results/round92/selection.ids and a fresh output directory.
