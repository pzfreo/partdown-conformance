# Nine Partdown 2 retests with complete source sets

On 26 December 2026 UTC we selected the first, middle (zero-based n/2)
and last sorted IDs in the three B families with complete programs.
The [post-release build](../../../results/main30aa.md) at 30aa4c30
and Quiddity 0.7.3 gave no new passes. These are supplemental records.
The [case index](../../../results/cases.csv) retains the original assessments.

* Three blends on a self-touching edge and three beside it stopped
  during extrusion. The base sketch visits one point twice. PartUp
  reports a crossing before executing any blend. No STEP exists to
  measure. The [contact review](../../../results/pilot82/README.md)
  explains why this cannot establish a refusal of the requested edit.
* All three varying lofts failed Q7 with 24, 24 and 8 outline points.
  The three primary loft STEP hashes match the earlier
  [outline measurements](../../../results/pilot44/outline.csv).
  Point-to-face gaps were below 8e-15 mm. Even the smallest difference
  between adjacent unit normals exceeded 0.016, against 1e-7.
  Both readers passed Q11 on the middle loft despite Q7 failing.
  The ray sample can miss a join. The [continuity review](../../../results/pilot44/README.md)
  describes the remaining uncertainty about Partdown's loft guarantee.

The [original judge](record.json) and [OCCT replay](occt.json) agree on
the three loft outcomes across [30 matched exports](comparison.json).
No new language evidence justifies a compiler defect or a wider retest.

Run from the repository root with the pinned executable in PARTUP.
The first check works offline with jq and the archived reports.

~~~sh
d=pilots/main30aa/complete
bash "$d/check.sh"
cargo build --locked --release --bins
bash build-occt.sh
r=$(mktemp -d)
target/release/partdown-corpus run "$d/selection.ids" "$r/q" --normals --closest --screw --sweep
target/release/partdown-corpus second-opinion "$r/q" "$r/o"
bash "$d/check.sh" "$r/q" "$r/o"
~~~
