# [PartUp #81](https://github.com/pzfreo/partup/issues/81)

Original planar reproducer on [0.2.4 Linux x86-64](../release024/README.md).
The documented [feature pair](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/finishes.md#feature-pairs)
and [sibling cut](https://github.com/pzfreo/partup/blob/e6ebf4b71843872f512358eb67f0a4e665521980/docs/guide/partdown-2/reference/imports.md)
are in the Apache-2.0 reference at e6ebf4b71843872f512358eb67f0a4e665521980,
accessed 2026-12-25.

With [block.part](block.part) beside [pair.part](pair.part) the top
trim exposes z = 6 and the end trim exposes y = −2. They meet on a
single straight 12 mm edge. Expected volume after a 1 mm bevel is
12 × 7 × 6 − 12/2 = 498 mm³. Expected area is
396 − 24 − 1 + 12√2 = 387.970562748477 mm².

From this directory run

~~~sh
work=$(mktemp -d)
for n in pair swapped direct pick; do
  "$PARTUP" build "$n.part" -o "$work/$n.step"
done
~~~

[Pair](pair.part) and [swapped](swapped.part) both report no matching
edges. The [sketch cut](direct.part) and [point selector](pick.part)
each measure 498.00000000000017 mm³ and 387.9705627484772 mm²
with Quiddity. This is a diagnostic outside the benchmark.
