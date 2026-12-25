# Solids for all 12 permitted refusals

[Coverage](coverage.csv) links each historical B18 refusal to a separate
strict 1e-7 pass. Two are existing direct fillet tests on 0.2.1.
For the remaining ten plates, 0.2.2 passed nine [pilots](pilot/outcomes.csv)
and one [expansion](expand/outcomes.csv) both live and from standalone files.
These are alternative solids for already credited IDs.

Springcraft [explicitly accepts the formed limit](../../upstream/suite/src/generate/tight.rs#L787-L818)
for the three selected positive offsets below half thickness. The translator
matches the original generated radii exactly. It never widens the band.
Inset the outline by 3 in the middle plane of the 6-unit plate.
All centres of radius-3 balls contained in the stock lie in this inset,
and every such ball fits. Their union gives the rounded limit.
A point yields a sphere, a segment a capsule and a polygon the core
with semicircular edge rolls and spherical corners. The [selection](selection.csv)
takes three of each before adding the fourth polygon.

Run from the root. The ledger checks the historical request sequence
as an exact prefix, since a refusal can terminate a case early. It also
checks that direct successes do not represent extra uncounted IDs.

~~~sh
python3 -B observed/formed/check.py
python3 -B observed/formed/ledger.py | diff - observed/formed/coverage.csv
# With the observed adapter built and UPPART set
python3 -B observed/formed/check.py --record target/new-formed
~~~
