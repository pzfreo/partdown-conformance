# Three new B17 failures

[PartUp #149](https://github.com/pzfreo/partup/issues/149) tracks the
area change. All inputs and exports here come from the frozen run.
No separate compiler tests were run. Each archived case was identified
by a unique exact byte match between call 0001 and its standalone
loft.part. In each folder the first union (0003), the repeated union
(0011) and the actual file supplied for import (0012 input.step) were
byte-identical. The pair kept here contains that STEP and the result
of importing it unchanged. The two .part files are the corresponding
union and import programs.

An identity STEP round trip preserves total surface area, even if a
face is partitioned along a seam. Such a boundary has zero area.
Both readers find the increase in all three cases. The two readings
of the change agree within 0.00000023 mm². The original judge limits
range from 0.00358 to 0.00362 mm². The [changed IDs](../changes.md)
give the individual measurements and bounds.

Quiddity reports a volume change inside the original bound for all
three. OCCT 7.8.1 reads the original volumes about 1.37 to 4.97 mm³
lower than Quiddity, then agrees closely after import. That disagreement
remains unresolved. Volume plays no part in the area finding. No
secondary judge score was assigned.

Verify the export hashes and B17 discrepancies offline from the root
with `node results/frozen/lofts/check.mjs`. The JSON records are the
worker's original Quiddity measurements. The separate .occt records
come from the existing read-only helper on the exact same STEP bytes.
To repeat the secondary measurements after building the helper, run

~~~bash
set -eo pipefail
w=$(mktemp -d)
for f in results/frozen/lofts/*/*.step.gz; do
  gzip -dc "$f" > "$w/part.step"
  printf '%s\nmass\n' "$w/part.step" | target/release/occt-measure
done
~~~
